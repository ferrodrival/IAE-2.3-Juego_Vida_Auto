"""Daño y autorreparación de la pieza: detector de la herida, ley del puente y ley de compañía."""
import numpy as np
from .vida import contar_vecinas
from .musica import extraer_notas

# Parámetros que fija el notebook con configurar(...). Los que valen None empiezan así a propósito:
# si alguno falta, la función que lo usa falla en vez de correr con un valor inventado. Los que
# tienen valor aparecen en un valor por defecto de una función y llevan el del notebook.
ESCALA = None
NOTA_BASE = None


def configurar(**parametros):
    """Fija los parámetros del módulo (los mismos nombres que en el notebook)."""
    for nombre, valor in parametros.items():
        if nombre not in ('ESCALA', 'NOTA_BASE'):
            raise KeyError("parámetro desconocido: " + nombre)
        globals()[nombre] = valor


def sostener(roll, minimo):
    """
    Alarga cada nota hasta que dure al menos `minimo` columnas.

    Sin esto no hay nada que reparar: una nota de un solo tiempo no se puede
    deducir de sus vecinas. Alargarlas crea la redundancia horizontal que las
    reglas locales necesitan para reconstruir.
    """
    z = np.zeros_like(roll)

    # El módulo 8 ya sabe encontrar las rachas: no hace falta volver a programarlo
    for n in extraer_notas(roll, ESCALA, NOTA_BASE):
        z[n["fila"], n["inicio"]:n["inicio"] + max(n["duracion"], minimo)] = 1

    return z


def duracion_media(roll):
    """Cuánto dura una nota en esta pieza. Es la medida que define su 'estructura'."""
    notas_r = extraer_notas((roll > 0.5).astype(int), ESCALA, NOTA_BASE)
    return np.mean([n["duracion"] for n in notas_r]) if notas_r else 1.0


def danar(roll, corte, borrado, ruido):
    """
    Tres daños a la vez. El corte imita el del artículo: se arranca un trozo
    entero y contiguo, no celdas sueltas. Es el caso difícil, porque deja una
    zona sin ninguna información de la que tirar.
    """
    herido = roll.copy()

    inicio = np.random.randint(0, roll.shape[1] - corte)      # la herida grande
    herido[:, inicio:inicio + corte] = 0

    herido[(np.random.random(roll.shape) < borrado) & (herido == 1)] = 0   # notas perdidas
    herido[(np.random.random(roll.shape) < ruido) & (herido == 0)] = 1     # ruido

    return herido, (inicio, inicio + corte)


def _ensanchar(m, k):
    """Extiende las columnas marcadas k posiciones a cada lado."""
    z = m.copy()
    for d in range(1, k + 1):
        z[d:] |= m[:-d]
        z[:-d] |= m[d:]
    return z


def solo_el_bloque_mayor(m):
    """
    Se queda con el bloque contiguo más ancho y descarta lo demás.

    El daño del artículo es UN trozo arrancado, de una pieza. Así que una columna
    marcada suelta, lejos del resto, es una falsa alarma y no una herida. Sin este
    filtro el sistema inventa notas al otro extremo de la pieza.
    """
    mejor_ancho, mejor_inicio, t = 0, 0, 0

    while t < len(m):
        if not m[t]:
            t += 1
            continue
        inicio = t
        while t < len(m) and m[t]:
            t += 1
        if t - inicio > mejor_ancho:
            mejor_ancho, mejor_inicio = t - inicio, inicio

    z = np.zeros_like(m)
    z[mejor_inicio:mejor_inicio + mejor_ancho] = True
    return z


def zona_danada(v, radio):
    """
    Encuentra la herida: los instantes con mucho menos material que su entorno.
    Se usa la mediana y no la media para que un par de columnas raras no despisten.
    """
    activas = (v > 0.5).sum(axis=0).astype(float)
    marca = np.zeros(len(activas), dtype=bool)

    for t in range(len(activas)):
        a, b = max(0, t - radio), min(len(activas), t + radio + 1)
        vecinas = np.concatenate([activas[a:t], activas[t + 1:b]])
        # *VAR* el 0.5 es la sensibilidad: se marca el instante que tiene menos de la
        #       MITAD de notas que sus vecinos. Súbelo (0.7) y marca más columnas, con
        #       más falsas alarmas; bájalo (0.3) y solo verá las heridas más evidentes.
        marca[t] = len(vecinas) > 0 and activas[t] < 0.5 * np.median(vecinas)

    # El borrado disperso deja supervivientes que parten la herida en trozos:
    # los volvemos a unir cerrando los huecos de hasta 3 columnas.
    # *VAR* ese 3 es el hueco máximo que se cierra. Si el borrado deja supervivientes
    #       que parten la herida en trozos separados por más de 3 columnas, se quedará
    #       partida y solo se reparará el trozo más ancho.
    marca = ~_ensanchar(~_ensanchar(marca, 3), 3)

    # OJO: Este filtro es lo que impide inventar notas lejos de la herida. Si lo quitas
    #   (devolviendo `marca` a secas) el sistema empieza a añadir notas al otro extremo
    #   de la pieza: medido, 109 notas inventadas mal contra 34, y llegaban a 50 columnas.
    return solo_el_bloque_mayor(marca)


def ley_puente(v, alcance):
    """
    AÑADIR. Marca las celdas apagadas que tienen nota de la misma fila a la
    izquierda Y a la derecha dentro del alcance: eso es un hueco dentro de una
    nota, y hay que puentearlo.

    Como exige nota por los dos lados, nunca alarga el final de una nota ni
    inventa donde no había nada que continuar.
    """
    encendida = v > 0.5
    izquierda = np.zeros_like(encendida)
    derecha = np.zeros_like(encendida)

    for d in range(1, alcance + 1):
        izquierda[:, d:] |= encendida[:, :-d]     # ¿hay nota d columnas a la izquierda?
        derecha[:, :-d] |= encendida[:, d:]       # ¿y a la derecha?

    return (izquierda & derecha).astype(float)


def ley_compania(v):
    """
    QUITAR. Devuelve 1 donde la celda tiene alguna vecina y 0 donde está sola.
    Una nota completamente aislada es ruido, no música.

    Usa la misma cuenta de vecinas del Juego de la Vida (módulo 6): reparar y
    componer miran exactamente el mismo vecindario.
    """
    return (contar_vecinas(v) > 0.5).astype(float)


def reparar(herido, alcance, radio=4, iteraciones=20, avisar=True):
    # *VAR* alcance = hasta qué ancho de hueco se atreve a puentear. No se escribe a mano:
    #       sale de la duración media de las notas, y de AHÍ viene la diferencia entre los
    #       dos modos (ver módulo 16). *FIJ* radio e iteraciones se pasan desde la configuración.
    """Devuelve la pieza curada. Solo añade material dentro de la zona dañada."""
    z = herido.astype(float)

    # El daño se detecta UNA vez, sobre lo observado. El puente solo actúa dentro
    # de esa zona; la limpieza de celdas sueltas, en cambio, se aplica a toda la
    # pieza, porque el ruido también está repartido por toda ella.
    mascara = np.tile(zona_danada(z, radio), (z.shape[0], 1)).astype(float)

    if avisar:
        print(" ronda   añadidas   quitadas")

    for i in range(1, iteraciones + 1):
        anterior = z
        puenteada = np.maximum(z, ley_puente(z, alcance) * mascara)   # A: proponer
        z = puenteada * ley_compania(puenteada)                       # B: el grupo acepta

        if avisar:
            print("{:5d} {:10d} {:10d}".format(
                i, int(((puenteada > 0.5) & (anterior <= 0.5)).sum()),
                   int(((puenteada > 0.5) & (z <= 0.5)).sum())))

        if np.array_equal(z, anterior):                               # C: nadie se movió
            if avisar:
                print("Estable en la ronda", i)
            break

    return (z > 0.5).astype(int)


def evaluar(candidata, sana, herida, corte):
    """Se mide dentro de la herida, que es donde la reparación puede actuar."""
    rotas = (sana != herida)
    return (100 * (candidata[:, corte[0]:corte[1]] == sana[:, corte[0]:corte[1]]).mean(),
            100 * (candidata == sana).mean(),
            100 * (candidata[rotas] == sana[rotas]).mean(),
            int(candidata.sum()))
