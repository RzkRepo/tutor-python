"""Decide si se bloquea un commit por problemas graves en el codigo Python.

Para que sirve: lo llaman el hook de git (--desde-git) y el hook PreToolUse
de Claude Code (--desde-claude) antes de cada commit.
De que depende: git, ruff y bandit (instalados en .venv o en el PATH) y,
opcionalmente, informes/hallazgos.json generado por el comando /revisar.
No lanza la IA: solo usa herramientas rapidas y el ultimo informe si esta al dia.
"""

import hashlib
import json
import os
import shutil
import subprocess
import sys

# Codigos de bandit que cuentan como graves aunque su severidad sea baja.
BANDIT_GRAVES = {"B105", "B106", "B107"}

# Explicaciones sencillas para los codigos mas habituales: (por que importa, como arreglarlo).
AYUDA = {
    "B105": (
        "Cualquiera que vea el codigo o el repositorio puede leer y usar esa contrasena.",
        "Guardala fuera del codigo: password = os.environ['MI_CLAVE']",
    ),
    "B106": (
        "Una contrasena pasada como argumento queda escrita en el codigo.",
        "Lee la contrasena de una variable de entorno: os.environ['MI_CLAVE']",
    ),
    "B107": (
        "Una contrasena por defecto queda escrita en el codigo.",
        "Quita el valor por defecto y leela de una variable de entorno.",
    ),
    "F821": (
        "El programa se rompera al llegar a esa linea porque ese nombre no existe.",
        "Define la variable antes de usarla o corrige el nombre mal escrito.",
    ),
}
AYUDA_POR_DEFECTO = (
    "Puede hacer que el programa falle o que tenga un agujero de seguridad.",
    "Abre informes/revision.html o lanza /revisar para ver una explicacion completa.",
)


def usar_colores():
    """Solo se usan colores si la salida es una terminal."""
    return sys.stderr.isatty()


def color(texto, codigo):
    return f"\033[{codigo}m{texto}\033[0m" if usar_colores() else texto


def raiz_del_proyecto():
    """Devuelve la carpeta raiz del repositorio git (o la actual si falla)."""
    resultado = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True
    )
    if resultado.returncode == 0 and resultado.stdout.strip():
        return resultado.stdout.strip()
    return os.getcwd()


def archivos_preparados(raiz):
    """Archivos .py preparados para commit (git add)."""
    resultado = subprocess.run(
        ["git", "diff", "--cached", "--name-only", "--diff-filter=ACM", "--", "*.py"],
        capture_output=True, text=True, cwd=raiz,
    )
    return [linea.strip() for linea in resultado.stdout.splitlines() if linea.strip()]


def buscar_herramienta(nombre, raiz):
    """Busca ruff o bandit primero en el entorno virtual del proyecto y luego en el PATH."""
    for carpeta in ("Scripts", "bin"):
        for sufijo in ("", ".exe"):
            ruta = os.path.join(raiz, ".venv", carpeta, nombre + sufijo)
            if os.path.isfile(ruta):
                return ruta
    return shutil.which(nombre)


def sha256_de(ruta):
    with open(ruta, "rb") as archivo:
        return hashlib.sha256(archivo.read()).hexdigest()


def ejecutar_json(comando, raiz):
    """Ejecuta una herramienta y devuelve su salida JSON (o None si no se pudo leer)."""
    resultado = subprocess.run(comando, capture_output=True, text=True, cwd=raiz)
    try:
        return json.loads(resultado.stdout)
    except json.JSONDecodeError:
        return None


def graves_de_ruff(ruff, archivos, raiz):
    """Errores de sintaxis (E9) y nombres no definidos (F821)."""
    datos = ejecutar_json(
        [ruff, "check", "--select", "E9,F821", "--output-format", "json", *archivos], raiz
    )
    graves = []
    for item in datos or []:
        graves.append({
            "archivo": os.path.relpath(item["filename"], raiz).replace("\\", "/"),
            "linea": item["location"]["row"],
            "codigo": item.get("code") or "sintaxis",
            "que_pasa": item["message"],
        })
    return graves


def graves_de_bandit(bandit, archivos, raiz):
    """Hallazgos de bandit de severidad HIGH o MEDIUM, y las contrasenas escritas en el codigo."""
    datos = ejecutar_json([bandit, "-q", "-f", "json", *archivos], raiz)
    graves = []
    for item in (datos or {}).get("results", []):
        es_grave = item["issue_severity"] in ("HIGH", "MEDIUM") or item["test_id"] in BANDIT_GRAVES
        if es_grave:
            graves.append({
                "archivo": os.path.relpath(item["filename"], raiz).replace("\\", "/"),
                "linea": item["line_number"],
                "codigo": item["test_id"],
                "que_pasa": item["issue_text"],
            })
    return graves


def graves_del_informe(raiz, archivos):
    """Hallazgos graves del ultimo informe, solo si esta al dia. Devuelve (lista, aviso)."""
    ruta = os.path.join(raiz, "informes", "hallazgos.json")
    if not os.path.isfile(ruta):
        return [], None
    try:
        with open(ruta, encoding="utf-8") as archivo:
            informe = json.load(archivo)
        hashes = {a["ruta"]: a["hash"] for a in informe["archivos"]}
        al_dia = all(
            a in hashes and os.path.isfile(os.path.join(raiz, a))
            and hashes[a] == sha256_de(os.path.join(raiz, a))
            for a in archivos
        )
    except (OSError, ValueError, KeyError, TypeError):
        return [], "Aviso: informes/hallazgos.json no se pudo leer; se ignora."
    if not al_dia:
        return [], "Aviso: el informe esta desactualizado; lanza /revisar para actualizarlo."
    graves = []
    for h in informe.get("hallazgos", []):
        if h.get("gravedad") == "alta":
            graves.append({
                "archivo": h["archivo"],
                "linea": h["linea"],
                "codigo": h.get("codigo_herramienta", ""),
                "que_pasa": h["que_pasa"],
                "por_que": h.get("por_que_importa"),
                "arreglo": h.get("codigo_despues"),
            })
    return graves, None


def sin_duplicados(graves):
    """Quita los problemas repetidos (misma ubicacion), manteniendo el primero."""
    vistos, unicos = set(), []
    for g in graves:
        clave = (g["archivo"], g["linea"])
        if clave not in vistos:
            vistos.add(clave)
            unicos.append(g)
    return unicos


def construir_mensaje(graves, desde_claude):
    n = len(graves)
    plural = "problema importante" if n == 1 else "problemas importantes"
    lineas = [color(
        f"COMMIT DETENIDO: hay {n} {plural} que conviene arreglar antes de guardar.", "1;31"
    ), ""]
    for g in graves:
        por_que, arreglo = AYUDA.get(g["codigo"], AYUDA_POR_DEFECTO)
        por_que = g.get("por_que") or por_que
        arreglo = g.get("arreglo") or arreglo
        sufijo = f" ({g['codigo']})" if g["codigo"] else ""
        lineas += [
            f"- Que pasa: {g['que_pasa']} [{g['archivo']}, linea {g['linea']}]",
            f"  Por que importa: {por_que}",
            f"  Como arreglarlo: {arreglo}{sufijo}",
            "",
        ]
    lineas.append(
        "Arregla y vuelve a intentarlo, abre informes/revision.html para ver el detalle "
        "o lanza /revisar."
    )
    if desde_claude:
        lineas.append(
            "Explica estos problemas al usuario como a un principiante y "
            "ofrecele corregirlos uno a uno."
        )
    return "\n".join(lineas)


def main():
    argumentos = sys.argv[1:]
    desde_claude = "--desde-claude" in argumentos
    desde_git = "--desde-git" in argumentos
    if not (desde_claude or desde_git):
        sys.stderr.write("Uso: bloquear_si_graves.py --desde-git | --desde-claude\n")
        return 0

    if desde_claude:
        try:
            entrada = json.load(sys.stdin)
            comando = entrada.get("tool_input", {}).get("command", "")
        except (ValueError, AttributeError):
            return 0
        if "git commit" not in comando:
            return 0

    raiz = raiz_del_proyecto()
    archivos = archivos_preparados(raiz)
    if not archivos:
        return 0

    ruff = buscar_herramienta("ruff", raiz)
    bandit = buscar_herramienta("bandit", raiz)
    if not ruff or not bandit:
        sys.stderr.write(
            "Aviso: faltan ruff o bandit, asi que no se revisa nada. "
            "Instalalos con: pip install -r requirements.txt\n"
        )
        return 0

    graves = graves_de_bandit(bandit, archivos, raiz) + graves_de_ruff(ruff, archivos, raiz)
    del_informe, aviso = graves_del_informe(raiz, archivos)
    if aviso:
        sys.stderr.write(aviso + "\n")
    graves = sin_duplicados(graves + del_informe)

    if not graves:
        return 0
    sys.stderr.write(construir_mensaje(graves, desde_claude) + "\n")
    return 2 if desde_claude else 1


if __name__ == "__main__":
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
