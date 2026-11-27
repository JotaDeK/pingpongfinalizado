import pygame

pygame.init()

WIDTH, HEIGHT = 900, 560
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Pong clásico")
clock = pygame.time.Clock()

# Objetos del juego
paddle_1 = pygame.Rect(40, HEIGHT // 2 - 60, 18, 120)
paddle_2 = pygame.Rect(WIDTH - 58, HEIGHT // 2 - 60, 18, 120)
ball = pygame.Rect(WIDTH // 2 - 10, HEIGHT // 2 - 10, 20, 20)

ball_speed_x = 5
ball_speed_y = 4
paddle_speed = 7
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    keys = pygame.key.get_pressed()

    # Primera figura: flechas direccionales
    if keys[pygame.K_UP]:
        paddle_1.y -= paddle_speed
    if keys[pygame.K_DOWN]:
        paddle_1.y += paddle_speed
    if keys[pygame.K_LEFT]:
        paddle_1.x -= paddle_speed
    if keys[pygame.K_RIGHT]:
        paddle_1.x += paddle_speed

    # Segunda figura: W, A, S, D
    if keys[pygame.K_w]:
        paddle_2.y -= paddle_speed
    if keys[pygame.K_s]:
        paddle_2.y += paddle_speed
    if keys[pygame.K_a]:
        paddle_2.x -= paddle_speed
    if keys[pygame.K_d]:
        paddle_2.x += paddle_speed

    # Mantener las palas dentro de la ventana
    paddle_1.x = max(0, min(paddle_1.x, WIDTH - paddle_1.width))
    paddle_1.y = max(0, min(paddle_1.y, HEIGHT - paddle_1.height))
    paddle_2.x = max(0, min(paddle_2.x, WIDTH - paddle_2.width))
    paddle_2.y = max(0, min(paddle_2.y, HEIGHT - paddle_2.height))

    # Movimiento de la pelota
    ball.x += ball_speed_x
    ball.y += ball_speed_y

    if ball.top <= 0 or ball.bottom >= HEIGHT:
        ball_speed_y *= -1
    if ball.left <= 0 or ball.right >= WIDTH:
        ball_speed_x *= -1

    if ball.colliderect(paddle_1) or ball.colliderect(paddle_2):
        ball_speed_x *= -1

    # Redibujar la escena
    screen.fill((10, 10, 20))
    pygame.draw.line(screen, (255, 255, 255), (WIDTH // 2, 0), (WIDTH // 2, HEIGHT), 3)

    pygame.draw.rect(screen, (255, 255, 255), paddle_1)
    pygame.draw.rect(screen, (255, 255, 255), paddle_2)
    pygame.draw.ellipse(screen, (255, 0, 127), ball)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()