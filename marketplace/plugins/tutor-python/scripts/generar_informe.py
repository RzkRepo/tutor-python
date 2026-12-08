"""Genera informes/revision.html y informes/revision.md a partir de informes/hallazgos.json.

Para que sirve: convierte el resultado de la revision en un unico archivo HTML,
sin librerias externas, que se abre con doble clic en cualquier navegador.
De que depende: solo de la libreria estandar de Python. Lee informes/hallazgos.json
y, si existe, informes/historial.json (lista de {"fecha", "puntuacion"}).
"""

import html
import json
import os
import re
import sys
from pathlib import Path

# Siempre el proyecto de la persona (no la carpeta del script, que en un plugin es otra).
RAIZ = Path(os.environ.get("CLAUDE_PROJECT_DIR") or Path.cwd())
ENTRADA = RAIZ / "informes" / "hallazgos.json"
HISTORIAL = RAIZ / "informes" / "historial.json"
SALIDA = RAIZ / "informes" / "revision.html"
SALIDA_MD = RAIZ / "informes" / "revision.md"

GRAVEDADES = ("alta", "media", "baja")
CATEGORIAS = ("legibilidad", "nombres", "comentarios", "errores", "seguridad")
ORIGENES = ("ruff", "bandit", "ia")
ETIQUETA_GRAVEDAD = {"alta": "Importante", "media": "A mejorar", "baja": "Detalle"}

CAMPOS_RAIZ = (
    "fecha", "nivel", "archivos", "resumen", "puntuacion", "hallazgos",
    "positivos", "mejoras_generales", "acciones_prioritarias",
)
CAMPOS_HALLAZGO = (
    "id", "archivo", "linea", "categoria", "gravedad", "origen", "codigo_herramienta",
    "que_pasa", "por_que_importa", "codigo_antes", "codigo_despues", "para_aprender_mas",
)

# Glosario emergente: termino -> explicacion corta.
GLOSARIO = {
    "docstring": "Texto entre comillas triples al inicio de una funcion o archivo que explica que hace.",
    "PEP 8": "La guia oficial de estilo de Python: como escribir codigo ordenado y legible.",
    "PEP 257": "La guia oficial de Python sobre como escribir docstrings.",
    "inyeccion SQL": "Un ataque que cuela ordenes maliciosas dentro de una consulta a la base de datos.",
    "inyección SQL": "Un ataque que cuela ordenes maliciosas dentro de una consulta a la base de datos.",
    "variables de entorno": "Valores guardados fuera del codigo, en tu sistema, ideales para claves y secretos.",
    "variable de entorno": "Un valor guardado fuera del codigo, en tu sistema, ideal para claves y secretos.",
    "except": "El bloque que decide que hacer cuando ocurre un error.",
    "ZeroDivisionError": "El error de Python al dividir entre cero.",
    "casos limite": "Situaciones extremas: lista vacia, cero, texto en lugar de numero...",
    "casos límite": "Situaciones extremas: lista vacia, cero, texto en lugar de numero...",
}
PATRON_GLOSARIO = re.compile(
    "|".join(re.escape(t) for t in sorted(GLOSARIO, key=len, reverse=True)), re.IGNORECASE
)
GLOSARIO_MINUSCULAS = {t.lower(): v for t, v in GLOSARIO.items()}


class ErrorDeInforme(Exception):
    """Problema con el contenido de hallazgos.json, con un mensaje claro en espanol."""


def esc(texto):
    return html.escape(str(texto), quote=True)


def con_glosario(texto):
    """Escapa el texto y envuelve los terminos tecnicos con su explicacion emergente."""
    def sustituir(m):
        explicacion = GLOSARIO_MINUSCULAS[m.group(0).lower()]
        return f'<span class="gl" tabindex="0" data-tip="{esc(explicacion)}">{esc(m.group(0))}</span>'

    resultado, pos = [], 0
    for m in PATRON_GLOSARIO.finditer(str(texto)):
        resultado.append(esc(texto[pos:m.start()]))
        resultado.append(sustituir(m))
        pos = m.end()
    resultado.append(esc(str(texto)[pos:]))
    return "".join(resultado)


def cargar_json(ruta):
    try:
        with open(ruta, encoding="utf-8") as archivo:
            return json.load(archivo)
    except FileNotFoundError:
        raise ErrorDeInforme(f"No encuentro {ruta}. Lanza primero /revisar.")
    except json.JSONDecodeError as error:
        raise ErrorDeInforme(f"{ruta.name} no es un JSON valido: {error}.")


def validar(datos):
    """Comprueba los campos obligatorios y dice con claridad cual falta."""
    if not isinstance(datos, dict):
        raise ErrorDeInforme("hallazgos.json debe ser un objeto JSON.")
    for campo in CAMPOS_RAIZ:
        if campo not in datos:
            raise ErrorDeInforme(f"Falta el campo '{campo}' en hallazgos.json.")
    if not isinstance(datos["resumen"], dict) or not all(g in datos["resumen"] for g in GRAVEDADES):
        raise ErrorDeInforme("El campo 'resumen' debe ser un objeto con alta, media y baja (numeros).")
    if not isinstance(datos["hallazgos"], list):
        raise ErrorDeInforme("El campo 'hallazgos' debe ser una lista.")
    for i, h in enumerate(datos["hallazgos"], start=1):
        for campo in CAMPOS_HALLAZGO:
            if campo not in h:
                raise ErrorDeInforme(f"Falta el campo '{campo}' en el hallazgo numero {i}.")
        if h["gravedad"] not in GRAVEDADES:
            raise ErrorDeInforme(f"Gravedad no valida en el hallazgo {h['id']}: '{h['gravedad']}'.")


def tarjeta(h, destacada=False):
    codigo = f'<span class="tool">({esc(h["codigo_herramienta"])})</span>' if h["codigo_herramienta"] else ""
    clase = "card destacada" if destacada else "card"
    casilla = (
        f'<label class="check"><input type="checkbox"> Hecho</label>' if destacada else ""
    )
    return f"""
<article class="{clase} g-{esc(h['gravedad'])}" data-g="{esc(h['gravedad'])}" data-c="{esc(h['categoria'])}" data-o="{esc(h['origen'])}">
  <header>
    <span class="badge b-{esc(h['gravedad'])}">{ETIQUETA_GRAVEDAD[h['gravedad']]}</span>
    <span class="chip">{esc(h['categoria'])}</span>
    <span class="chip chip-o">{esc(h['origen'])}</span>
    <span class="ubic">{esc(h['archivo'])} · línea {esc(h['linea'])}</span>
    {casilla}
  </header>
  <h4>Qué pasa</h4><p>{con_glosario(h['que_pasa'])}</p>
  <h4>Por qué importa</h4><p>{con_glosario(h['por_que_importa'])}</p>
  <div class="antes-despues">
    <div><h4>Antes</h4><pre><code>{esc(h['codigo_antes'])}</code></pre></div>
    <div><h4>Después</h4><pre><code>{esc(h['codigo_despues'])}</code></pre></div>
  </div>
  <h4>Para aprender más</h4><p>{con_glosario(h['para_aprender_mas'])} {codigo}</p>
</article>"""


def grafica(historial, puntuacion_actual):
    """Pequena grafica SVG de la evolucion de la puntuacion."""
    puntos = [p["puntuacion"] for p in historial if isinstance(p.get("puntuacion"), (int, float))]
    if not puntos:
        puntos = [puntuacion_actual]
    ancho, alto, margen = 320, 110, 14
    n = len(puntos)
    coords = []
    for i, valor in enumerate(puntos):
        x = margen + (ancho - 2 * margen) * (i / (n - 1) if n > 1 else 0.5)
        y = alto - margen - (alto - 2 * margen) * max(0, min(100, valor)) / 100
        coords.append((x, y))
    linea = " ".join(f"{x:.1f},{y:.1f}" for x, y in coords)
    circulos = "".join(
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4"><title>{esc(v)} puntos</title></circle>'
        for (x, y), v in zip(coords, puntos)
    )
    texto = "Evolución de tu puntuación" if n > 1 else "Tu primera revisión: aquí empieza tu evolución"
    return (
        f'<svg viewBox="0 0 {ancho} {alto}" role="img" aria-label="{esc(texto)}" class="grafica">'
        f'<line x1="{margen}" y1="{alto - margen}" x2="{ancho - margen}" y2="{alto - margen}" class="eje"/>'
        f'<polyline points="{linea}" class="trazo"/>{circulos}</svg><p class="nota">{esc(texto)}</p>'
    )


def barra_reparto(resumen):
    total = sum(resumen[g] for g in GRAVEDADES) or 1
    partes = "".join(
        f'<span class="seg b-{g}" style="width:{resumen[g] * 100 / total:.1f}%" title="{g}: {resumen[g]}"></span>'
        for g in GRAVEDADES if resumen[g]
    )
    return f'<div class="barra">{partes}</div>'


def anillo(puntuacion):
    p = max(0, min(100, int(puntuacion)))
    circ = 2 * 3.14159 * 52
    relleno = circ * p / 100
    return (
        f'<svg viewBox="0 0 120 120" class="anillo" role="img" aria-label="Puntuación {p} de 100">'
        f'<circle cx="60" cy="60" r="52" class="fondo"/>'
        f'<circle cx="60" cy="60" r="52" class="valor" stroke-dasharray="{relleno:.1f} {circ:.1f}" transform="rotate(-90 60 60)"/>'
        f'<text x="60" y="66" text-anchor="middle" class="numero">{p}</text></svg>'
    )


def opciones(valores):
    return "".join(f'<option value="{esc(v)}">{esc(v)}</option>' for v in valores)


def mensaje_animo(puntuacion, n_altas):
    if n_altas:
        return "Cada problema que arreglas es algo que ya no volverá a fallarte. Empieza por el primero: ¡puedes con ello!"
    if puntuacion >= 90:
        return "¡Gran trabajo! Tu código está en muy buena forma. Sigue cuidando los detalles."
    return "Vas por buen camino. Con pequeños cambios tu código será cada vez más claro y seguro."


def construir_html(datos, historial):
    hallazgos = datos["hallazgos"]
    por_id = {h["id"]: h for h in hallazgos}
    prioritarias = [por_id[i] for i in datos["acciones_prioritarias"] if i in por_id]
    resumen = datos["resumen"]
    archivos = "".join(f"<li>{esc(a['ruta'])}</li>" for a in datos["archivos"])
    positivos = "".join(f"<li>{esc(p)}</li>" for p in datos["positivos"]) or "<li>Sigue así.</li>"
    mejoras = "".join(f"<li>{con_glosario(m)}</li>" for m in datos["mejoras_generales"]) or "<li>Nada que añadir por ahora.</li>"
    prior_html = "".join(tarjeta(h, destacada=True) for h in prioritarias) or "<p>No hay acciones prioritarias: ¡todo en orden!</p>"
    todos_html = "".join(tarjeta(h) for h in hallazgos) or "<p>No se ha encontrado ningún hallazgo.</p>"
    contadores = "".join(
        f'<div class="cont b-{g}"><strong>{resumen[g]}</strong><span>{ETIQUETA_GRAVEDAD[g]}</span></div>'
        for g in GRAVEDADES
    )
    return f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Revisión de código Python</title>
<style>{CSS}</style></head><body><main>
<header class="cabecera">
  <h1>Revisión de tu código Python</h1>
  <p class="meta">{esc(datos['fecha'])} · nivel {esc(datos['nivel'])}</p>
  <ul class="archivos">{archivos}</ul>
  <div class="exportar">
    <button type="button" class="boton" onclick="window.print()">🖨️ Guardar como PDF</button>
    <a class="boton enlace" href="revision.md" download>📝 Descargar Markdown</a>
  </div>
</header>

<section class="panel puntuacion">
  <div>{anillo(datos['puntuacion'])}<p class="nota">Puntuación de 0 a 100</p></div>
  <div>{grafica(historial, datos['puntuacion'])}</div>
</section>

<section class="panel bien"><h2>🌱 Lo que has hecho bien</h2><ul>{positivos}</ul></section>

<section><h2>🎯 Tus tres acciones prioritarias</h2><div class="grid">{prior_html}</div></section>

<section class="panel"><h2>📊 Resumen</h2>
  <div class="contadores">{contadores}</div>{barra_reparto(resumen)}</section>

<section><h2>🔎 Todos los hallazgos</h2>
  <button id="ver-todos" class="boton" aria-expanded="false">Ver todos ({len(hallazgos)})</button>
  <div id="todos" class="oculto">
    <div class="filtros">
      <label>Gravedad <select data-filtro="g"><option value="">todas</option>{opciones(GRAVEDADES)}</select></label>
      <label>Categoría <select data-filtro="c"><option value="">todas</option>{opciones(CATEGORIAS)}</select></label>
      <label>Origen <select data-filtro="o"><option value="">todos</option>{opciones(ORIGENES)}</select></label>
    </div>
    <div class="grid">{todos_html}</div>
  </div>
</section>

<section class="panel"><h2>🧭 Mejoras generales del proyecto</h2><ul>{mejoras}</ul></section>

<footer class="animo"><p>{esc(mensaje_animo(datos['puntuacion'], resumen['alta']))}</p></footer>
</main><script>{JS}</script></body></html>"""


def bloque_codigo(codigo):
    """Bloque de codigo con una valla mas larga que cualquier ``` que contenga el texto."""
    valla = "```"
    while valla in str(codigo):
        valla += "`"
    return f"{valla}python\n{str(codigo).rstrip()}\n{valla}"


def construir_markdown(datos):
    """Version en Markdown del informe, con el mismo contenido que el HTML."""
    hallazgos = datos["hallazgos"]
    por_id = {h["id"]: h for h in hallazgos}
    resumen = datos["resumen"]
    icono = {"alta": "🔴", "media": "🟠", "baja": "🟢"}
    lineas = [
        "# Revisión de tu código Python", "",
        f"**Fecha:** {datos['fecha']} · **Nivel:** {datos['nivel']} · **Puntuación:** {datos['puntuacion']}/100", "",
        "**Archivos revisados:**", "",
        *[f"- `{a['ruta']}`" for a in datos["archivos"]], "",
        "## 🌱 Lo que has hecho bien", "",
        *([f"- {p}" for p in datos["positivos"]] or ["- Sigue así."]), "",
        "## 🎯 Tus tres acciones prioritarias", "",
    ]
    for i in datos["acciones_prioritarias"]:
        h = por_id.get(i)
        if h:
            lineas.append(f"- [ ] **{h['id']}** · {h['que_pasa']} (`{h['archivo']}`, línea {h['linea']})")
    if not datos["acciones_prioritarias"]:
        lineas.append("No hay acciones prioritarias: ¡todo en orden!")
    lineas += ["", "## 📊 Resumen", "",
               "| Gravedad | Hallazgos |", "|---|---|",
               *[f"| {icono[g]} {ETIQUETA_GRAVEDAD[g]} | {resumen[g]} |" for g in GRAVEDADES], "",
               "## 🔎 Todos los hallazgos", ""]
    for h in hallazgos:
        codigo = f" ({h['codigo_herramienta']})" if h["codigo_herramienta"] else ""
        lineas += [
            f"### {icono[h['gravedad']]} {h['id']} · {ETIQUETA_GRAVEDAD[h['gravedad']]} · {h['categoria']}", "",
            f"`{h['archivo']}` · línea {h['linea']} · origen: {h['origen']}", "",
            f"**Qué pasa:** {h['que_pasa']}", "",
            f"**Por qué importa:** {h['por_que_importa']}", "",
            "**Antes:**", "", bloque_codigo(h["codigo_antes"]), "",
            "**Después:**", "", bloque_codigo(h["codigo_despues"]), "",
            f"**Para aprender más:** {h['para_aprender_mas']}{codigo}", "",
        ]
    if not hallazgos:
        lineas += ["No se ha encontrado ningún hallazgo.", ""]
    lineas += ["## 🧭 Mejoras generales del proyecto", "",
               *([f"- {m}" for m in datos["mejoras_generales"]] or ["- Nada que añadir por ahora."]), "",
               "---", "", f"*{mensaje_animo(datos['puntuacion'], resumen['alta'])}*", ""]
    return "\n".join(lineas)


CSS = """
:root{--alta:#d64545;--media:#e8892b;--baja:#2a9d8f;--fondo:#f5f7fb;--tinta:#1f2937;--suave:#6b7280}
*{box-sizing:border-box}
body{margin:0;background:var(--fondo);color:var(--tinta);font:16px/1.55 system-ui,Segoe UI,sans-serif}
main{max-width:880px;margin:0 auto;padding:24px 16px 56px}
h1{margin:.2em 0}h2{margin:1.6em 0 .6em}h4{margin:.9em 0 .2em;font-size:.85rem;color:var(--suave);text-transform:uppercase;letter-spacing:.04em}
.meta,.nota{color:var(--suave);font-size:.9rem}.archivos{color:var(--suave);padding-left:1.2em;margin:.3em 0}
.panel{background:#fff;border-radius:16px;box-shadow:0 2px 10px rgba(0,0,0,.06);padding:18px 22px;margin:18px 0}
.puntuacion{display:grid;grid-template-columns:auto 1fr;gap:24px;align-items:center}
.anillo{width:130px}.anillo .fondo{fill:none;stroke:#e5e7eb;stroke-width:12}
.anillo .valor{fill:none;stroke:var(--baja);stroke-width:12;stroke-linecap:round}.anillo .numero{font-size:34px;font-weight:700;fill:var(--tinta)}
.grafica{width:100%;max-width:340px}.grafica .eje{stroke:#d1d5db}.grafica .trazo{fill:none;stroke:var(--baja);stroke-width:3}.grafica circle{fill:var(--baja)}
.bien{border-left:6px solid var(--baja)}
.grid{display:grid;gap:16px}
.card{background:#fff;border-radius:16px;box-shadow:0 2px 10px rgba(0,0,0,.06);padding:16px 20px;border-left:6px solid var(--baja)}
.card.g-alta{border-left-color:var(--alta)}.card.g-media{border-left-color:var(--media)}.card.destacada{box-shadow:0 4px 16px rgba(0,0,0,.12)}
.card header{display:flex;flex-wrap:wrap;gap:8px;align-items:center}.ubic{color:var(--suave);font-size:.85rem;margin-left:auto}
.badge{color:#fff;border-radius:999px;padding:2px 12px;font-size:.8rem;font-weight:600}
.b-alta{background:var(--alta)}.b-media{background:var(--media)}.b-baja{background:var(--baja)}
.chip{background:#eef1f6;border-radius:999px;padding:2px 10px;font-size:.8rem}.chip-o{background:#e6f4f2}
.antes-despues{display:grid;grid-template-columns:1fr 1fr;gap:12px}
pre{margin:0;background:#111827;color:#e5e7eb;border-radius:10px;padding:10px 12px;overflow:auto;font-size:.85rem}
.tool{color:var(--suave);font-size:.85rem}.check{font-size:.85rem}
.contadores{display:flex;gap:12px;flex-wrap:wrap}
.cont{border-radius:14px;color:#fff;padding:10px 20px;display:flex;flex-direction:column;align-items:center;min-width:100px}.cont strong{font-size:1.8rem;line-height:1.1}
.barra{display:flex;height:14px;border-radius:999px;overflow:hidden;background:#e5e7eb;margin-top:14px}.seg{display:block;height:100%}
.exportar{display:flex;gap:10px;flex-wrap:wrap;margin-top:12px}.enlace{text-decoration:none;display:inline-block}
.boton{background:var(--tinta);color:#fff;border:0;border-radius:999px;padding:10px 22px;font-size:1rem;cursor:pointer}
.oculto{display:none}.filtros{display:flex;gap:14px;flex-wrap:wrap;margin:16px 0}.filtros select{font:inherit;padding:4px 8px;border-radius:8px}
.animo{text-align:center;margin-top:32px;font-size:1.1rem;color:var(--suave)}
.gl{border-bottom:2px dotted var(--media);cursor:help;position:relative}
.gl:hover::after,.gl:focus::after{content:attr(data-tip);position:absolute;left:0;top:1.6em;z-index:5;width:240px;background:var(--tinta);color:#fff;padding:8px 10px;border-radius:8px;font-size:.85rem;line-height:1.4}
@media(max-width:600px){.puntuacion,.antes-despues{grid-template-columns:1fr}.ubic{margin-left:0;width:100%}}
@media print{body{background:#fff}.boton,.exportar,.filtros,.check{display:none}#todos{display:block!important}.card,.panel{box-shadow:none;border:1px solid #ddd;break-inside:avoid}}
"""

JS = """
const boton=document.getElementById('ver-todos'),todos=document.getElementById('todos');
boton.addEventListener('click',()=>{const a=todos.classList.toggle('oculto');boton.setAttribute('aria-expanded',String(!a));});
const filtros=[...document.querySelectorAll('[data-filtro]')];
function aplicar(){const v=Object.fromEntries(filtros.map(f=>[f.dataset.filtro,f.value]));
todos.querySelectorAll('.card').forEach(c=>{c.style.display=['g','c','o'].every(k=>!v[k]||c.dataset[k]===v[k])?'':'none';});}
filtros.forEach(f=>f.addEventListener('change',aplicar));
"""


def main():
    try:
        datos = cargar_json(ENTRADA)
        validar(datos)
        historial = cargar_json(HISTORIAL) if HISTORIAL.exists() else []
        if not isinstance(historial, list):
            historial = []
    except ErrorDeInforme as error:
        sys.stderr.write(f"Error: {error}\n")
        return 1
    SALIDA.parent.mkdir(exist_ok=True)
    SALIDA.write_text(construir_html(datos, historial), encoding="utf-8")
    SALIDA_MD.write_text(construir_markdown(datos), encoding="utf-8")
    print(f"Informe creado: {SALIDA}")
    print(f"Version Markdown: {SALIDA_MD}")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
