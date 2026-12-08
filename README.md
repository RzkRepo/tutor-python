<div align="center">

# 🐍 Tutor Python

### Un revisor de código que **explica**, no que regaña

*Skill + agente + automatización + informe HTML, todo con Claude Code.*

![Python](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)
![ruff](https://img.shields.io/badge/lint-ruff-D7FF64?logo=ruff&logoColor=black)
![bandit](https://img.shields.io/badge/seguridad-bandit-orange)
![Claude Code](https://img.shields.io/badge/hecho%20con-Claude%20Code-D97757)
![Plugin](https://img.shields.io/badge/plugin-instalable-2a9d8f)

**[👀 Ver el informe de ejemplo](https://htmlpreview.github.io/?https://github.com/RzkRepo/tutor-python/blob/main/plan-b/revision.html)** · **[📦 Instalar el plugin](#-instalación)** · **[🎬 Demo en 5 minutos](#-demo-en-5-minutos)**

</div>

---

## 📖 Índice

1. [La idea en 30 segundos](#-la-idea-en-30-segundos)
2. [Cómo funciona](#-cómo-funciona)
3. [Las cuatro piezas del trabajo](#-las-cuatro-piezas-del-trabajo)
4. [Qué hay en el repositorio](#-qué-hay-en-el-repositorio)
5. [Verlo en acción](#-verlo-en-acción)
6. [Instalación](#-instalación)
7. [Cómo se usa](#-cómo-se-usa)
8. [El doble hook](#-el-doble-hook-el-portero-del-commit)
9. [El informe HTML](#-el-informe-html)
10. [Demo en 5 minutos](#-demo-en-5-minutos)
11. [Decisiones de diseño](#-decisiones-de-diseño)
12. [Lo que aprendí al construirlo](#-lo-que-aprendí-al-construirlo)
13. [Cómo se ha verificado](#-cómo-se-ha-verificado)
14. [Limitaciones](#-limitaciones-con-honestidad)
15. [Ideas para ampliarlo](#-ideas-para-ampliarlo)

---

## 💡 La idea en 30 segundos

> **El problema.** Quien empieza a programar no sabe si su código es bueno ni cómo mejorarlo.
> Los linters dicen cosas como `E722 Do not use bare except`… y ahí te quedas.

> **La solución.** Tutor Python combina lo mejor de dos mundos:
>
> | 🛠️ Herramientas (ruff + bandit) | 🧠 IA (Claude) |
> |---|---|
> | Rápidas, deterministas, no se inventan nada | Explican con palabras sencillas |
> | Detectan **qué** falla | Cuentan **por qué** importa y **cómo** arreglarlo |
> | No entienden de nombres ni de comentarios | Revisan nombres, cabeceras y diseño |

El resultado es un **informe visual y amable** (puntuación, tres acciones prioritarias, antes y después de cada problema) y un **portero automático** que impide hacer commit de fallos graves, explicando cómo arreglarlos.

**Para quién:** personas que están aprendiendo Python. **Tono:** hablamos de *problemas del código*, nunca de *errores de la persona*.

---

## ⚙️ Cómo funciona

```mermaid
flowchart LR
    A["git add archivo.py"] --> B["/revisar"]
    B --> C["ruff + bandit<br/>(detectan)"]
    C --> D["Agente revisor-python<br/>(explica y añade)"]
    S["Skill criterios-python<br/>(tus criterios)"] -.-> D
    D --> E["hallazgos.json"]
    E --> F["revision.html<br/>(informe visual)"]
    A --> G{"git commit"}
    G -->|"hay problemas graves"| H["⛔ Commit detenido<br/>+ cómo arreglarlo"]
    G -->|"todo en orden"| I["✅ Commit guardado"]
    E -.->|"si está al día"| H
```

Dos ideas de diseño importantes:

- **El agente solo lee.** No tiene `Bash` ni `Write`: analiza y devuelve un JSON. Quien guarda los archivos es el comando `/revisar`.
- **El portero no usa IA.** Un hook ejecuta comandos, no agentes, y la IA sería lenta. Usa ruff y bandit (milisegundos) y, si existe, el último informe.

---

## 🎓 Las cuatro piezas del trabajo

El curso pide cuatro cosas. Aquí está dónde vive cada una:

| Requisito | Qué es en este proyecto | Dónde está |
|---|---|---|
| 🧩 **Skill nueva desde cero** | `criterios-python`: cinco bloques de criterios, escala de gravedad, tres niveles de exigencia y formato de hallazgos | [`.claude/skills/criterios-python/SKILL.md`](.claude/skills/criterios-python/SKILL.md) |
| 🤖 **Agente** | `revisor-python`: subagente de **solo lectura** (`Read`, `Grep`, `Glob`) que devuelve un JSON | [`.claude/agents/revisor-python.md`](.claude/agents/revisor-python.md) |
| ⚡ **Automatización** | Comando `/revisar` + **doble hook** (git y Claude Code) que bloquea commits con problemas graves | [`.claude/commands/revisar.md`](.claude/commands/revisar.md) · [`.claude/hooks/`](.claude/hooks/bloquear_si_graves.py) · [`.githooks/`](.githooks/pre-commit) |
| 📊 **Artefacto entregable** | Informe HTML de un solo archivo, sin dependencias, con filtros, glosario y gráfica | [`herramientas/generar_informe.py`](herramientas/generar_informe.py) · [ejemplo](https://htmlpreview.github.io/?https://github.com/RzkRepo/tutor-python/blob/main/plan-b/revision.html) |
| 🎁 **Extra: plugin** | Todo empaquetado e instalable, con tres comandos más para aprender | [`marketplace/plugins/tutor-python/`](marketplace/plugins/tutor-python) |

---

## 🗂️ Qué hay en el repositorio

```text
Tutor_python/
├── .claude/
│   ├── skills/criterios-python/SKILL.md   🧩 la skill
│   ├── agents/revisor-python.md           🤖 el agente
│   ├── commands/revisar.md                ⚡ el comando /revisar
│   ├── hooks/bloquear_si_graves.py        🚦 el portero (lógica de bloqueo)
│   └── settings.json                      🪝 hook de Claude Code
├── .githooks/pre-commit                   🪝 hook de git
├── .claude-plugin/marketplace.json        📦 marketplace para instalar desde GitHub
├── herramientas/generar_informe.py        📊 generador del informe HTML
├── ejemplos/ejemplo_defectos.py           🐛 archivo con defectos a propósito (para la demo)
├── marketplace/plugins/tutor-python/      🎁 el plugin empaquetado (+ su README)
├── plan-b/                                🛟 informe ya generado, por si la demo falla
├── informes/                              (revision.html, revision.md…; se crea con /revisar, no se sube a git)
└── requirements.txt                       ruff y bandit
```

---

## 👀 Verlo en acción

### 1. El código con defectos (a propósito)

```python
import os                      # ← no se usa

password = '1234'              # ← ¡contraseña en el código!


def x(datos):                  # ← nombre que no dice nada, sin docstring
    ...
    try:
        valor = int(total)
    except:                    # ← se traga el error en silencio
        pass
    media = total / len(datos) # ← ¿y si la lista está vacía?
```

### 2. El commit se detiene (y explica por qué)

```text
COMMIT DETENIDO: hay 1 problema importante que conviene arreglar antes de guardar.

- Que pasa: Possible hardcoded password: '1234' [ejemplos/ejemplo_defectos.py, linea 3]
  Por que importa: Cualquiera que vea el codigo o el repositorio puede leer y usar esa contrasena.
  Como arreglarlo: Guardala fuera del codigo: password = os.environ['MI_CLAVE'] (B105)

Arregla y vuelve a intentarlo, abre informes/revision.html para ver el detalle o lanza /revisar.
```

### 3. Un hallazgo del informe (resumido)

| | |
|---|---|
| **Gravedad** | 🔴 Importante · seguridad · origen: bandit |
| **Qué pasa** | La contraseña `'1234'` está escrita directamente en el código. |
| **Por qué importa** | Cualquiera que vea el archivo o el repositorio la conoce, aunque la borres después. |
| **Antes** | `password = '1234'` |
| **Después** | `password = os.environ.get('APP_PASSWORD')` |
| **Para aprender más** | Guarda las claves en variables de entorno o en un `.env` que no subas a git. *(B105)* |

> 👉 **[Abre el informe completo de ejemplo](https://htmlpreview.github.io/?https://github.com/RzkRepo/tutor-python/blob/main/plan-b/revision.html)** (puntuación, filtros, glosario emergente, gráfica…).

---

## 📦 Instalación

Hay dos formas. Elige la que prefieras.

### Opción A · Como plugin (recomendada)

Dentro de Claude Code:

```text
/plugin marketplace add RzkRepo/tutor-python
/plugin install tutor-python@tutor-python-marketplace
```

Los comandos llevan el nombre del plugin delante: `/tutor-python:revisar`.

### Opción B · Como proyecto (la del curso)

```powershell
git clone https://github.com/RzkRepo/tutor-python.git
cd tutor-python
python -m venv .venv                       # probado con Python 3.14
.venv\Scripts\python -m pip install -r requirements.txt
git config core.hooksPath .githooks        # activa el hook de git
```

En Linux/Mac: `.venv/bin/...` y `chmod +x .githooks/pre-commit`.

> 🧯 Si ruff o bandit no están instalados, el hook **avisa y no bloquea**. Nunca te deja tirado.

---

## 🕹️ Cómo se usa

### Comandos

| Comando | Qué hace |
|---|---|
| `/revisar` | Revisa los archivos preparados con `git add` y crea el informe (`revision.html` y `revision.md`) |
| `/revisar todo` | Revisa todos los `.py` del proyecto |
| `/revisar intermedio` | Cambia el nivel de exigencia (`principiante` por defecto) |
| `/tutor-python:explicar <archivo o función>` | 🎓 Explica el código línea a línea, adaptado a tu nivel |
| `/tutor-python:ejercicio` | 🏋️ Propone un reto corto sobre tus problemas más repetidos |
| `/tutor-python:corregir H1` | 🔧 Arregla un hallazgo, explicando el cambio y **pidiendo permiso antes** |

*(Los tres últimos vienen con el plugin.)*

### Niveles de exigencia

| Nivel | Máximo de hallazgos *bajos* por archivo |
|---|---|
| 🌱 principiante (por defecto) | 3 |
| 🌿 intermedio | 6 |
| 🌳 avanzado | sin límite |

### Escala de gravedad

| Color | Gravedad | Qué significa | Ejemplos |
|---|---|---|---|
| 🔴 | **Alta** | Fallo de seguridad o error que puede romper el programa | Contraseña en el código, división por cero |
| 🟠 | **Media** | Mala práctica que dificulta mantener el código | `except` vacío, falta de cabecera |
| 🟢 | **Baja** | Estilo, nombres o comentarios mejorables | Nombre `x`, import sin usar |

### Puntuación

Empieza en **100** y resta **15** por cada hallazgo alto, **5** por cada medio y **1** por cada bajo (mínimo 0).
Ejemplo: 2 altos + 2 medios + 3 bajos → `100 − 30 − 10 − 3 =` **57**.

---

## 🚦 El doble hook: el portero del commit

Hay **dos puertas** para que ningún commit se cuele, lo haga quien lo haga:

| Capa | Quién la activa | Dónde vive |
|---|---|---|
| 🪝 **Hook de git** | Tú, desde tu terminal | `.githooks/pre-commit` |
| 🪝 **Hook de Claude Code** (`PreToolUse`) | Claude, cuando ejecuta `git commit` | `.claude/settings.json` (o `hooks.json` del plugin) |

Ambas llaman al mismo script, [`bloquear_si_graves.py`](.claude/hooks/bloquear_si_graves.py), que decide así:

1. Mira los `.py` preparados (`git diff --cached`).
2. Ejecuta **ruff** y **bandit**. Cuentan como **graves**:
   - bandit con severidad `HIGH` o `MEDIUM`, y las contraseñas escritas en el código (`B105`, `B106`, `B107`);
   - ruff con errores de sintaxis o nombres no definidos (`E9`, `F821`).
3. Si existe `informes/hallazgos.json` **y está al día** (comparando hashes sha256), suma sus hallazgos de gravedad alta. Si está caducado, avisa en una línea y lo ignora.
4. Sin problemas graves → deja pasar. Con ellos → **detiene el commit** (código 1 en git, 2 en Claude) con un mensaje de tres líneas por problema.

> 🤖 En la capa de Claude el mensaje termina con una instrucción: *«Explica estos problemas al usuario como a un principiante y ofrécele corregirlos uno a uno»*. Es Claude quien te lo cuenta con sus palabras.

---

## 📊 El informe HTML

Un **único archivo** (`informes/revision.html`), sin librerías ni internet: se abre con doble clic. Está pensado para quien empieza, así que es visual y positivo:

1. **Cabecera** con fecha, nivel y archivos revisados.
2. **Puntuación** de 0 a 100 en un anillo, y **gráfica de evolución** con el historial.
3. 🌱 **Lo que has hecho bien** (siempre se empieza por lo positivo).
4. 🎯 **Tus tres acciones prioritarias**, como tarjetas destacadas con casilla de «Hecho».
5. 📊 **Resumen** con contadores por gravedad y barra de colores.
6. 🔎 **Todos los hallazgos** plegados bajo *Ver todos*, con **filtros** por gravedad, categoría y origen.
7. 🧭 **Mejoras generales** del proyecto.
8. 💪 **Mensaje de ánimo** final.

### 📤 Exportar: PDF y Markdown

El informe se puede llevar a otros sitios con un clic, sin instalar nada:

| Formato | Cómo | Para qué |
|---|---|---|
| 📄 **PDF** | Botón **«🖨️ Guardar como PDF»** del informe (abre la impresión del navegador; elige *Guardar como PDF*) | Entregarlo o imprimirlo. Despliega todos los hallazgos y oculta filtros y botones |
| 📝 **Markdown** | Botón **«📝 Descargar Markdown»**, o directamente el archivo `informes/revision.md` | Pegarlo en un issue, un README, una wiki o unas notas |

El `.md` se genera junto al HTML con el mismo contenido: puntuación, lo positivo, las tres acciones (con casillas), resumen, cada hallazgo con su antes y después, y las mejoras generales.

Cada hallazgo es una tarjeta con *qué pasa*, *por qué importa*, **antes / después** y *para aprender más*. Los términos técnicos (`docstring`, `PEP 8`, `except`…) muestran una **explicación emergente** al pasar el ratón o tocarlos. Se adapta al móvil y, al imprimir, despliega todos los hallazgos.

---

## 🎬 Demo en 5 minutos

| Min | Qué se muestra |
|---|---|
| 0:00 | **El problema:** quien empieza no sabe si su código es bueno |
| 0:30 | **La skill** `criterios-python`: cinco bloques, código muy comentado *sin ruido*, tres niveles |
| 1:30 | **El agente** `revisor-python`: solo lectura, combina ruff + bandit con explicaciones |
| 2:30 | **La automatización:** `git commit` desde la terminal → ⛔ detenido con mensaje claro |
| 4:00 | **El informe:** puntuación, tres acciones prioritarias y una tarjeta con antes y después |
| 4:30 | **Cierre:** lo aprendido y el plugin para quien aprende Python |

🛟 **Plan B** si algo falla: abrir [`plan-b/revision.html`](plan-b/revision.html), un informe ya generado con su `hallazgos.json`.

---

## 🧠 Decisiones de diseño

| Decisión | Por qué |
|---|---|
| El agente **no tiene `Bash` ni `Write`** | Solo lectura *de verdad*: no puede romper nada. El comando `/revisar` guarda los archivos. |
| El hook **no lanza la IA** | Sería lento y un hook ejecuta comandos, no agentes. Usa ruff + bandit + el último informe. |
| **Doble hook** (git + Claude Code) | Cada uno protege un camino distinto hacia el commit. |
| **Esquema único** `hallazgos.json` | Agente, comando, portero y generador hablan el mismo idioma sin sorpresas. |
| **Hashes sha256** de los archivos | Permiten saber si un informe está caducado antes de fiarse de él. |
| Criterio de comentarios **acotado** | Máximo 3 hallazgos de comentarios por archivo y agrupados: nada de ruido. |
| Herramientas primero, IA después | Lo mecánico lo detecta una herramienta; la IA explica y añade lo que no ve. |

<details>
<summary><b>📋 El esquema de <code>hallazgos.json</code></b> (pulsa para desplegar)</summary>

```json
{
  "fecha": "2026-12-08T12:10:03",
  "nivel": "principiante",
  "archivos": [{"ruta": "ejemplos/ejemplo_defectos.py", "hash": "sha256 del archivo"}],
  "resumen": {"alta": 2, "media": 2, "baja": 3},
  "puntuacion": 57,
  "hallazgos": [{
    "id": "H1",
    "archivo": "ejemplos/ejemplo_defectos.py",
    "linea": 3,
    "categoria": "seguridad",
    "gravedad": "alta",
    "origen": "bandit",
    "codigo_herramienta": "B105",
    "que_pasa": "...",
    "por_que_importa": "...",
    "codigo_antes": "password = '1234'",
    "codigo_despues": "password = os.environ.get('APP_PASSWORD')",
    "para_aprender_mas": "..."
  }],
  "positivos": ["..."],
  "mejoras_generales": ["..."],
  "acciones_prioritarias": ["H1", "H2", "H3"]
}
```

- `categoria`: legibilidad, nombres, comentarios, errores o seguridad.
- `gravedad`: alta, media o baja.
- `origen`: ruff, bandit o ia (`codigo_herramienta` va vacío si es de la IA).

</details>

<details>
<summary><b>🧩 Los cinco bloques de la skill</b> (pulsa para desplegar)</summary>

1. **Legibilidad:** PEP 8, funciones cortas y de una sola tarea, poco anidamiento.
2. **Nombres autoexplicativos:** minúsculas con guiones bajos, prohibidos `data`, `x`, `temp`…
3. **Comentarios y cabeceras** *(criterio prioritario)*: cabecera obligatoria en cada archivo, docstring en funciones de más de 5 líneas, comentarios de tramo solo en funciones de más de 15 líneas.
4. **Errores típicos de Python:** argumentos mutables por defecto, `except` vacío, archivos sin `with`, `== None`, imports sin usar.
5. **Seguridad básica:** contraseñas en el código, `eval`/`exec`, SQL concatenado, comandos de sistema con entradas sin validar.

</details>

---

## 🔬 Lo que aprendí al construirlo

Construirlo y *probarlo de verdad* destapó cosas que el plan no decía:

- 🕵️ **Bandit no detecta cualquier contraseña.** Su regla B105 busca nombres como `password` o `secret`; mi `clave = '1234'` pasaba desapercibida. Y además B105 es de gravedad *baja*, así que el portero habría dejado pasar el commit. Solución: renombrar la variable en el ejemplo y tratar B105/B106/B107 como graves.
- 📐 **Un esquema «sugerido» no basta.** En la primera prueba, el agente devolvió `resumen` como texto, `id` como números y frases en vez de ids en las acciones prioritarias. Hubo que concretar los **tipos exactos** de cada campo en el agente.
- 🎯 **Las ambigüedades de la skill se notan al probarla.** Un `except` vacío salía como alta y no como media; ahora hay casos concretos de gravedad.
- ⏱️ **El orden de los hooks importa.** El hook de Claude se evalúa *antes* de ejecutar el comando, así que ve el estado de git anterior.
- 🧳 **Un plugin no es una copia de carpetas.** Los scripts deben escribir en el proyecto de la persona (no en la carpeta del plugin) y el hook de git no viaja dentro del plugin.

---

## ✅ Cómo se ha verificado

| Qué | Resultado |
|---|---|
| Skill sobre el archivo de ejemplo | Detecta los cuatro defectos buscados, ordenados por gravedad |
| Agente `revisor-python` | Devuelve un JSON válido; el resumen coincide con los hallazgos y las acciones apuntan a ids existentes |
| `/revisar` de principio a fin | Crea `hallazgos.json`, `historial.json` y `revision.html` |
| Hook de git | Detiene un commit real con la contraseña en el código |
| Hook de Claude Code | Detuvo un `git commit` hecho por Claude (en vivo) |
| Informe caducado | El portero avisa en una línea y no se fía de él |
| Copia limpia del proyecto | Con un entorno nuevo, el commit se detiene igual |
| Informe HTML | Probado en el navegador: filtros, glosario y vista móvil sin desbordes |
| Exportación | Se genera `revision.md` con el mismo contenido (bloques de código incluidos); el HTML trae los botones de PDF y Markdown |
| Plugin | `claude plugin validate` correcto; **instalado desde GitHub** y habilitado |

---

## ⚠️ Limitaciones (con honestidad)

- 🎲 **La IA no es 100 % repetible.** Dos revisiones del mismo archivo pueden redactar distinto. Por eso la demo usa siempre el mismo archivo con los mismos defectos, y hay un plan B.
- 🧰 El portero busca ruff y bandit en `.venv` o en el `PATH`; si no están, avisa pero **no bloquea**.
- 🪝 El hook de git **no viaja dentro del plugin**: hay que activarlo a mano (el README del plugin lo explica).
- 🧪 Los comandos extra del plugin (`explicar`, `ejercicio`, `corregir`) están escritos y el plugin se instala bien, pero se han ensayado menos que el flujo principal.
- 🐍 Probado con **Python 3.14** en Windows. Debería funcionar en otras versiones recientes y en Linux/Mac, pero no se ha comprobado.

---

## 🚀 Ideas para ampliarlo

- 🤝 Un modo *«arréglalo conmigo»* más guiado (hoy `/corregir` ya hace el primer paso).
- 🧑‍⚖️ Un agente **evaluador independiente** que compruebe que cada `codigo_despues` funciona de verdad.
- 📈 Mostrar en el informe los **problemas que más se repiten** en el historial.
- 🌍 Criterios para **otros lenguajes**, con una skill por lenguaje.

---

<div align="center">

Hecho con ☕, mucha curiosidad y [Claude Code](https://claude.com/claude-code).

*«El mejor código no es el que nunca falla, sino el que se entiende cuando falla.»*

</div>
