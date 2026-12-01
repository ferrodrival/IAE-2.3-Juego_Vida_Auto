# exp1: la partitura del Juego de la Vida y su autorreparación

**Objetivo.** ¿Se puede herir una pieza compuesta por el Juego de la Vida y que se repare sola con reglas locales, a ciegas o con guía?

**Hipótesis.** Con guía (conociendo la duración de las notas sanas) se repara más que a ciegas, porque la herida parte las notas y a ciegas se miden más cortas.

**Métodos.** Columna lectora, notas alargadas a 5 tiempos como mínimo, herida de 8 columnas + 5 % de borrado + 1 % de ruido; detector de un solo bloque, ley del puente (solo en la herida) y ley de compañía hasta que nada cambia.

**Problemas.** Patrón aleatorio, semilla 1, 16 notas, 64 tiempos, escala blues; 10 posiciones de la herida (semillas del daño 0 a 9).

**Indicadores.** Daño arreglado: porcentaje de las celdas alteradas por el daño que vuelven a su valor sano (más alto es mejor).

## Bitácora de hallazgos

- 2026-09-08: reescribir toda la matriz dejaba la pieza peor que herida; se cambió a añadir solo dentro de la herida. Quedarse con un solo bloque bajó las notas mal inventadas de 109 a 34.
- 2026-11-30: con el código actual, mediana de 46.5 % con guía y 38.5 % a ciegas; la guía gana en 10 de 10. Con la herida en 44 a 52, a ciegas solo 1.7 %.
