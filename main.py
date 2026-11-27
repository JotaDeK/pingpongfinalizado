#Realizado por Johan Stiven Gonzalez Hernandez
# Computacion grafica - eventos de teclado
import math
import os
import random

import pygame


pygame.init()
# el sonido es opcional: si el equipo no tiene audio, el juego sigue funcionando
try:
    pygame.mixer.init()
    AUDIO_OK = True
except pygame.error:
    AUDIO_OK = False

# configura la ventana principal del juego
WIDTH, HEIGHT = 1100, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Ping Pong")
clock = pygame.time.Clock()

# carpetas con las imágenes y los sonidos del juego
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGE_DIR = os.path.join(BASE_DIR, "imagenes")
SOUND_DIR = os.path.join(BASE_DIR, "sonidos")

# colores de la interfaz
BACKGROUND = (8, 12, 30)
PANEL = (17, 24, 52)
GRID = (34, 45, 80)
WHITE = (235, 242, 255)
MUTED = (140, 153, 190)
CYAN = (58, 221, 255)
PINK = (255, 78, 171)
GREEN = (100, 240, 171)
YELLOW = (255, 218, 112)

GAME_RECT = pygame.Rect(28, 118, WIDTH - 56, HEIGHT - 146)
PADDLE_SIZE = (20, 118)
PADDLE_SPEED = 8
BALL_RADIUS = 12
INITIAL_BALL_SPEED = 6.0
MAX_BALL_SPEED = 14.0
SET_POINTS = 7
SERVE_DELAY = 50        # fotogramas de espera antes de sacar (aprox. 0.8 s)
RETURN_DELAY = 300      # fotogramas antes de volver solo al menú (5 s)

title_font = pygame.font.Font(None, 76)
heading_font = pygame.font.Font(None, 42)
score_font = pygame.font.Font(None, 112)
body_font = pygame.font.Font(None, 29)
small_font = pygame.font.Font(None, 23)


# ------------------------------------------------------------------ recursos
def load_image(name, alpha=True):
    """carga una imagen de la carpeta imagenes."""
    path = os.path.join(IMAGE_DIR, name)
    try:
        image = pygame.image.load(path)
    except (FileNotFoundError, pygame.error):
        raise SystemExit(
            f"No se encontró la imagen '{name}' en la carpeta 'imagenes'.\n"
            "Ejecuta 'python generar_recursos.py' para crearla de nuevo."
        )
    return image.convert_alpha() if alpha else image.convert()


def load_sound(name, volume=0.5):
    """carga un efecto de sonido; si no hay audio devuelve None."""
    if not AUDIO_OK:
        return None
    try:
        sound = pygame.mixer.Sound(os.path.join(SOUND_DIR, name))
        sound.set_volume(volume)
        return sound
    except (FileNotFoundError, pygame.error):
        return None


def play(sound):
    # reproduce un efecto solo si se pudo cargar
    if sound is not None:
        sound.play()


# fondos
menu_background = load_image("fondo_menu.png", alpha=False)
game_background = load_image("fondo_juego.png", alpha=False)
# sprites de los jugadores y la pelota
paddle_sprites = [load_image("pala_izquierda.png"), load_image("pala_derecha.png")]
ball_sprite = load_image("pelota.png")
# imágenes del menú
title_image = load_image("titulo.png")
menu_panel_modo = load_image("panel_modo.png")
menu_panel_help = load_image("panel_instrucciones.png")
MENU_ITEMS = ("jugar", "instrucciones", "salir")
button_images = {name: load_image(f"boton_{name}.png") for name in MENU_ITEMS}
button_images_selected = {name: load_image(f"boton_{name}_sel.png") for name in MENU_ITEMS}
pygame.display.set_icon(load_image("icono.png"))

# efectos de sonido
sound_paddle = load_sound("rebote_pala.wav", 0.5)
sound_wall = load_sound("rebote_pared.wav", 0.5)
sound_goal = load_sound("gol.wav", 0.55)
sound_set = load_sound("set.wav", 0.55)
sound_win = load_sound("victoria.wav", 0.6)
sound_move = load_sound("menu_mover.wav", 0.4)
sound_accept = load_sound("menu_aceptar.wav", 0.5)

# posición de los botones del menú principal (se usan para el teclado y el mouse)
BUTTON_RECTS = []
for index, name in enumerate(MENU_ITEMS):
    image = button_images[name]
    BUTTON_RECTS.append(image.get_rect(center=(WIDTH // 2, 330 + index * 95)))


def draw_text(text, font, color, position, center=False):
    """dibuja texto alineado de forma consistente."""
    surface = font.render(text, True, color)
    rectangle = surface.get_rect()
    if center:
        rectangle.center = position
    else:
        rectangle.topleft = position
    screen.blit(surface, rectangle)


def clamp_paddle(paddle, left_side):
    # mantiene cada jugador en su mitad de la pista
    minimum_x = GAME_RECT.left + 18
    maximum_x = GAME_RECT.centerx - paddle.width - 18
    if not left_side:
        minimum_x = GAME_RECT.centerx + 18
        maximum_x = GAME_RECT.right - paddle.width - 18
    paddle.x = max(minimum_x, min(paddle.x, maximum_x))
    paddle.y = max(GAME_RECT.top + 16, min(paddle.y, GAME_RECT.bottom - paddle.height - 16))


def reset_ball(direction=None):
    # cada punto empieza con la velocidad inicial
    angle = random.uniform(-0.65, 0.65)
    direction = direction or random.choice((-1, 1))
    return pygame.Vector2(
        GAME_RECT.centerx,
        GAME_RECT.centery,
    ), pygame.Vector2(
        direction * INITIAL_BALL_SPEED * math.cos(angle),
        INITIAL_BALL_SPEED * math.sin(angle),
    )


def keep_ball_playable(velocity):
    # limita la velocidad y evita que la bola quede casi vertical
    speed = min(velocity.length(), MAX_BALL_SPEED)
    if speed == 0:
        return
    minimum_x = speed * 0.5
    if abs(velocity.x) < minimum_x:
        sign = 1 if velocity.x >= 0 else -1
        velocity.x = sign * minimum_x
        velocity.y = math.copysign(math.sqrt(speed ** 2 - minimum_x ** 2), velocity.y)
    else:
        velocity.scale_to_length(speed)


def new_match():
    # crea las palas y coloca la bola para comenzar un partido
    paddles = [
        pygame.Rect(GAME_RECT.left + 48, GAME_RECT.centery - PADDLE_SIZE[1] // 2, *PADDLE_SIZE),
        pygame.Rect(GAME_RECT.right - 48 - PADDLE_SIZE[0], GAME_RECT.centery - PADDLE_SIZE[1] // 2, *PADDLE_SIZE),
    ]
    ball_position, ball_velocity = reset_ball()
    return paddles, ball_position, ball_velocity


# ------------------------------------------------------------------ dibujo
def draw_background():
    # dibuja el fondo y los límites de la cancha
    screen.blit(game_background, (0, 0))


def draw_header(scores, sets_won, total_sets):
    # muestra el marcador de puntos, sets y puntos necesarios
    draw_text("PING PONG", heading_font, WHITE, (28, 26))
    draw_text(f"SET {min(sum(sets_won) + 1, total_sets)} / {total_sets}", body_font, MUTED, (WIDTH - 205, 28))
    draw_text(f"{SET_POINTS} PUNTOS POR SET", small_font, MUTED, (WIDTH - 205, 58))
    draw_text(str(scores[0]), score_font, CYAN, (WIDTH // 2 - 115, 52), center=True)
    draw_text(str(scores[1]), score_font, PINK, (WIDTH // 2 + 115, 52), center=True)
    pygame.draw.line(screen, GRID, (WIDTH // 2, 26), (WIDTH // 2, 99), 2)
    draw_text("JUGADOR 1", small_font, CYAN, (WIDTH // 2 - 200, 88), center=True)
    draw_text("JUGADOR 2", small_font, PINK, (WIDTH // 2 + 200, 88), center=True)


def draw_game(paddles, ball_position, ball_angle, scores, sets_won, total_sets):
    # dibuja todos los elementos visibles durante un punto
    draw_background()
    draw_header(scores, sets_won, total_sets)
    # sprites de los jugadores
    screen.blit(paddle_sprites[0], paddles[0])
    screen.blit(paddle_sprites[1], paddles[1])
    # sprite de la pelota girando
    rotated_ball = pygame.transform.rotate(ball_sprite, ball_angle)
    screen.blit(rotated_ball, rotated_ball.get_rect(center=(round(ball_position.x), round(ball_position.y))))
    draw_text(
        f"sets  {sets_won[0]}  -  {sets_won[1]}",
        small_font,
        MUTED,
        (WIDTH // 2, HEIGHT - 20),
        center=True,
    )


def draw_title(y):
    # dibuja la imagen del título centrada
    screen.blit(title_image, title_image.get_rect(center=(WIDTH // 2, y)))


def draw_start(frame):
    # pantalla de inicio con el título y un mensaje parpadeante
    screen.blit(menu_background, (0, 0))
    draw_title(230)
    draw_text("computación gráfica  -  eventos de teclado", body_font, MUTED, (WIDTH // 2, 340), center=True)
    if (frame // 30) % 2 == 0:
        draw_text("PRESIONA ENTER PARA COMENZAR", heading_font, WHITE, (WIDTH // 2, 440), center=True)
    draw_text("Realizado por Johan Stiven Gonzalez Hernandez", small_font, MUTED, (WIDTH // 2, 650), center=True)


def draw_menu(selected_item):
    # menú principal: Jugar, Instrucciones y Salir (botones con imágenes propias)
    screen.blit(menu_background, (0, 0))
    draw_title(150)
    for index, name in enumerate(MENU_ITEMS):
        image = button_images_selected[name] if index == selected_item else button_images[name]
        screen.blit(image, BUTTON_RECTS[index])
    draw_text("W / S o flechas para moverte   |   ENTER para elegir", small_font, MUTED, (WIDTH // 2, 640), center=True)


def draw_mode(selected_sets):
    # dibuja el menú donde se elige la duración del partido
    screen.blit(menu_background, (0, 0))
    draw_title(120)
    screen.blit(menu_panel_modo, menu_panel_modo.get_rect(center=(WIDTH // 2, 430)))
    draw_text("elige la duración del partido", body_font, WHITE, (WIDTH // 2, 330), center=True)
    draw_text(f"cada set es a {SET_POINTS} puntos", small_font, MUTED, (WIDTH // 2, 355), center=True)
    options = (1, 3, 5)
    for index, option in enumerate(options):
        color = CYAN if option == selected_sets else MUTED
        rectangle = pygame.Rect(WIDTH // 2 - 185 + index * 135, 390, 110, 64)
        pygame.draw.rect(screen, PANEL, rectangle, border_radius=12)
        pygame.draw.rect(screen, color, rectangle, 3, border_radius=12)
        draw_text(f"{option} SET" if option == 1 else f"{option} SETS", body_font, color, rectangle.center, center=True)
    draw_text("A/D o las flechitas para elegir", small_font, MUTED, (WIDTH // 2, 490), center=True)
    draw_text("ENTER  comenzar", body_font, WHITE, (WIDTH // 2, 525), center=True)
    draw_text("ESC  volver al menú", small_font, MUTED, (WIDTH // 2, 565), center=True)


def draw_key(center, label=None, arrow=None, color=WHITE):
    # dibuja una tecla; las flechas se dibujan con triángulos
    rectangle = pygame.Rect(0, 0, 44, 44)
    rectangle.center = center
    pygame.draw.rect(screen, PANEL, rectangle, border_radius=8)
    pygame.draw.rect(screen, color, rectangle, 2, border_radius=8)
    if label:
        draw_text(label, body_font, color, rectangle.center, center=True)
    else:
        x, y = rectangle.center
        points = {
            "up": [(x, y - 10), (x - 9, y + 7), (x + 9, y + 7)],
            "down": [(x, y + 10), (x - 9, y - 7), (x + 9, y - 7)],
            "left": [(x - 10, y), (x + 7, y - 9), (x + 7, y + 9)],
            "right": [(x + 10, y), (x - 7, y - 9), (x - 7, y + 9)],
        }[arrow]
        pygame.draw.polygon(screen, color, points)


def draw_instructions():
    # pantalla de instrucciones: controles, reglas y teclas generales
    screen.blit(menu_background, (0, 0))
    screen.blit(menu_panel_help, menu_panel_help.get_rect(center=(WIDTH // 2, HEIGHT // 2)))
    draw_text("INSTRUCCIONES", heading_font, WHITE, (WIDTH // 2, 150), center=True)

    # jugador 1 (izquierda): W A S D
    draw_text("JUGADOR 1  (izquierda)", body_font, CYAN, (300, 205), center=True)
    draw_key((300, 255), "W", color=CYAN)
    draw_key((248, 305), "A", color=CYAN)
    draw_key((300, 305), "S", color=CYAN)
    draw_key((352, 305), "D", color=CYAN)

    # jugador 2 (derecha): flechas
    draw_text("JUGADOR 2  (derecha)", body_font, PINK, (800, 205), center=True)
    draw_key((800, 255), arrow="up", color=PINK)
    draw_key((748, 305), arrow="left", color=PINK)
    draw_key((800, 305), arrow="down", color=PINK)
    draw_key((852, 305), arrow="right", color=PINK)

    # pelota y pala en el centro como ilustración
    screen.blit(paddle_sprites[0], (505, 235))
    screen.blit(ball_sprite, (538, 285))
    screen.blit(paddle_sprites[1], (575, 235))

    lines = (
        "Mueve tu pala en cualquier dirección, pero solo dentro de tu mitad de la cancha.",
        "Haz que la pelota pase al rival para sumar un punto.",
        f"Cada set es a {SET_POINTS} puntos. Gana el partido quien gane más sets.",
        "La pelota acelera con cada golpe; golpea con el borde de la pala para cambiar el ángulo.",
    )
    for index, line in enumerate(lines):
        draw_text(line, small_font, WHITE, (WIDTH // 2, 392 + index * 30), center=True)
    draw_text("ESC / P: pausa     |     Q (en pausa): salir al menú", small_font, YELLOW, (WIDTH // 2, 530), center=True)
    draw_text("ESC o ENTER para volver al menú", small_font, MUTED, (WIDTH // 2, 565), center=True)


def draw_overlay(title, subtitle, color):
    # oscurece la partida y muestra mensajes de pausa o resultado
    shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    shade.fill((3, 6, 18, 190))
    screen.blit(shade, (0, 0))
    draw_text(title, title_font, color, (WIDTH // 2, HEIGHT // 2 - 55), center=True)
    draw_text(subtitle, body_font, WHITE, (WIDTH // 2, HEIGHT // 2 + 28), center=True)


# ------------------------------------------------------------------ juego
running = True
state = "start"
frame = 0
selected_item = 0
selected_sets = 3
total_sets = selected_sets
scores = [0, 0]
sets_won = [0, 0]
serve_timer = 0
last_scorer = 0
return_timer = 0
ball_angle = 0.0
paddles, ball_position, ball_velocity = new_match()


def choose_menu_item(index):
    # ejecuta la opción elegida en el menú principal
    global state, running
    play(sound_accept)
    if MENU_ITEMS[index] == "jugar":
        state = "mode"
    elif MENU_ITEMS[index] == "instrucciones":
        state = "instructions"
    else:
        running = False


def start_match():
    # reinicia los marcadores y comienza el partido
    global scores, sets_won, paddles, ball_position, ball_velocity, serve_timer, state, total_sets, ball_angle
    total_sets = selected_sets
    scores = [0, 0]
    sets_won = [0, 0]
    paddles, ball_position, ball_velocity = new_match()
    ball_angle = 0.0
    serve_timer = SERVE_DELAY
    state = "playing"


while running:
    frame += 1
    # procesa las acciones del teclado, el mouse y los botones de la ventana
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEMOTION and state == "menu":
            for index, rectangle in enumerate(BUTTON_RECTS):
                if rectangle.collidepoint(event.pos) and index != selected_item:
                    selected_item = index
                    play(sound_move)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and state == "menu":
            for index, rectangle in enumerate(BUTTON_RECTS):
                if rectangle.collidepoint(event.pos):
                    selected_item = index
                    choose_menu_item(index)
        elif event.type == pygame.KEYDOWN:
            if state == "start":
                if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                    play(sound_accept)
                    state = "menu"
            elif state == "menu":
                if event.key in (pygame.K_UP, pygame.K_w):
                    selected_item = (selected_item - 1) % len(MENU_ITEMS)
                    play(sound_move)
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    selected_item = (selected_item + 1) % len(MENU_ITEMS)
                    play(sound_move)
                elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    choose_menu_item(selected_item)
            elif state == "mode":
                if event.key in (pygame.K_LEFT, pygame.K_a):
                    selected_sets = {1: 5, 3: 1, 5: 3}[selected_sets]
                    play(sound_move)
                elif event.key in (pygame.K_RIGHT, pygame.K_d):
                    selected_sets = {1: 3, 3: 5, 5: 1}[selected_sets]
                    play(sound_move)
                elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    play(sound_accept)
                    start_match()
                elif event.key == pygame.K_ESCAPE:
                    state = "menu"
            elif state == "instructions":
                if event.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                    play(sound_accept)
                    state = "menu"
            elif state == "playing" and event.key in (pygame.K_ESCAPE, pygame.K_p):
                state = "paused"
            elif state == "paused":
                if event.key in (pygame.K_ESCAPE, pygame.K_p):
                    state = "playing"
                elif event.key == pygame.K_q:
                    state = "menu"
            elif state == "set_over" and event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                scores = [0, 0]
                paddles, ball_position, ball_velocity = new_match()
                serve_timer = SERVE_DELAY
                state = "playing"
            elif state == "match_over" and event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                state = "menu"
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # el clic también avanza en las pantallas de inicio e instrucciones
            if state == "start":
                play(sound_accept)
                state = "menu"
            elif state == "instructions":
                play(sound_accept)
                state = "menu"

    if state == "playing":
        # mueve cada pala con sus controles correspondientes
        keys = pygame.key.get_pressed()
        if keys[pygame.K_w]:
            paddles[0].y -= PADDLE_SPEED
        if keys[pygame.K_s]:
            paddles[0].y += PADDLE_SPEED
        if keys[pygame.K_a]:
            paddles[0].x -= PADDLE_SPEED
        if keys[pygame.K_d]:
            paddles[0].x += PADDLE_SPEED
        if keys[pygame.K_UP]:
            paddles[1].y -= PADDLE_SPEED
        if keys[pygame.K_DOWN]:
            paddles[1].y += PADDLE_SPEED
        if keys[pygame.K_LEFT]:
            paddles[1].x -= PADDLE_SPEED
        if keys[pygame.K_RIGHT]:
            paddles[1].x += PADDLE_SPEED
        clamp_paddle(paddles[0], True)
        clamp_paddle(paddles[1], False)

        if serve_timer > 0:
            # pequeña pausa antes de sacar para que los jugadores se preparen
            serve_timer -= 1
        else:
            # mueve la bola y rebota en los bordes superior e inferior
            ball_position += ball_velocity
            ball_angle -= ball_velocity.x * 2.5
            if ball_position.y - BALL_RADIUS <= GAME_RECT.top or ball_position.y + BALL_RADIUS >= GAME_RECT.bottom:
                ball_velocity.y *= -1
                ball_position.y = max(GAME_RECT.top + BALL_RADIUS, min(ball_position.y, GAME_RECT.bottom - BALL_RADIUS))
                play(sound_wall)

            # comprueba los golpes y aumenta la velocidad durante el punto
            ball_rectangle = pygame.Rect(
                int(ball_position.x - BALL_RADIUS),
                int(ball_position.y - BALL_RADIUS),
                BALL_RADIUS * 2,
                BALL_RADIUS * 2,
            )
            for index, paddle in enumerate(paddles):
                moving_toward_paddle = (index == 0 and ball_velocity.x < 0) or (index == 1 and ball_velocity.x > 0)
                if moving_toward_paddle and ball_rectangle.colliderect(paddle):
                    ball_velocity.x *= -1
                    ball_velocity *= min(1.08, MAX_BALL_SPEED / max(ball_velocity.length(), 1))
                    offset = (ball_position.y - paddle.centery) / (paddle.height / 2)
                    ball_velocity.y += offset * 1.5
                    keep_ball_playable(ball_velocity)
                    ball_position.x = paddle.right + BALL_RADIUS if index == 0 else paddle.left - BALL_RADIUS
                    play(sound_paddle)

            # suma un punto cuando la bola sale por uno de los lados
            scored = None
            if ball_position.x < GAME_RECT.left - BALL_RADIUS:
                scores[1] += 1
                scored = 1
                ball_position, ball_velocity = reset_ball(-1)
            elif ball_position.x > GAME_RECT.right + BALL_RADIUS:
                scores[0] += 1
                scored = 0
                ball_position, ball_velocity = reset_ball(1)

            if scored is not None:
                last_scorer = scored
                serve_timer = SERVE_DELAY
                play(sound_goal)

                # termina el set cuando un jugador llega al límite de puntos
                if max(scores) >= SET_POINTS:
                    winner = 0 if scores[0] > scores[1] else 1
                    sets_won[winner] += 1
                    if max(sets_won) > total_sets // 2:
                        # se acabó el partido: después de unos segundos vuelve solo al menú
                        state = "match_over"
                        return_timer = RETURN_DELAY
                        play(sound_win)
                    else:
                        state = "set_over"
                        play(sound_set)

    elif state == "match_over":
        # al terminar la partida el juego regresa automáticamente al menú principal
        return_timer -= 1
        if return_timer <= 0:
            state = "menu"

    # dibuja la pantalla correspondiente al estado actual
    if state == "start":
        draw_start(frame)
    elif state == "menu":
        draw_menu(selected_item)
    elif state == "mode":
        draw_mode(selected_sets)
    elif state == "instructions":
        draw_instructions()
    else:
        draw_game(paddles, ball_position, ball_angle, scores, sets_won, total_sets)
        if state == "playing" and serve_timer > 0 and max(scores) > 0:
            scorer_color = CYAN if last_scorer == 0 else PINK
            draw_text(f"¡PUNTO PARA EL JUGADOR {last_scorer + 1}!", heading_font, scorer_color, (WIDTH // 2, GAME_RECT.top + 50), center=True)
        if state == "paused":
            draw_overlay("PAUSA", "ESC / P para continuar   |   Q para salir al menú", YELLOW)
        elif state == "set_over":
            winner_name = "JUGADOR 1" if scores[0] > scores[1] else "JUGADOR 2"
            draw_overlay("SET TERMINADO", f"{winner_name} gana el set   |   ENTER para continuar", GREEN)
        elif state == "match_over":
            winner_name = "JUGADOR 1" if sets_won[0] > sets_won[1] else "JUGADOR 2"
            seconds = max(1, math.ceil(return_timer / 60))
            draw_overlay("¡PARTIDO TERMINADO!", f"{winner_name} gana el partido   |   volviendo al menú en {seconds}...", CYAN)
            draw_text(f"sets  {sets_won[0]}  -  {sets_won[1]}", heading_font, WHITE, (WIDTH // 2, HEIGHT // 2 + 85), center=True)
            draw_text("ENTER para volver ahora", small_font, MUTED, (WIDTH // 2, HEIGHT // 2 + 125), center=True)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
