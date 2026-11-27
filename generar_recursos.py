# Realizado por Johan Stiven Gonzalez Hernandez
# Computacion grafica - eventos de teclado
# Este script crea las imágenes y los sonidos propios del juego usando solo pygame.
# No hace falta ejecutarlo: las carpetas "imagenes" y "sonidos" ya vienen incluidas.
# Si las borras, ejecuta:  python generar_recursos.py
import math
import os
import random
import struct
import wave

import pygame

pygame.init()
pygame.display.set_mode((1, 1), pygame.HIDDEN)

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(BASE, "imagenes")
SND = os.path.join(BASE, "sonidos")
os.makedirs(IMG, exist_ok=True)
os.makedirs(SND, exist_ok=True)

WIDTH, HEIGHT = 1100, 700
GAME_RECT = pygame.Rect(28, 118, WIDTH - 56, HEIGHT - 146)

CYAN = (58, 221, 255)
PINK = (255, 78, 171)
WHITE = (235, 242, 255)
MUTED = (140, 153, 190)
YELLOW = (255, 218, 112)


# ---------------------------------------------------------------- utilidades
def gradient(size, top, bottom):
    # degradado vertical entre dos colores
    surface = pygame.Surface(size)
    for y in range(size[1]):
        t = y / max(1, size[1] - 1)
        color = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        pygame.draw.line(surface, color, (0, y), (size[0], y))
    return surface


def blur(surface, amount=6, passes=2):
    # desenfoque barato: reducir y volver a ampliar
    width, height = surface.get_size()
    result = surface
    for _ in range(passes):
        small = pygame.transform.smoothscale(result, (max(1, width // amount), max(1, height // amount)))
        result = pygame.transform.smoothscale(small, (width, height))
    return result


def glow_text(text, size, color, glow_color=None, pad=40):
    # texto con resplandor de neón sobre fondo transparente
    font = pygame.font.Font(None, size)
    text_surface = font.render(text, True, color)
    width, height = text_surface.get_size()
    layer = pygame.Surface((width + pad * 2, height + pad * 2), pygame.SRCALPHA)
    glow = font.render(text, True, glow_color or color)
    layer.blit(glow, (pad, pad))
    halo = blur(layer, 3, 2)
    out = pygame.Surface(layer.get_size(), pygame.SRCALPHA)
    for _ in range(2):
        out.blit(halo, (0, 0))
    out.blit(text_surface, (pad, pad))
    return out


def rounded(surface, color, rect, radius, width=0):
    pygame.draw.rect(surface, color, rect, width, border_radius=radius)


def save(surface, name):
    pygame.image.save(surface, os.path.join(IMG, name))
    print("imagen:", name)


# ---------------------------------------------------------------- fondos
def fondo_menu():
    random.seed(7)
    surface = gradient((WIDTH, HEIGHT), (6, 8, 26), (40, 14, 70))
    # estrellas
    for _ in range(170):
        x, y = random.randint(0, WIDTH), random.randint(0, HEIGHT - 220)
        brillo = random.randint(110, 255)
        radio = random.choice((1, 1, 1, 2))
        pygame.draw.circle(surface, (brillo, brillo, 255), (x, y), radio)
    # resplandores de colores a los lados
    glow = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    for radio in range(220, 0, -4):
        alpha = int(70 * (1 - radio / 220) ** 1.5) + 2
        pygame.draw.circle(glow, (*CYAN, alpha), (100, 310), radio)
        pygame.draw.circle(glow, (*PINK, alpha), (WIDTH - 100, 390), radio)
    surface.blit(glow, (0, 0))
    # suelo con perspectiva tipo cuadrícula
    horizonte = HEIGHT - 190
    pygame.draw.rect(surface, (14, 10, 38), (0, horizonte, WIDTH, HEIGHT - horizonte))
    for i in range(-14, 15):
        pygame.draw.line(surface, (70, 60, 140), (WIDTH // 2 + i * 30, horizonte), (WIDTH // 2 + i * 160, HEIGHT), 1)
    y, paso = horizonte, 6
    while y < HEIGHT:
        pygame.draw.line(surface, (70, 60, 140), (0, int(y)), (WIDTH, int(y)), 1)
        paso *= 1.32
        y += paso
    pygame.draw.line(surface, (140, 110, 255), (0, horizonte), (WIDTH, horizonte), 2)
    # palas y pelota decorativas
    pygame.draw.rect(surface, CYAN, (90, 250, 20, 118), border_radius=10)
    pygame.draw.rect(surface, PINK, (WIDTH - 110, 330, 20, 118), border_radius=10)
    save(surface, "fondo_menu.png")


def fondo_juego():
    surface = gradient((WIDTH, HEIGHT), (7, 10, 28), (16, 12, 44))
    # franja del marcador
    rounded(surface, (14, 20, 46), (14, 12, WIDTH - 28, 92), 18)
    rounded(surface, (40, 52, 96), (14, 12, WIDTH - 28, 92), 18, 2)
    # cancha
    cancha = pygame.Surface(GAME_RECT.size, pygame.SRCALPHA)
    w, h = GAME_RECT.size
    base = gradient(GAME_RECT.size, (20, 30, 66), (13, 20, 48))
    cancha.blit(base, (0, 0))
    for x in range(0, w, 58):
        pygame.draw.line(cancha, (28, 40, 78), (x, 0), (x, h), 1)
    for y in range(0, h, 58):
        pygame.draw.line(cancha, (28, 40, 78), (0, y), (w, y), 1)
    # zonas de gol con el color de cada jugador
    zona = pygame.Surface((90, h), pygame.SRCALPHA)
    for x in range(90):
        alpha = int(70 * (1 - x / 90))
        pygame.draw.line(zona, (*CYAN, alpha), (x, 0), (x, h))
    cancha.blit(zona, (0, 0))
    zona_rosa = pygame.Surface((90, h), pygame.SRCALPHA)
    for x in range(90):
        alpha = int(70 * (1 - x / 90))
        pygame.draw.line(zona_rosa, (*PINK, alpha), (x, 0), (x, h))
    cancha.blit(pygame.transform.flip(zona_rosa, True, False), (w - 90, 0))
    # línea central discontinua y círculo
    for y in range(16, h - 16, 26):
        pygame.draw.line(cancha, (96, 112, 170), (w // 2, y), (w // 2, y + 14), 3)
    pygame.draw.circle(cancha, (70, 86, 140), (w // 2, h // 2), 70, 3)
    pygame.draw.circle(cancha, (96, 112, 170), (w // 2, h // 2), 6)
    # máscara con esquinas redondeadas
    mascara = pygame.Surface(GAME_RECT.size, pygame.SRCALPHA)
    pygame.draw.rect(mascara, (255, 255, 255, 255), (0, 0, w, h), border_radius=18)
    cancha.blit(mascara, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    surface.blit(cancha, GAME_RECT.topleft)
    rounded(surface, (60, 76, 130), GAME_RECT, 18, 3)
    # marcas de color en los bordes
    pygame.draw.line(surface, CYAN, (GAME_RECT.left + 12, GAME_RECT.top), (GAME_RECT.centerx - 40, GAME_RECT.top), 3)
    pygame.draw.line(surface, PINK, (GAME_RECT.centerx + 40, GAME_RECT.top), (GAME_RECT.right - 12, GAME_RECT.top), 3)
    pygame.draw.line(surface, CYAN, (GAME_RECT.left + 12, GAME_RECT.bottom), (GAME_RECT.centerx - 40, GAME_RECT.bottom), 3)
    pygame.draw.line(surface, PINK, (GAME_RECT.centerx + 40, GAME_RECT.bottom), (GAME_RECT.right - 12, GAME_RECT.bottom), 3)
    save(surface, "fondo_juego.png")


# ---------------------------------------------------------------- sprites
def pala(nombre, color):
    ancho, alto = 20, 118
    surface = pygame.Surface((ancho, alto), pygame.SRCALPHA)
    claro = tuple(min(255, c + 70) for c in color)
    oscuro = tuple(int(c * 0.55) for c in color)
    for x in range(ancho):
        t = abs((x - ancho / 2) / (ancho / 2))
        col = tuple(int(claro[i] * (1 - t) + oscuro[i] * t) for i in range(3))
        pygame.draw.line(surface, (*col, 255), (x, 0), (x, alto))
    mascara = pygame.Surface((ancho, alto), pygame.SRCALPHA)
    pygame.draw.rect(mascara, (255, 255, 255, 255), (0, 0, ancho, alto), border_radius=10)
    surface.blit(mascara, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    # franjas decorativas
    for y in (30, 59, 88):
        pygame.draw.line(surface, (*oscuro, 255), (4, y), (ancho - 5, y), 2)
    pygame.draw.line(surface, (255, 255, 255, 190), (5, 12), (5, alto - 12), 2)
    save(surface, nombre)


def pelota():
    d = 24
    surface = pygame.Surface((d, d), pygame.SRCALPHA)
    for r in range(d // 2, 0, -1):
        t = r / (d // 2)
        col = (int(255 - 70 * t), int(255 - 60 * t), int(255 - 20 * t))
        pygame.draw.circle(surface, col, (d // 2 - int((1 - t) * 3), d // 2 - int((1 - t) * 3)), r)
    mascara = pygame.Surface((d, d), pygame.SRCALPHA)
    pygame.draw.circle(mascara, (255, 255, 255, 255), (d // 2, d // 2), d // 2)
    surface.blit(mascara, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    # costura para que se note el giro al rotar
    pygame.draw.line(surface, (255, 78, 171, 255), (3, d // 2), (d - 4, d // 2), 3)
    pygame.draw.circle(surface, (40, 50, 90, 255), (d // 2, d // 2), d // 2, 2)
    save(surface, "pelota.png")


# ---------------------------------------------------------------- menú
def titulo():
    alto = 190
    surface = pygame.Surface((900, alto), pygame.SRCALPHA)
    rosa = glow_text("PONG", 190, PINK, PINK, 30)
    cian = glow_text("PING", 190, CYAN, CYAN, 30)
    surface.blit(cian, (10, -2))
    surface.blit(rosa, (900 - rosa.get_width() - 10, -2))
    pygame.draw.circle(surface, WHITE, (450, alto // 2 - 2), 15)
    pygame.draw.circle(surface, (150, 160, 210), (425, alto // 2 + 6), 9)
    pygame.draw.circle(surface, (100, 110, 170), (407, alto // 2 + 11), 5)
    save(surface, "titulo.png")


def boton(nombre, texto, icono, seleccionado):
    w, h = 400, 74
    pad = 24
    surface = pygame.Surface((w + pad * 2, h + pad * 2), pygame.SRCALPHA)
    color = CYAN if seleccionado else (90, 104, 160)
    if seleccionado:
        halo = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        rounded(halo, (*CYAN, 190), (pad, pad, w, h), 22)
        surface.blit(blur(halo, 5, 2), (0, 0))
    fondo = gradient((w, h), (36, 52, 110) if seleccionado else (22, 30, 66),
                     (22, 30, 74) if seleccionado else (14, 20, 46))
    mascara = pygame.Surface((w, h), pygame.SRCALPHA)
    rounded(mascara, (255, 255, 255, 255), (0, 0, w, h), 20)
    cuerpo = fondo.convert_alpha()
    cuerpo.blit(mascara, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    surface.blit(cuerpo, (pad, pad))
    rounded(surface, color, (pad, pad, w, h), 20, 3)
    # icono
    cx, cy = pad + 52, pad + h // 2
    if icono == "jugar":
        pygame.draw.polygon(surface, color, [(cx - 11, cy - 15), (cx - 11, cy + 15), (cx + 15, cy)])
    elif icono == "info":
        pygame.draw.circle(surface, color, (cx, cy), 17, 3)
        pygame.draw.rect(surface, color, (cx - 2, cy - 1, 4, 10))
        pygame.draw.circle(surface, color, (cx, cy - 8), 2)
    else:
        pygame.draw.line(surface, color, (cx - 12, cy - 12), (cx + 12, cy + 12), 5)
        pygame.draw.line(surface, color, (cx - 12, cy + 12), (cx + 12, cy - 12), 5)
    fuente = pygame.font.Font(None, 42)
    render = fuente.render(texto, True, WHITE if seleccionado else MUTED)
    surface.blit(render, (pad + 100, pad + (h - render.get_height()) // 2 + 2))
    save(surface, nombre)


def panel(nombre, size, borde):
    pad = 20
    w, h = size
    surface = pygame.Surface((w + pad * 2, h + pad * 2), pygame.SRCALPHA)
    halo = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
    rounded(halo, (*borde, 110), (pad, pad, w, h), 24)
    surface.blit(blur(halo, 5, 2), (0, 0))
    rounded(surface, (12, 18, 44, 235), (pad, pad, w, h), 24)
    rounded(surface, borde, (pad, pad, w, h), 24, 3)
    save(surface, nombre)


def icono_ventana():
    surface = pygame.Surface((32, 32), pygame.SRCALPHA)
    pygame.draw.rect(surface, CYAN, (2, 6, 5, 20), border_radius=3)
    pygame.draw.rect(surface, PINK, (25, 6, 5, 20), border_radius=3)
    pygame.draw.circle(surface, WHITE, (16, 16), 5)
    save(surface, "icono.png")


# ---------------------------------------------------------------- sonidos
RATE = 22050


def escribir(nombre, muestras):
    ruta = os.path.join(SND, nombre)
    with wave.open(ruta, "w") as archivo:
        archivo.setnchannels(1)
        archivo.setsampwidth(2)
        archivo.setframerate(RATE)
        datos = b"".join(struct.pack("<h", int(max(-1, min(1, m)) * 30000)) for m in muestras)
        archivo.writeframes(datos)
    print("sonido:", nombre)


def tono(frecuencia, duracion, forma="seno", volumen=0.6, barrido=0.0):
    # genera un tono con caída de volumen; "barrido" cambia la frecuencia con el tiempo
    n = int(RATE * duracion)
    salida = []
    fase = 0.0
    for i in range(n):
        t = i / n
        f = frecuencia * (1 + barrido * t)
        fase += 2 * math.pi * f / RATE
        if forma == "cuadrada":
            valor = 1.0 if math.sin(fase) >= 0 else -1.0
        elif forma == "triangulo":
            valor = 2 / math.pi * math.asin(math.sin(fase))
        elif forma == "ruido":
            valor = random.uniform(-1, 1)
        else:
            valor = math.sin(fase)
        ataque = min(1.0, i / (RATE * 0.004))
        salida.append(valor * volumen * (1 - t) ** 1.6 * ataque)
    return salida


def unir(*partes):
    resultado = []
    for parte in partes:
        resultado.extend(parte)
    return resultado


def mezclar(a, b):
    n = max(len(a), len(b))
    a = a + [0] * (n - len(a))
    b = b + [0] * (n - len(b))
    return [x + y for x, y in zip(a, b)]


def sonidos():
    random.seed(3)
    escribir("rebote_pala.wav", mezclar(tono(740, 0.10, "cuadrada", 0.35, 0.25), tono(1480, 0.05, "seno", 0.25)))
    escribir("rebote_pared.wav", tono(330, 0.09, "triangulo", 0.7, -0.2))
    escribir("gol.wav", unir(
        tono(523, 0.11, "cuadrada", 0.35), tono(659, 0.11, "cuadrada", 0.35),
        tono(784, 0.11, "cuadrada", 0.35), tono(1047, 0.35, "cuadrada", 0.35),
    ))
    escribir("set.wav", unir(
        tono(659, 0.12, "triangulo", 0.7), tono(784, 0.12, "triangulo", 0.7),
        tono(988, 0.12, "triangulo", 0.7), tono(1319, 0.40, "triangulo", 0.7),
    ))
    escribir("victoria.wav", unir(
        tono(523, 0.14, "cuadrada", 0.3), tono(523, 0.14, "cuadrada", 0.3),
        tono(523, 0.14, "cuadrada", 0.3), tono(659, 0.28, "cuadrada", 0.3),
        tono(587, 0.14, "cuadrada", 0.3), tono(784, 0.60, "cuadrada", 0.3),
    ))
    escribir("menu_mover.wav", tono(520, 0.05, "triangulo", 0.7, 0.3))
    escribir("menu_aceptar.wav", unir(tono(660, 0.06, "cuadrada", 0.3), tono(990, 0.10, "cuadrada", 0.3)))


if __name__ == "__main__":
    fondo_menu()
    fondo_juego()
    pala("pala_izquierda.png", CYAN)
    pala("pala_derecha.png", PINK)
    pelota()
    titulo()
    for archivo, texto, icono in (("jugar", "JUGAR", "jugar"), ("instrucciones", "INSTRUCCIONES", "info"), ("salir", "SALIR", "salir")):
        boton(f"boton_{archivo}.png", texto, icono, False)
        boton(f"boton_{archivo}_sel.png", texto, icono, True)
    panel("panel_instrucciones.png", (900, 470), CYAN)
    panel("panel_modo.png", (640, 300), PINK)
    icono_ventana()
    sonidos()
    print("listo")
