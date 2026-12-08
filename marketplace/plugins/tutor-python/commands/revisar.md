---
description: Revisa el codigo Python preparado para commit con ruff, bandit y el agente revisor-python, y genera el informe HTML didactico
argument-hint: opcional - todo, o un nivel (principiante, intermedio, avanzado)
---

Argumentos recibidos: $ARGUMENTS

Sigue estos pasos en orden. ruff y bandit estan en .venv del proyecto (Scripts/ en Windows, bin/ en Linux y Mac); si no, usa los del PATH. Si falta alguno, NO sigas todavia: pregunta a la persona si quiere que los instales con pip install ruff bandit (en su entorno virtual si tiene uno). Instalalos solo si responde que si; si dice que no, explica como hacerlo ella y para.

1. Lista de archivos: si el argumento es todo, usa todos los .py del proyecto, ignorando venv, .venv, env, __pycache__, build y dist. Si no, usa los preparados para commit con: git diff --cached --name-only --diff-filter=ACM -- '*.py'. Si no hay ninguno preparado, usa los modificados segun git status y avisa de ello.
2. Calcula el hash sha256 de cada archivo.
3. Ejecuta ruff check --output-format json y bandit -q -f json sobre esos archivos y guarda sus resultados en la carpeta informes/ del proyecto (crea la carpeta si no existe; conviene anadirla a .gitignore).
4. Llama al agente revisor-python pasandole la lista con hashes, los resultados de ruff y bandit, y el nivel (principiante si no se indica).
5. Comprueba que su respuesta es un JSON valido con todos los campos (fecha, nivel, archivos, resumen, puntuacion, hallazgos, positivos, mejoras_generales, acciones_prioritarias) y guardala en informes/hallazgos.json. Si no es valido, pidele una vez que lo corrija.
6. Anade la fecha y la puntuacion a informes/historial.json (una lista de objetos con fecha y puntuacion; creala si no existe).
7. Ejecuta: python "${CLAUDE_PLUGIN_ROOT}/scripts/generar_informe.py" (desde la raiz del proyecto) para crear informes/revision.html y su version informes/revision.md (exportables a PDF y Markdown).
8. Borra los JSON temporales de ruff y bandit y resume en pocas lineas: hallazgos por gravedad, puntuacion y las tres acciones prioritarias.
