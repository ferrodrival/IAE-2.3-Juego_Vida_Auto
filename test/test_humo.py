"""Pruebas rápidas de src/vida.py y src/reparacion.py."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np
from src.vida import paso_vida
from src.reparacion import danar


def test_el_parpadeador_oscila():
    t = np.zeros((5, 5), dtype=int)
    t[2, 1:4] = 1
    assert np.array_equal(paso_vida(paso_vida(t)), t) and not np.array_equal(paso_vida(t), t)


def test_la_herida_tiene_el_ancho_pedido():
    np.random.seed(0)
    roll = np.ones((4, 30), dtype=int)
    herido, (ini, fin) = danar(roll, 8, 0.0, 0.0)
    assert fin - ini == 8 and herido[:, ini:fin].sum() == 0
