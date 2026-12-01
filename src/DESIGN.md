# Diseño

- Sin redundancia no hay reparación: `sostener` alarga las notas antes del daño.
- La reparación solo añade dentro de la herida detectada; reescribir toda la pieza la empeoraba.
- El detector se queda con un bloque contiguo: sin ese filtro se inventaban notas lejos de la herida.

- Las funciones se copiaron del notebook original sin cambiar una línea; por eso los resultados son los mismos.
- Las variables globales que leían en el notebook ahora son parámetros del módulo: empiezan en `None` y el notebook
  los fija con `configurar(...)` justo después de definirlos. Si falta uno, la función falla en voz alta.
- Se agrupan por tema en pocos módulos, no una función por archivo: son funciones cortas que se leen juntas.
