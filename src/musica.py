"""Del piano roll a las notas, el archivo MIDI y el audio sintetizado con NumPy."""
import numpy as np
import os

# Parámetros que fija el notebook con configurar(...). Los que valen None empiezan así a propósito:
# si alguno falta, la función que lo usa falla en vez de correr con un valor inventado. Los que
# tienen valor aparecen en un valor por defecto de una función y llevan el del notebook.
CARPETA = None
ESCALAS = None
MUESTREO = 22050


def configurar(**parametros):
    """Fija los parámetros del módulo (los mismos nombres que en el notebook)."""
    for nombre, valor in parametros.items():
        if nombre not in ('CARPETA', 'ESCALAS', 'MUESTREO'):
            raise KeyError("parámetro desconocido: " + nombre)
        globals()[nombre] = valor


def en_carpeta(nombre):
    """Ruta de un archivo dentro de la carpeta de salida."""
    return os.path.join(CARPETA, nombre)


def fila_a_nota(fila, escala, nota_base):
    """Traduce el número de fila a una nota MIDI, subiendo de octava al agotar la escala."""
    grados = ESCALAS[escala]
    return nota_base + 12 * (fila // len(grados)) + grados[fila % len(grados)]


def extraer_notas(piano_roll, escala, nota_base):
    """
    Busca rachas horizontales: celdas seguidas en la misma fila.
    Cada racha es UNA nota, y su largo es la duración.
    """
    notas = []

    for fila in range(piano_roll.shape[0]):
        t = 0
        while t < piano_roll.shape[1]:
            if piano_roll[fila, t] == 0:
                t += 1
                continue

            inicio = t
            while t < piano_roll.shape[1] and piano_roll[fila, t] == 1:
                t += 1

            # se guarda también la fila: así el módulo 11 puede reutilizar esta búsqueda
            notas.append({"fila": fila,
                          "nota": fila_a_nota(fila, escala, nota_base),
                          "inicio": inicio,
                          "duracion": t - inicio})

    notas.sort(key=lambda n: n["inicio"])
    return notas


def _tiempo(n):
    """El tiempo entre eventos se guarda en grupos de 7 bits."""
    if n == 0:
        return bytes([0])
    grupos = []
    while n > 0:
        grupos.append(n & 0x7F)
        n >>= 7
    grupos.reverse()
    return bytes([g | 0x80 for g in grupos[:-1]] + [grupos[-1]])


def escribir_midi(notas, ruta, bpm=110, ticks=480):
    """
    Guarda las notas como archivo MIDI. Devuelve cuántos bytes ocupó.

    *FIJ* bpm=110 y ticks=480 son valores por defecto que nunca se usan: la llamada
       de abajo siempre pasa BPM. ticks=480 es la resolución estándar del formato.
    """
    # *VAR* el 4 dice cuántas columnas del piano roll caben en una negra.
    #       4 = cada columna es una semicorchea (lo normal).
    #       2 = corcheas, la pieza suena el doble de lenta sin tocar el BPM.
    por_columna = ticks // 4

    # Dos eventos por nota: encender y apagar
    eventos = []
    for n in notas:
        t0 = n["inicio"] * por_columna
        t1 = (n["inicio"] + n["duracion"]) * por_columna
        eventos.append((t1, 0, bytes([0x80, n["nota"], 0])))     # apagar
        # *VAR* ese 90 es la VELOCITY: la fuerza con que se toca la nota, de 0 a 127.
        #       Solo se nota al abrir el .mid en un programa de música, no en el audio
        #       que suena aquí dentro. *FIJ* 0x90 y 0x80 son códigos del formato, no tocar.
        eventos.append((t0, 1, bytes([0x90, n["nota"], 90])))    # encender
    eventos.sort()

    pista = bytearray()
    pista += _tiempo(0) + bytes([0xFF, 0x51, 0x03]) + int(60000000 / bpm).to_bytes(3, "big")

    anterior = 0
    for tick, _, datos in eventos:
        pista += _tiempo(tick - anterior) + datos
        anterior = tick
    pista += _tiempo(0) + bytes([0xFF, 0x2F, 0x00])              # fin

    with open(ruta, "wb") as f:
        f.write(b"MThd" + (6).to_bytes(4, "big") + (0).to_bytes(2, "big")
                + (1).to_bytes(2, "big") + ticks.to_bytes(2, "big"))
        f.write(b"MTrk" + len(pista).to_bytes(4, "big") + bytes(pista))

    return 14 + 8 + len(pista)


def sintetizar(notas, bpm=110, muestreo=MUESTREO):
    """Convierte las notas en sonido."""
    segundos = 60.0 / bpm / 4      # lo que dura una columna del piano roll
    final = max(n["inicio"] + n["duracion"] for n in notas)
    onda = np.zeros(int(final * segundos * muestreo) + muestreo)

    for n in notas:
        # *FIJ* la fórmula estándar: la nota MIDI 69 son 440 Hz y cada 12 notas se dobla.
        #       Cambiar el 440 desafinaría la pieza entera.
        frecuencia = 440.0 * 2 ** ((n["nota"] - 69) / 12.0)
        largo = int(n["duracion"] * segundos * muestreo)
        t = np.arange(largo) / muestreo

        # *VAR* EL TIMBRE. El primer seno es la nota; el segundo es su primer armónico.
        #       El 0.3 dice cuánto armónico se mezcla: con 0 suena a pitido de test,
        #       con 0.6 suena más metálico y brillante.
        sonido = np.sin(2 * np.pi * frecuencia * t) + 0.3 * np.sin(4 * np.pi * frecuencia * t)

        # *VAR* el -3 es lo rápido que se apaga cada nota, como una cuerda pulsada.
        #       -1 la deja sonar casi entera (más de órgano); -8 la corta en seco (más percusiva).
        sonido *= np.exp(-3 * t / (n["duracion"] * segundos))

        inicio = int(n["inicio"] * segundos * muestreo)
        onda[inicio:inicio + largo] += sonido

    # *VAR* el 0.95 es el volumen final. Se normaliza para que nunca sature;
    #       bájalo a 0.5 si te suena fuerte. *FIJ* no lo pongas por encima de 1.0.
    return onda / np.abs(onda).max() * 0.95
