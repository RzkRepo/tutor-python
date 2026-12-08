---
name: criterios-python
description: Criterios personales para revisar codigo Python de personas que empiezan a programar (legibilidad, nombres, comentarios, errores tipicos y seguridad) y formato de los hallazgos. Usala cuando se pida revisar, auditar o evaluar codigo Python.
---

# Criterios de revision de codigo Python

Objetivo: que quien empieza entienda que mejorar y por que.
Revisa sin modificar ningun archivo.

## Como combinar herramientas e IA

- Si hay resultados de ruff y bandit, usalos como base: no repitas a mano lo que ya detectan.
- Tu trabajo es explicarlos con palabras sencillas y anadir lo que no ven: nombres, comentarios, cabeceras y diseno.
- Marca en cada hallazgo su origen: ruff, bandit o ia.

## Nivel de exigencia

- principiante (por defecto): maximo 3 hallazgos de gravedad baja por archivo.
- intermedio: maximo 6 hallazgos de gravedad baja por archivo.
- avanzado: sin limite.

## 1. Legibilidad

- Sigue PEP 8 (longitud de linea, espacios, imports ordenados).
- Cada funcion hace una sola cosa y es corta.
- Evita anidamientos profundos y logica repetida.

## 2. Nombres autoexplicativos

- Variables y funciones en minusculas con guiones bajos.
- Clases con mayuscula inicial en cada palabra.
- Prohibidos los nombres vagos (data, x, temp, cosa) salvo en bucles muy cortos.
- El nombre debe explicar que hace o que contiene sin leer el cuerpo.

## 3. Comentarios y cabeceras (criterio prioritario)

- Cabecera obligatoria en cada archivo: que hace, para que sirve y de que depende. Si falta: gravedad media.
- Docstring obligatorio en funciones y clases publicas de mas de 5 lineas: que hace, parametros y valor que devuelve. Si falta: gravedad baja.
- Comentarios de tramo: solo se senalan en funciones de mas de 15 lineas que no tengan ninguno.
- Senala tambien lo contrario: comentarios que repiten el codigo sin explicar el por que.
- Maximo 3 hallazgos de comentarios por archivo. Si el mismo problema se repite, agrupalo en un solo hallazgo.

## 4. Errores tipicos de Python

- Argumentos mutables por defecto (listas o diccionarios).
- except sin tipo concreto o que se traga el error en silencio.
- Archivos abiertos sin usar with.
- Comparar con None usando == en vez de is.
- Imports y variables sin usar.

## 5. Seguridad basica

- Contrasenas, claves o tokens escritos en el codigo.
- Uso de eval o exec.
- Consultas SQL construidas concatenando texto.
- Comandos de sistema con entradas sin validar.

## Escala de gravedad

- Alta: fallo de seguridad o error que puede romper el programa.
- Media: mala practica que dificulta mantener el codigo, o falta de cabecera.
- Baja: estilo, nombres mejorables o comentarios ausentes.

Casos concretos, para que el resultado sea siempre el mismo:
- except vacio o sin tipo concreto: media.
- Import o variable sin usar, y comentarios de tramo ausentes: baja.
- Contrasena o clave escrita en el codigo: alta.
- Si hay mas hallazgos de gravedad baja que el limite del nivel, conserva los que mas ayuden a aprender.

## Formato de cada hallazgo

Usa exactamente los campos del esquema de hallazgos.json: id, archivo, linea, categoria (legibilidad, nombres, comentarios, errores o seguridad), gravedad (alta, media o baja), origen (ruff, bandit o ia), codigo_herramienta, que_pasa, por_que_importa, codigo_antes, codigo_despues y para_aprender_mas.

## Tono

- Palabras sencillas; si usas un termino tecnico, explicalo en una frase.
- Habla de problemas, no de errores de la persona.
- Incluye siempre algo positivo.
- El codigo tecnico de la herramienta (por ejemplo B105) va al final y entre parentesis.
