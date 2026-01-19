import pygame
import socket
import json
from threading import Thread
import sys

# --- PYGAME ---
pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Пінг-Понг")
clock = pygame.time.Clock()

# --- ШРИФТИ ---
font_win = pygame.font.Font(None, 72)
font_main = pygame.font.Font(None, 36)

# --- ЗОБРАЖЕННЯ ---
BG_IMG = pygame.transform.scale(
    pygame.image.load('images/Board.png').convert_alpha(),
    (WIDTH, HEIGHT)
)

PLAYER1_IMG = pygame.transform.scale(
    pygame.image.load('images/player1.png').convert_alpha(),
    (20, 100)
)

PLAYER2_IMG = pygame.transform.scale(
    pygame.image.load('images/player2.png').convert_alpha(),
    (20, 100)
)

BALL_IMG = pygame.transform.scale(
    pygame.image.load('images/ball.png').convert_alpha(),
    (20, 20)
)
# ---Звуки----
# 🔊 ІНІЦІАЛІЗАЦІЯ ЗВУКІВ (вставити тут)
pygame.mixer.init()
pygame.mixer.music.load('sounds/newbattle.ogg')
pygame.mixer.music.set_volume(0.2)
WALL_HIT_SOUND = pygame.mixer.Sound('sounds/Fire 2.ogg')
PLATFORM_HIT_SOUND = pygame.mixer.Sound('sounds/Fire 4.ogg')
WIN_SOUND = pygame.mixer.Sound('sounds/Win.ogg')
LOSE_SOUND = pygame.mixer.Sound('sounds/Game Over.ogg')
LOSE_SOUND.set_volume(1)

# --- СЕРВЕР ---
game_state = {}
buffer = ""
game_over = False

def connect_to_server():
    while True:
        try:
            client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            client.connect(('localhost', 8080))
            my_id = int(client.recv(24).decode())
            return my_id, client
        except:
            pass

def receive():
    global buffer, game_state, game_over
    while not game_over:
        try:
            data = client.recv(1024).decode()
            buffer += data
            while "\n" in buffer:
                packet, buffer = buffer.split("\n", 1)
                if packet.strip():
                    game_state = json.loads(packet)
                    # 🔊 ВІДТВОРЕННЯ ЗВУКІВ УДАРІВ 
                    if 'sound_event' in game_state:
                        if game_state['sound_event'] == 'wall_hit':
                            WALL_HIT_SOUND.play()
                        elif game_state['sound_event'] == 'platform_hit':
                            PLATFORM_HIT_SOUND.play()
        except:
            game_state["winner"] = -1
            break

my_id, client = connect_to_server()
Thread(target=receive, daemon=True).start()

you_winner = None

# --- ГОЛОВНИЙ ЦИКЛ ---
while True:
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    # --- COUNTDOWN ---
    if "countdown" in game_state and game_state["countdown"] > 0:
        screen.fill((0, 0, 0))
        text = font_win.render(str(game_state["countdown"]), True, (255, 255, 255))
        screen.blit(text, text.get_rect(center=(WIDTH // 2, HEIGHT // 2)))
        pygame.display.update()
        # 🔊 ЗАПУСК ФОНОВОЇ МУЗИКИ ПІСЛЯ ПОЧАТКУ ГРИ
        pygame.mixer.music.play(-1)
        continue

    # --- WINNER ---
    if "winner" in game_state and game_state["winner"] is not None:
        screen.fill((20, 20, 20))

        if you_winner is None:
            you_winner = game_state["winner"] == my_id
            # 🔊 ЗВУК ПЕРЕМОГИ / ПОРАЗКИ (ОДИН РАЗ)
            if you_winner:
                WIN_SOUND.play()
            else:
                LOSE_SOUND.play()
        text = "Ти переміг!" if you_winner else "Пощастить наступним разом!"
        win_text = font_win.render(text, True, (255, 215, 0))
        screen.blit(win_text, win_text.get_rect(center=(WIDTH // 2, HEIGHT // 2)))

        pygame.display.update()
        continue

    # --- ГРА ---
    if game_state:
        screen.blit(BG_IMG, (0, 0))

        # Гравці
        screen.blit(PLAYER1_IMG, (20, game_state['paddles']['0']))
        screen.blit(PLAYER2_IMG, (WIDTH - 40, game_state['paddles']['1']))

        # Мʼяч (центруємо)
        screen.blit(
            BALL_IMG,
            (game_state['ball']['x'] - 10, game_state['ball']['y'] - 10)
        )

        # Рахунок
        score_text = font_main.render(
            f"{game_state['scores'][0]} : {game_state['scores'][1]}",
            True,
            (255, 255, 255)
        )
        screen.blit(score_text, (WIDTH // 2 - 30, 20))

    else:
        text = font_main.render("Очікування гравців...", True, (255, 255, 255))
        screen.blit(text, text.get_rect(center=(WIDTH // 2, HEIGHT // 2)))

    pygame.display.update()
    clock.tick(60)

    # --- КЕРУВАННЯ ---
    keys = pygame.key.get_pressed()
    if keys[pygame.K_w]:
        client.send(b"UP")
    elif keys[pygame.K_s]:
        client.send(b"DOWN")
