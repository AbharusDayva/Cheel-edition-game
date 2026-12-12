
import pygame
import random
import sys
import os

# =====================================
# INITIALIZE PYGAME
# =====================================

pygame.init()
pygame.mixer.init()
pygame.mixer.set_num_channels(8)

WIDTH = 1000
HEIGHT = 800
CELL_SIZE = 20

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake Game - Cheel Edition")

clock = pygame.time.Clock()

# Colors
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
WHITE = (255, 255, 255)
YELLOW = (255, 255, 0)

# Fonts
font = pygame.font.SysFont(None, 35)
big_font = pygame.font.SysFont(None, 55)
small_font = pygame.font.SysFont(None, 22)


# =====================================
# LOAD AUDIO FILES
# =====================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def find_audio(prefix):
    for filename in os.listdir(BASE_DIR):
        if filename.lower().startswith(prefix.lower()):
            if filename.lower().endswith((".mp3", ".wav", ".ogg")):
                return os.path.join(BASE_DIR, filename)

    print("Audio file not found:", prefix)
    return None


def load_sound(prefix):
    path = find_audio(prefix)

    if path:
        try:
            sound = pygame.mixer.Sound(path)
            sound.set_volume(0.8)
            print("Loaded:", os.path.basename(path))
            return sound
        except pygame.error as error:
            print("Could not load:", path, error)

    return None


# Load sounds
eat_sound = load_sound("eagle")
wall_sound = load_sound("fah")
body_sound = load_sound("Yeh Kya Ho Gaya Meme")
gameover_sound = load_sound("ngakak-laugh-annoyi")

# Separate sound channels
eat_channel = pygame.mixer.Channel(0)
wall_channel = pygame.mixer.Channel(1)
body_channel = pygame.mixer.Channel(2)
gameover_channel = pygame.mixer.Channel(3)


def play_sound(sound, channel):
    if sound is not None:
        channel.play(sound)


# =====================================
# SNAKE AND FOOD
# =====================================

snake = [
    (100, 100),
    (80, 100),
    (60, 100)
]

direction = (CELL_SIZE, 0)


def create_food():
    while True:
        food = (
            random.randrange(0, WIDTH, CELL_SIZE),
            random.randrange(0, HEIGHT, CELL_SIZE)
        )

        if food not in snake:
            return food


food = create_food()

score = 0
game_over = False
paused = False
running = True


# =====================================
# DISPLAY FUNCTIONS
# =====================================

def show_score():
    score_text = font.render(
        "Score: " + str(score),
        True,
        WHITE
    )

    screen.blit(score_text, (10, 10))


def show_game_over():

    title = big_font.render(
        "CHEEL MAR GYI!",
        True,
        RED
    )

    line1 = small_font.render(
        "CHEEL KO FIR SE JINDDA KRNE KE LIYE 'C' DABAO OR",
        True,
        WHITE
    )

    line2 = small_font.render(
        "BAHAR JAANE KE LIYE 'Q' DABAO",
        True,
        WHITE
    )

    screen.blit(
        title,
        (WIDTH // 2 - title.get_width() // 2, HEIGHT // 2 - 65)
    )

    screen.blit(
        line1,
        (WIDTH // 2 - line1.get_width() // 2, HEIGHT // 2 + 5)
    )

    screen.blit(
        line2,
        (WIDTH // 2 - line2.get_width() // 2, HEIGHT // 2 + 35)
    )


def show_pause():
    pause_text = big_font.render(
        "PAUSED",
        True,
        YELLOW
    )

    screen.blit(
        pause_text,
        (
            WIDTH // 2 - pause_text.get_width() // 2,
            HEIGHT // 2 - 25
        )
    )


# =====================================
# MAIN GAME LOOP
# =====================================

while running:

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            # Quit game
            if event.key == pygame.K_q:
                running = False

            # Pause and resume
            if event.key == pygame.K_SPACE and not game_over:

                paused = not paused

                if paused:
                    # Stop any currently playing food sound
                    pass

            # Restart game
            if game_over and event.key == pygame.K_c:

                pygame.mixer.stop()

                snake = [
                    (100, 100),
                    (80, 100),
                    (60, 100)
                ]

                direction = (CELL_SIZE, 0)
                food = create_food()

                score = 0
                game_over = False
                paused = False

            # Snake movement
            if not game_over and not paused:

                if event.key == pygame.K_UP:
                    if direction != (0, CELL_SIZE):
                        direction = (0, -CELL_SIZE)

                elif event.key == pygame.K_DOWN:
                    if direction != (0, -CELL_SIZE):
                        direction = (0, CELL_SIZE)

                elif event.key == pygame.K_LEFT:
                    if direction != (CELL_SIZE, 0):
                        direction = (-CELL_SIZE, 0)

                elif event.key == pygame.K_RIGHT:
                    if direction != (-CELL_SIZE, 0):
                        direction = (CELL_SIZE, 0)

    # =================================
    # SNAKE MOVEMENT
    # =================================

    if not game_over and not paused:

        head_x, head_y = snake[0]

        new_head = (
            head_x + direction[0],
            head_y + direction[1]
        )

        # WALL COLLISION
        if (
            new_head[0] < 0 or
            new_head[0] >= WIDTH or
            new_head[1] < 0 or
            new_head[1] >= HEIGHT
        ):

            game_over = True

            play_sound(wall_sound, wall_channel)
            play_sound(gameover_sound, gameover_channel)

        # BODY COLLISION
        elif new_head in snake[:-1]:

            game_over = True

            play_sound(body_sound, body_channel)
            play_sound(gameover_sound, gameover_channel)

        else:

            snake.insert(0, new_head)

            # EAT FOOD
            if new_head == food:

                score += 10

                # Eagle sound plays once per food eaten
                play_sound(eat_sound, eat_channel)

                food = create_food()

            else:
                snake.pop()

    # =================================
    # DRAW EVERYTHING
    # =================================

    screen.fill(BLACK)

    # Draw snake
    for part in snake:
        pygame.draw.rect(
            screen,
            GREEN,
            (part[0], part[1], CELL_SIZE, CELL_SIZE)
        )

    # Draw food
    pygame.draw.rect(
        screen,
        RED,
        (food[0], food[1], CELL_SIZE, CELL_SIZE)
    )

    # Display score
    show_score()

    # Pause screen
    if paused and not game_over:
        show_pause()

    # Game over screen
    if game_over:
        show_game_over()

    pygame.display.update()

    clock.tick(10)


# =====================================
# CLOSE GAME
# =====================================

pygame.mixer.stop()
pygame.quit()
sys.exit()
