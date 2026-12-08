---
description: Corrige un hallazgo concreto del ultimo informe, explicando cada cambio y pidiendo confirmacion
argument-hint: id del hallazgo, por ejemplo H1
---

Argumentos recibidos: $ARGUMENTS

Aplica la correccion de un hallazgo, con permiso expreso de la persona.

1. Lee informes/hallazgos.json y busca el hallazgo cuyo id sea el indicado. Si no existe o no hay informe, di que falta y sugiere lanzar /revisar.
2. Comprueba que el archivo no ha cambiado desde la revision: compara su sha256 actual con el hash guardado en el informe. Si difiere, avisa de que el informe esta desactualizado y sugiere /revisar antes de seguir.
3. Muestra el problema (que_pasa y por_que_importa) y el cambio exacto que propones, con el antes y el despues. Adapta codigo_despues al archivo real: no lo copies a ciegas.
4. Pregunta una sola vez si quiere aplicarlo y espera la respuesta. No edites nada antes de que diga que si.
5. Si dice que si, aplica solo ese cambio y explica en una o dos frases que ha cambiado y por que. No arregles nada mas.
6. Termina recordando que puede lanzar /revisar para comprobar que el problema ha desaparecido.
