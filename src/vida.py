"""El Juego de la Vida y su lectura como piano roll (tiempo en horizontal, notas en vertical)."""
import numpy as np

# Parámetros que fija el notebook con configurar(...). Los que valen None empiezan así a propósito:
# si alguno falta, la función que lo usa falla en vez de correr con un valor inventado. Los que
# tienen valor aparecen en un valor por defecto de una función y llevan el del notebook.
PATRONES = None


def configurar(**parametros):
    """Fija los parámetros del módulo (los mismos nombres que en el notebook)."""
    for nombre, valor in parametros.items():
        if nombre not in ('PATRONES',):
            raise KeyError("parámetro desconocido: " + nombre)
        globals()[nombre] = valor


def mostrar(matriz, vivo="#", vacio="."):    # *VAR* los caracteres del dibujo de texto
    """Imprime una matriz como texto: se ve el estado sin necesidad de graficar."""
    for fila in np.asarray(matriz):
        print("".join(vivo if v > 0.5 else vacio for v in fila))


def contar_vecinas(tablero):
    """
    Cuántas células vivas hay alrededor de cada casilla, sumando las 8 versiones
    desplazadas del tablero. Los bordes se pegan entre sí, por eso np.roll:
    lo que sale por un lado entra por el otro.
    """
    return sum(np.roll(np.roll(tablero, df, 0), dc, 1)
               for df in (-1, 0, 1) for dc in (-1, 0, 1) if (df, dc) != (0, 0))


def paso_vida(tablero):
    """Una generación: nace con 3 vecinas, sobrevive con 2 o 3, si no muere."""
    vecinas = contar_vecinas(tablero)
    # *VAR* AQUÍ VIVEN LAS REGLAS DE CONWAY. Cambiar estos números cambia el universo:
    #       nace con exactamente 3 vecinas, sobrevive con 2 o 3. Es la regla "B3/S23".
    #       Prueba (vecinas == 3) | ((tablero == 1) & ((vecinas == 2) | (vecinas == 3)))
    #       o variantes como B36/S23 ("HighLife") para obtener texturas muy distintas.
    return ((vecinas == 3) | ((tablero == 1) & (vecinas == 2))).astype(int)


def crear_tablero(filas, columnas, patron):
    """Tablero inicial: relleno al azar, o con un patrón clásico puesto en el centro."""
    if patron == "aleatorio":
        # *VAR* 0.35 = densidad inicial de la sopa aleatoria.
        #       Por debajo de 0.2 la colonia se muere pronto y la pieza queda vacía;
        #       por encima de 0.5 se ahoga y también muere. 0.3-0.4 es la zona buena.
        return (np.random.random((filas, columnas)) < 0.35).astype(int)

    tablero = np.zeros((filas, columnas), dtype=int)
    for f, c in PATRONES[patron]:
        tablero[f + filas // 2, c + columnas // 2] = 1
    return tablero


def generar_piano_roll(n_notas, n_tiempos, patron, ancho=32):
    # *VAR* ancho = columnas del tablero de Vida (NO del piano roll).
    #       Más ancho da más sitio para que las estructuras se muevan antes de dar
    #       la vuelta por el borde, así que la pieza cambia aunque todo lo demás sea igual.
    """
    Corre el Juego de la Vida y anota, generación tras generación, lo que pasa
    por la columna del centro. Cada generación se convierte en una columna.
    """
    tablero = crear_tablero(n_notas, ancho, patron)
    # *VAR* lectora = qué columna del tablero "se escucha". Es la aguja del tocadiscos.
    #       Cámbiala (por ejemplo a 0, 5 o 20) y obtienes una pieza distinta de la MISMA
    #       simulación: es como escuchar el mismo cuarto desde otro sitio.
    lectora = ancho // 2

    piano_roll = np.zeros((n_notas, n_tiempos), dtype=int)
    for t in range(n_tiempos):
        piano_roll[:, t] = tablero[:, lectora]
        tablero = paso_vida(tablero)

    return piano_roll
