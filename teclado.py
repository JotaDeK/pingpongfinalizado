import pygame

pygame.init()
ancho, alto = 500, 500
screen = pygame.display.set_mode((ancho, alto))
clock = pygame.time.Clock()
#       0   1
pos = [250, 250]  # posición inicial
vel = 5           # velocidad de movimiento
radio = 20

running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    keys = pygame.key.get_pressed()
    if keys[pygame.K_UP]: # FLECHA ARRIBA
        pos[1] -= vel
    if keys[pygame.K_DOWN]:#FLECHA ABAJO
        pos[1] += vel
    if keys[pygame.K_LEFT]:#FLECHA IZQUIERDA
        pos[0] -= vel
    if keys[pygame.K_RIGHT]:#FLECHA DERECHA
        pos[0] += vel


    screen.fill((0, 0, 0))
    pygame.draw.circle(screen, (255, 0, 0), pos, radio)
    pygame.display.flip()
    clock.tick(60)

pygame.quit()