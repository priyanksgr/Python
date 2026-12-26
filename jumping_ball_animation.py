import math
import os
import random

import pygame

# --- Constants & Setup ---
pygame.init()
pygame.mouse.set_visible(False)  # only the bar should be visible

SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 680
FPS = 60

COLOR_BG_TOP = (20, 24, 36)
COLOR_BG_BOTTOM = (34, 42, 62)
COLOR_BALL = (255, 100, 50)
COLOR_BALL_HIGHLIGHT = (255, 180, 140)
COLOR_BAR = (80, 200, 255)
COLOR_TEXT = (240, 244, 255)
COLOR_TEXT_DIM = (150, 160, 185)
COLOR_GROUND = (70, 82, 110)
COLOR_ACCENT = (255, 210, 80)

# --- Game Configuration ---
BALL_RADIUS = 14

BAR_LENGTH = 110
BAR_HEIGHT = 14
BAR_Y_POS = SCREEN_HEIGHT - 70          # the bar sits a little above the floor

GROUND_Y = SCREEN_HEIGHT - 12           # top edge of the floor strip

GRAVITY = 900.0                         # px / s^2
INITIAL_BALL_SPEED = 260.0              # px / s - ball starts slow
SPEED_GROWTH_PER_SEC = 0.04             # speed grows by 4% every second
MAX_BALL_SPEED = 1400.0                 # safety cap so the ball can't tunnel

PADDLE_MAX_BOUNCE = math.radians(60)    # steepest bounce angle from vertical
MAX_STEP_PX = 8.0                       # sub-step size for reliable collisions

TOP_SCORES_LIMIT = 10
TOP_SCORES_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "top_scores.txt"
)


# ---------------------------------------------------------------- time utils

def format_time(seconds):
    """Format seconds as MM:SS.mmm (seconds + milliseconds)."""
    minutes = int(seconds) // 60
    secs = int(seconds) % 60
    millis = int((seconds - int(seconds)) * 1000)
    return f"{minutes:02d}:{secs:02d}.{millis:03d}"


def parse_time(text):
    """Parse an 'MM:SS.mmm' string back into seconds."""
    mm, sms = text.split(":")
    s, ms = sms.split(".")
    return int(mm) * 60 + int(s) + int(ms) / 1000.0


# ---------------------------------------------------------------- top scores

def load_top_scores():
    """Load the stored top-10 scores (list of (seconds, name), sorted desc)."""
    scores = []
    try:
        with open(TOP_SCORES_FILE, "r") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                # New format: "MM:SS.mmm|Name"; old files had only the time.
                if "|" in line:
                    time_text, name = line.split("|", 1)
                    name = name.strip() or "Player"
                else:
                    time_text, name = line, "Player"
                scores.append((parse_time(time_text.strip()), name))
    except FileNotFoundError:
        pass
    scores.sort(key=lambda item: item[0], reverse=True)
    return scores[:TOP_SCORES_LIMIT]


def add_top_score(time_str, player_name, scores):
    """Add a score (time + player name), keep top 10, and persist (in place)."""
    scores.append((parse_time(time_str), player_name))
    scores.sort(key=lambda item: item[0], reverse=True)
    del scores[TOP_SCORES_LIMIT:]
    with open(TOP_SCORES_FILE, "w") as f:
        for t, name in scores:
            f.write(f"{format_time(t)}|{name}\n")


top_scores = load_top_scores()


# ---------------------------------------------------------------- drawing

def make_background():
    """Build a static background: vertical gradient plus the floor strip."""
    surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    for y in range(SCREEN_HEIGHT):
        t = y / (SCREEN_HEIGHT - 1)
        color = tuple(
            int(top + (bottom - top) * t)
            for top, bottom in zip(COLOR_BG_TOP, COLOR_BG_BOTTOM)
        )
        pygame.draw.line(surface, color, (0, y), (SCREEN_WIDTH, y))
    pygame.draw.rect(
        surface, COLOR_GROUND,
        (0, GROUND_Y, SCREEN_WIDTH, SCREEN_HEIGHT - GROUND_Y),
    )
    return surface


# ---------------------------------------------------------------- ball

def spawn_ball():
    """Spawn the ball anywhere in the upper area, moving sideways and downwards."""
    x = random.uniform(BALL_RADIUS + 30, SCREEN_WIDTH - BALL_RADIUS - 30)
    y = random.uniform(BALL_RADIUS + 30, SCREEN_HEIGHT * 0.45)
    direction = random.choice((-1, 1))
    vx = direction * INITIAL_BALL_SPEED * random.uniform(0.75, 0.95)
    vy = INITIAL_BALL_SPEED * random.uniform(0.15, 0.35)
    return x, y, vx, vy


def update_ball(x, y, vx, vy, dt, paddle):
    """
    Advance the ball by dt seconds with sub-stepping so fast balls
    can't pass through the paddle. Returns (x, y, vx, vy, hit_floor).
    """
    speed = math.hypot(vx, vy)
    steps = max(1, int(math.ceil(speed * dt / MAX_STEP_PX)))
    h = dt / steps

    for _ in range(steps):
        # Gravity + gradual speed-up over time
        vy += GRAVITY * h
        grow = 1.0 + SPEED_GROWTH_PER_SEC * h
        vx *= grow
        vy *= grow

        speed = math.hypot(vx, vy)
        if speed > MAX_BALL_SPEED:
            scale = MAX_BALL_SPEED / speed
            vx *= scale
            vy *= scale

        x += vx * h
        y += vy * h

        # Left / right walls
        if x - BALL_RADIUS < 0:
            x = BALL_RADIUS
            vx = abs(vx)
        elif x + BALL_RADIUS > SCREEN_WIDTH:
            x = SCREEN_WIDTH - BALL_RADIUS
            vx = -abs(vx)

        # Ceiling
        if y - BALL_RADIUS < 0:
            y = BALL_RADIUS
            vy = abs(vy)

        # Paddle (only when the ball is coming down onto it)
        if vy > 0:
            horizontally_over = (
                x + BALL_RADIUS > paddle.left and x - BALL_RADIUS < paddle.right
            )
            touching_top = (
                y + BALL_RADIUS >= paddle.top and y - BALL_RADIUS < paddle.bottom
            )
            if horizontally_over and touching_top:
                y = paddle.top - BALL_RADIUS
                offset = (x - paddle.centerx) / (paddle.width / 2)
                offset = max(-1.0, min(1.0, offset))
                angle = offset * PADDLE_MAX_BOUNCE
                speed = math.hypot(vx, vy)
                vx = math.sin(angle) * speed
                vy = -math.cos(angle) * speed

        # Floor - the player lost
        if y + BALL_RADIUS >= GROUND_Y:
            y = GROUND_Y - BALL_RADIUS
            return x, y, vx, vy, True

    return x, y, vx, vy, False


# ---------------------------------------------------------------- name entry

def get_player_name(screen):
    """Ask for a player name using the keyboard (cursor is hidden)."""
    name = ""
    prompt_font = pygame.font.Font(None, 32)
    input_font = pygame.font.Font(None, 34)
    clock = pygame.time.Clock()

    while True:
        screen.fill((0, 0, 0))
        prompt_surf = prompt_font.render("Enter your player name:", True, (255, 255, 255))
        screen.blit(prompt_surf, (20, 20))

        box_rect = pygame.Rect(SCREEN_WIDTH // 2 - 230, 90, 460, 50)
        pygame.draw.rect(screen, (60, 60, 80), box_rect, 2)
        typed = input_font.render(name if name else " ", True, (255, 210, 80))
        screen.blit(typed, (box_rect.x + 10, box_rect.y + 10))

        hint_surf = prompt_font.render(
            "Type your name, press ENTER to start", True, (150, 150, 150)
        )
        screen.blit(hint_surf, (20, 160))

        pygame.display.flip()
        clock.tick(30)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "Player"
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    if name.strip():
                        return name
                elif event.key == pygame.K_BACKSPACE:
                    name = name[:-1]
                elif event.unicode and len(name) < 20:
                    name += event.unicode


# ---------------------------------------------------------------- main

def main():
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Keep It Up!")
    clock = pygame.time.Clock()

    player_name = get_player_name(screen)

    font_big = pygame.font.Font(None, 52)
    font = pygame.font.Font(None, 34)
    font_small = pygame.font.Font(None, 24)

    background = make_background()
    paddle = pygame.Rect(0, BAR_Y_POS, BAR_LENGTH, BAR_HEIGHT)

    best_time = top_scores[0][0] if top_scores else 0.0

    def new_ball():
        x, y, vx, vy = spawn_ball()
        return {
            "x": x, "y": y, "vx": vx, "vy": vy,
            "elapsed": 0.0, "game_over": False,
        }

    state = new_ball()
    running = True

    while running:
        dt = min(clock.tick(FPS) / 1000.0, 0.05)

        # --- Events ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif state["game_over"] and event.key in (pygame.K_SPACE, pygame.K_r):
                    state = new_ball()

        # --- Paddle follows the mouse horizontally, clamped to the screen ---
        mouse_x, _ = pygame.mouse.get_pos()
        paddle.centerx = max(
            BAR_LENGTH // 2,
            min(SCREEN_WIDTH - BAR_LENGTH // 2, mouse_x),
        )

        # --- Update ---
        if not state["game_over"]:
            state["elapsed"] += dt
            x, y, vx, vy, hit_floor = update_ball(
                state["x"], state["y"], state["vx"], state["vy"], dt, paddle
            )
            state.update(x=x, y=y, vx=vx, vy=vy)
            if hit_floor:
                state["game_over"] = True
                add_top_score(format_time(state["elapsed"]), player_name, top_scores)
                best_time = top_scores[0][0] if top_scores else 0.0

        # --- Draw ---
        screen.blit(background, (0, 0))

        # Ball
        bx, by = int(state["x"]), int(state["y"])
        pygame.draw.circle(screen, COLOR_BALL, (bx, by), BALL_RADIUS)
        pygame.draw.circle(
            screen, COLOR_BALL_HIGHLIGHT,
            (bx - BALL_RADIUS // 3, by - BALL_RADIUS // 3), BALL_RADIUS // 3,
        )

        # Paddle (only the bar is visible; the mouse pointer is hidden)
        pygame.draw.rect(screen, COLOR_BAR, paddle, border_radius=7)

        # --- HUD ---
        # Top-left: player name
        name_surf = font_small.render(f"PLAYER  {player_name}", True, COLOR_TEXT)
        screen.blit(name_surf, (22, 14))

        # Top-center: time counter (seconds + milliseconds)
        time_surf = font_big.render(format_time(state["elapsed"]), True, COLOR_TEXT)
        screen.blit(time_surf, (SCREEN_WIDTH // 2 - time_surf.get_width() // 2, 14))

        # Top-right: speed and best
        speed = math.hypot(state["vx"], state["vy"])
        speed_surf = font_small.render(f"SPEED {speed:4.0f} px/s", True, COLOR_TEXT_DIM)
        screen.blit(speed_surf, (SCREEN_WIDTH - speed_surf.get_width() - 20, 14))
        best_surf = font_small.render(f"BEST {format_time(best_time)}", True, COLOR_ACCENT)
        screen.blit(best_surf, (SCREEN_WIDTH - best_surf.get_width() - 20, 44))

        # Top-right, below: top 10 scores
        top_label_surf = font_small.render("TOP 10", True, COLOR_TEXT_DIM)
        screen.blit(top_label_surf, (SCREEN_WIDTH - top_label_surf.get_width() - 20, 70))
        for i, (t, name) in enumerate(top_scores[:TOP_SCORES_LIMIT]):
            line = f"{i + 1}. {format_time(t)} ({name})"
            txt = font_small.render(line, True, COLOR_TEXT)
            screen.blit(txt, (SCREEN_WIDTH - 20 - txt.get_width(), 90 + i * 18))

        if state["game_over"]:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 140))
            screen.blit(overlay, (0, 0))

            game_over_text = font_big.render("GAME OVER", True, COLOR_BALL)
            final_text = font.render(
                f"You kept the ball up for {format_time(state['elapsed'])}", True, COLOR_TEXT
            )
            restart_text = font_small.render(
                "Press SPACE or R to play again", True, COLOR_TEXT_DIM
            )
            screen.blit(
                game_over_text,
                game_over_text.get_rect(center=(SCREEN_WIDTH // 2, 230)),
            )
            screen.blit(final_text, final_text.get_rect(center=(SCREEN_WIDTH // 2, 300)))
            screen.blit(
                restart_text,
                restart_text.get_rect(center=(SCREEN_WIDTH // 2, 350)),
            )

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
