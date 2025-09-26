import pygame
import random

from objects import Player, Bar, Ball, Block, ScoreCard, Message, Particle, generate_particles


def load_high_score():
    try:
        with open("high_score.txt", "r") as f:
            return int(f.read())
    except:
        return 0

def save_high_score(score):
    with open("high_score.txt", "w") as f:
        f.write(str(score))

pygame.init()
SCREEN = WIDTH, HEIGHT = 288, 512
info = pygame.display.Info()
width, height = info.current_w, info.current_h

if width >= height:
    win = pygame.display.set_mode(SCREEN, pygame.NOFRAME)
else:
    win = pygame.display.set_mode(SCREEN, pygame.NOFRAME | pygame.SCALED | pygame.FULLSCREEN)

clock = pygame.time.Clock()
FPS = 45

RED = (255, 0, 0)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (54, 69, 79)
c_list = [RED, BLACK, WHITE]

pygame.font.init()
score_font = pygame.font.Font('Fonts/BubblegumSans-Regular.ttf', 50)

coin_fx = pygame.mixer.Sound('Sounds/coin.mp3')
death_fx = pygame.mixer.Sound('Sounds/death.mp3')
move_fx = pygame.mixer.Sound('Sounds/move.mp3')

bg_list = []
for i in range(1, 5):
    ext = "jpeg" if i == 2 else "jpg"
    img = pygame.image.load(f"Assets/Backgrounds/bg{i}.{ext}")
    img = pygame.transform.scale(img, (WIDTH, HEIGHT))
    bg_list.append(img)

home_bg = pygame.image.load("Assets/Backgrounds/home.jpeg")
bg = home_bg

bar_group = pygame.sprite.Group()
ball_group = pygame.sprite.Group()
block_group = pygame.sprite.Group()
destruct_group = pygame.sprite.Group()
win_particle_group = pygame.sprite.Group()

bar_gap = 120
particles = []

p = Player(win)
score_card = ScoreCard(140, 40, win)

def destroy_bird():
    x, y = p.rect.center
    for _ in range(50):
        c = random.choice(c_list)
        destruct_group.add(Particle(x, y, 1, c, win))

def win_particles():
    positions = [(40, 120), (WIDTH - 20, 240), (15, HEIGHT - 30)]
    for x, y in positions:
        for _ in range(10):
            win_particle_group.add(Particle(x, y, 2, WHITE, win))

title_font = "Fonts/Robus-BWqOd.otf"
dodgy = Message(134, 90, 100, "Angry", title_font, WHITE, win)
walls = Message(164, 145, 80, "Walls", title_font, WHITE, win)

tap_to_play_font = "Fonts/DebugFreeTrial-MVdYB.otf"
tap_to_play = Message(144, 400, 32, "TAP TO PLAY", tap_to_play_font, WHITE, win)
tap_to_replay = Message(144, 400, 30, "Tap to Replay", tap_to_play_font, WHITE, win)

bar_width_list = [i for i in range(40, 150, 10)]
bar_frequency = 1200
bar_speed = 4
touched = False
pos = None
home_page = True
score_page = False
bird_dead = False
score = 0
high_score = load_high_score()
move_left = False
move_right = True
prev_x = 0
p_count = 0
score_list = []

running = True
last_bar = pygame.time.get_ticks() - bar_frequency

while running:
    win.blit(bg, (0, 0))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            if home_page or score_page:
                home_page = False
                score_page = False
                win_particle_group.empty()
                bg = random.choice(bg_list)

                particles = []
                last_bar = pygame.time.get_ticks() - bar_frequency
                bar_speed = 4
                bar_frequency = 1200
                bird_dead = False
                score = 0
                p_count = 0
                score_list.clear()

                block_group.empty()
                for _ in range(15):
                    x = random.randint(30, WIDTH - 30)
                    y = random.randint(60, HEIGHT - 60)
                    size = random.randint(8, 16)
                    block_group.add(Block(x, y, size, win))
            elif p.rect.collidepoint(event.pos):
                touched = True
                x, y = event.pos
                offset_x = p.rect.x - x

        if event.type == pygame.MOUSEBUTTONUP:
            touched = False

        if event.type == pygame.MOUSEMOTION and touched:
            x, y = event.pos
            if move_right and prev_x > x:
                move_right, move_left = False, True
                move_fx.play()
            elif move_left and prev_x < x:
                move_right, move_left = True, False
                move_fx.play()
            prev_x = x
            p.rect.x = x + offset_x

    if home_page:
        bg = home_bg
        particles = generate_particles(p, particles, WHITE, win)
        dodgy.update()
        walls.update()
        tap_to_play.update()
        p.update()

    elif score_page:
        bg = home_bg
        particles = generate_particles(p, particles, WHITE, win)
        tap_to_replay.update()
        p.update()
        score_msg.update()
        score_point.update()
        if p_count % 5 == 0:
            win_particles()
        p_count += 1
        win_particle_group.update()

    else:
        now = pygame.time.get_ticks()
        if now - last_bar >= bar_frequency and not bird_dead:
            bwidth = random.choice(bar_width_list)

            b1p = Bar(0, 0, bwidth + 3, GRAY, win)
            b1 = Bar(0, -3, bwidth, WHITE, win)
            b2p = Bar(bwidth + bar_gap + 3, 0, WIDTH - bwidth - bar_gap, GRAY, win)
            b2 = Bar(bwidth + bar_gap, -3, WIDTH - bwidth - bar_gap, WHITE, win)

            bar_group.add(b1p, b1, b2p, b2)

            color = random.choice(["red", "white"])
            x_pos = bwidth + 12 if random.choice([0, 1]) == 0 else bwidth + bar_gap - 12
            ball_group.add(Ball(x_pos, 10, 1, color, win))

            last_bar = now

        for ball in ball_group:
            if ball.rect.colliderect(p):
                if ball.color == "white":
                    ball.kill()
                    coin_fx.play()
                    score += 1
                    if score > high_score:
                        high_score = score
                    score_card.animate = True
                else:
                    if not bird_dead:
                        death_fx.play()
                        destroy_bird()
                    bird_dead = True
                    bar_speed = 0

        if pygame.sprite.spritecollide(p, bar_group, False) and not bird_dead:
            death_fx.play()
            destroy_bird()
            bird_dead = True
            bar_speed = 0

        block_group.update()
        bar_group.update(bar_speed)
        ball_group.update(bar_speed)

        if bird_dead:
            destruct_group.update()

        score_card.update(score)

        if not bird_dead:
            particles = generate_particles(p, particles, WHITE, win)
            p.update()

        if score and score % 10 == 0:
            rem = score // 10
            if rem not in score_list:
                score_list.append(rem)
                bar_speed += 1
                bar_frequency = max(400, bar_frequency - 200)

        if bird_dead and len(destruct_group) == 0:
            score_page = True
            font = "Fonts/BubblegumSans-Regular.ttf"
            if score < high_score:
                score_msg = Message(144, 60, 55, "Score", font, WHITE, win)
            else:
                score_msg = Message(144, 60, 55, "New High", font, WHITE, win)
            score_point = Message(144, 110, 45, f"{score}", font, WHITE, win)

        if score_page:
            block_group.empty()
            bar_group.empty()
            ball_group.empty()
            p.reset()

    clock.tick(FPS)
    pygame.display.update()

pygame.quit()
save_high_score(high_score)