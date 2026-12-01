# El Juego de la Vida como partitura y su autorreparación

Un autómata que compone un MIDI y una reparación local inspirada en Moreno et al. (2026) (bitácora, 2.3).

## Estructura

- `src/`: el código del método (las funciones, sin cambios respecto al notebook original) y `DESIGN.md`.
- `exp/README.md`: el índice de experimentos. Cada `exp/expN_*/` tiene su `README.md` (objetivo, hipótesis,
  métodos, problemas, indicadores y bitácora de hallazgos), el notebook con sus salidas guardadas, `figs/` y `tables/`.
- `exp/runOne.py`: una sola corrida para observar el método (no reporta resultados).
- `test/test_humo.py`: pruebas rápidas de las funciones de `src/` (`python -m pytest test`).

## Cómo correrlo

```
pip install -r requirements.txt
```

Abre el notebook de cada experimento y ejecuta todas las celdas (corre desde su propia carpeta).

## Licencia

El código se publica con licencia MIT (ver `LICENSE`).
