"""runOne: una pieza sintética de notas largas, un daño y una reparación, para observar el método paso a paso.
No reporta resultados (la pieza no es la del Juego de la Vida)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np
from src.reparacion import danar, reparar, evaluar

roll = np.zeros((8, 48), dtype=int)
for f in range(8):
    for inicio in range(f % 3, 48, 12):
        roll[f, inicio:inicio + 9] = 1          # notas de 9 tiempos con silencios de 3
np.random.seed(3)          # la herida cae a la mitad de la pieza
herido, corte = danar(roll, 6, 0.0, 0.0)
curado = reparar(herido, 9, 4, 20)
print("herida en las columnas", corte, "| daño arreglado: {:.1f} %".format(evaluar(curado, roll, herido, corte)[2]))
