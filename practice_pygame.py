"""Practice with pygame: a window, a shape and a click. Not part of the game.

Run with: uv run practice_pygame.py
"""

import pygame

WINDOW_SIZE = (600, 400)
FRAMES_PER_SECOND = 60

# A color is (red, green, blue), each from 0 to 255.
DARK_GRAY = (30, 30, 40)
BLUE = (70, 130, 220)
ORANGE = (240, 150, 50)


def main():
    pygame.init()
    screen = pygame.display.set_mode(WINDOW_SIZE)
    pygame.display.set_caption("Pygame practice")
    clock = pygame.time.Clock()

    square = pygame.Rect(250, 150, 100, 100)  # left, top, width, height
    color = BLUE

    running = True
    while running:
        # 1. React to what happened since the last frame.
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == pygame.BUTTON_LEFT:
                if square.collidepoint(event.pos):
                    color = ORANGE if color == BLUE else BLUE

        # 2. Draw the whole window again, then show it.
        screen.fill(DARK_GRAY)
        pygame.draw.rect(screen, color, square)
        pygame.display.flip()

        # 3. Wait until it's time for the next frame.
        clock.tick(FRAMES_PER_SECOND)

    pygame.quit()


if __name__ == "__main__":
    main()
