# Tutor Python · Revisor de código con Claude Code

Revisa código Python con ruff y bandit, explica los problemas con palabras sencillas
(skill `criterios-python` + agente `revisor-python`) y genera un informe HTML.
Un doble hook detiene los commits con problemas graves.

## Preparación (una sola vez)

```powershell
python -m venv .venv                      # probado con Python 3.14
.venv\Scripts\python -m pip install -r requirements.txt
git init
git config core.hooksPath .githooks       # activa el hook de git del proyecto
```

En Linux o Mac el entorno se activa con `.venv/bin/...` y el hook necesita `chmod +x .githooks/pre-commit`.
Si ruff o bandit no están instalados, el hook avisa y **no bloquea**.

## Uso

- `/revisar` revisa los archivos preparados con `git add` (`/revisar todo` revisa todo el proyecto;
  `/revisar intermedio` cambia el nivel). Crea `informes/hallazgos.json`, `informes/historial.json`
  e `informes/revision.html`.
- `git commit` con un problema grave queda detenido, tanto desde la terminal como si lo hace Claude.

## Demo

1. `git add ejemplos/ejemplo_defectos.py` y `git commit -m "demo"`: el commit se detiene (contraseña en el código).
2. `/revisar` y abrir `informes/revision.html`.
3. Plan B si algo falla: abrir `plan-b/revision.html` (informe ya generado, con su `hallazgos.json`).

## Instalarlo como plugin

```text
/plugin marketplace add RzkRepo/tutor-python
/plugin install tutor-python@tutor-python-marketplace
```

Más detalles en `marketplace/plugins/tutor-python/README.md`.

## Piezas

| Pieza | Ruta |
|---|---|
| Skill | `.claude/skills/criterios-python/SKILL.md` |
| Agente (solo lectura) | `.claude/agents/revisor-python.md` |
| Comando | `.claude/commands/revisar.md` |
| Script de bloqueo | `.claude/hooks/bloquear_si_graves.py` |
| Hook de Claude Code | `.claude/settings.json` |
| Hook de git | `.githooks/pre-commit` |
| Generador del informe | `herramientas/generar_informe.py` |
