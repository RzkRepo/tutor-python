# tutor-python

Plugin de Claude Code para quien aprende Python. Revisa tu código con ruff y bandit,
te explica los problemas con palabras sencillas y detiene los commits con fallos graves.

## Qué incluye

| Pieza | Para qué sirve |
|---|---|
| Skill `criterios-python` | Los criterios de revisión (legibilidad, nombres, comentarios, errores típicos, seguridad) |
| Agente `revisor-python` | Revisa los archivos en modo solo lectura y devuelve los hallazgos |
| `/tutor-python:revisar` | Lanza la revisión y crea `informes/revision.html` y `informes/revision.md` |
| `/tutor-python:explicar` | Explica un archivo o función línea a línea |
| `/tutor-python:ejercicio` | Propone un reto sobre tus problemas más repetidos |
| `/tutor-python:corregir H1` | Arregla un hallazgo, explicando el cambio y pidiendo confirmación |
| Hook de Claude Code | Si Claude hace un commit con problemas graves, se detiene |

Los comandos de un plugin llevan delante el nombre del plugin (`/tutor-python:revisar`).

## Exportar el informe

En `informes/revision.html` hay dos botones: **Guardar como PDF** (usa la impresión del navegador) y **Descargar Markdown**. El archivo `informes/revision.md` se crea siempre junto al HTML.

## Instalación

Desde GitHub:

```text
/plugin marketplace add RzkRepo/tutor-python
/plugin install tutor-python@tutor-python-marketplace
```

O, con una copia local del repositorio, sustituye `RzkRepo/tutor-python` por `./` (la carpeta que contiene `.claude-plugin/marketplace.json`).

## Requisitos en tu proyecto

1. Python 3 y, en el entorno de tu proyecto, ruff y bandit: `pip install ruff bandit`.
   Si faltan, el hook avisa y **no bloquea** nada, y `/tutor-python:revisar` te pregunta si quieres que los instale (solo lo hace si dices que sí).
2. Que tu proyecto sea un repositorio git (`git init`).
3. Añade `informes/` a tu `.gitignore`.

## Hook de git (opcional, para commits desde tu terminal)

El hook de git **no viaja dentro del plugin**. Para activarlo, copia `scripts/bloquear_si_graves.py`
a `.claude/hooks/` de tu proyecto, crea `.githooks/pre-commit` con:

```sh
#!/bin/sh
python .claude/hooks/bloquear_si_graves.py --desde-git
```

y ejecuta `git config core.hooksPath .githooks` (en Linux y Mac, además `chmod +x .githooks/pre-commit`).

## Ejemplo de uso

1. `git add mi_archivo.py`
2. `/tutor-python:revisar` y abre `informes/revision.html`.
3. `/tutor-python:corregir H1` para arreglar el primer problema paso a paso.
4. `/tutor-python:ejercicio` para practicar lo que más se te repite.
