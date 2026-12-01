# El Juego de la Vida como partitura y su autorreparación

Un autómata que compone un MIDI y una reparación local inspirada en Moreno et al. (2026) (bitácora, 2.3).

## Resultados

Con guía, la reparación arregla más daño que a ciegas en las 10 posiciones de la herida: la mediana del daño arreglado es 46.5 % con guía y 38.5 % a ciegas. Los MIDI de la pieza sana, herida y reparada están en `exp/exp1_partitura_reparacion/AC_musica/`.

Para verlos: `python ejecutar.py` (unos 5 s; ver «Cómo correrlo»). Los notebooks de `exp/` también se pueden leer aquí en GitHub con sus salidas guardadas.

![La pieza del Juego de la Vida sana, herida y reparada con guía y a ciegas (semilla del daño 3).](exp/exp1_partitura_reparacion/figs/piano_roll_semilla_3.png)

*La pieza del Juego de la Vida sana, herida y reparada con guía y a ciegas (semilla del daño 3).*

![Daño arreglado con guía y a ciegas en 10 posiciones de la herida.](exp/exp1_partitura_reparacion/figs/reparacion_10_semillas.png)

*Daño arreglado con guía y a ciegas en 10 posiciones de la herida.*

Tablas: [`reparacion_10_semillas.csv`](exp/exp1_partitura_reparacion/tables/reparacion_10_semillas.csv).

## Estructura

- `src/`: el código del método (las funciones, sin cambios respecto al notebook original) y `DESIGN.md`.
- `exp/README.md`: el índice de experimentos. Cada `exp/expN_*/` tiene su `README.md` (objetivo, hipótesis,
  métodos, problemas, indicadores y bitácora de hallazgos), el notebook con sus salidas guardadas, `figs/` y `tables/`.
- `ejecutar.py`: corre los experimentos y muestra sus resultados (las cifras de la bitácora).
- `exp/runOne.py`: una corrida pequeña para ver el método paso a paso, aparte de los resultados.
- `test/test_humo.py`: pruebas rápidas de las funciones de `src/` (`python -m pytest test`).

## Cómo correrlo

```
pip install -r requirements.txt
python ejecutar.py
```

`ejecutar.py` corre de principio a fin el notebook de cada experimento, imprime sus cifras y vuelve a guardar las
figuras y las tablas; no necesita Jupyter. Para abrir un notebook con las gráficas en pantalla:

```
pip install notebook
jupyter notebook exp/exp1_partitura_reparacion/exp1_partitura_reparacion.ipynb
```

## Licencia

El código se publica con licencia MIT (ver `LICENSE`).
