"""
🐍 Snake Game — built with Pygame
Window: 600 × 400  |  Grid: 20 px  |  +10 pts per food
Speed increases every 50 pts. Press R to restart, Q to quit.
"""

import pygame
import random
import sys

# ─────────────────────────────────────────────
#  CONSTANTS
# ─────────────────────────────────────────────
WINDOW_WIDTH  = 600
WINDOW_HEIGHT = 400
CELL_SIZE     = 20          # grid cell in pixels

COLS = WINDOW_WIDTH  // CELL_SIZE   # 30 columns
ROWS = WINDOW_HEIGHT // CELL_SIZE   # 20 rows

BASE_FPS   = 10             # starting speed (frames per second)
SPEED_STEP = 2              # extra FPS gained each time score crosses a threshold
SPEED_EVERY = 50            # score milestone that triggers a speed-up

# ── Colour palette ──────────────────────────
BG_COLOR        = (15,  15,  15)   # near-black background
GRID_COLOR      = (30,  30,  30)   # subtle grid lines
SNAKE_HEAD      = (80,  200,  80)  # bright green head
SNAKE_BODY      = (50,  160,  50)  # darker green body
FOOD_COLOR      = (220,  60,  60)  # red food
TEXT_COLOR      = (230, 230, 230)  # white-ish text
SCORE_COLOR     = (180, 220, 100)  # lime score display
GAMEOVER_COLOR  = (220,  60,  60)  # red "Game Over" title
OVERLAY_COLOR   = (0,    0,   0, 170)  # semi-transparent overlay

# ── Directions (dx, dy) ────────────────────
UP    = ( 0, -1)
DOWN  = ( 0,  1)
LEFT  = (-1,  0)
RIGHT = ( 1,  0)

# ─────────────────────────────────────────────
#  HELPER FUNCTIONS
# ─────────────────────────────────────────────

def cell_rect(col: int, row: int) -> pygame.Rect:
    """Return a pygame.Rect for the given grid cell."""
    return pygame.Rect(col * CELL_SIZE, row * CELL_SIZE, CELL_SIZE, CELL_SIZE)


def random_food(snake_body: list) -> tuple:
    """Return a random grid position that is NOT occupied by the snake."""
    while True:
        pos = (random.randint(0, COLS - 1), random.randint(0, ROWS - 1))
        if pos not in snake_body:
            return pos


def draw_grid(surface: pygame.Surface) -> None:
    """Draw subtle grid lines to give a classic snake-game feel."""
    for x in range(0, WINDOW_WIDTH, CELL_SIZE):
        pygame.draw.line(surface, GRID_COLOR, (x, 0), (x, WINDOW_HEIGHT))
    for y in range(0, WINDOW_HEIGHT, CELL_SIZE):
        pygame.draw.line(surface, GRID_COLOR, (0, y), (WINDOW_WIDTH, y))


def draw_snake(surface: pygame.Surface, body: list) -> None:
    """Draw each segment of the snake; the head is a lighter shade."""
    for i, segment in enumerate(body):
        color = SNAKE_HEAD if i == 0 else SNAKE_BODY
        rect  = cell_rect(*segment)
        pygame.draw.rect(surface, color, rect, border_radius=4)
        # thin border so segments don't blur together
        pygame.draw.rect(surface, BG_COLOR, rect, 1, border_radius=4)


def draw_food(surface: pygame.Surface, pos: tuple) -> None:
    """Draw the food as a filled circle centred in its cell."""
    cx = pos[0] * CELL_SIZE + CELL_SIZE // 2
    cy = pos[1] * CELL_SIZE + CELL_SIZE // 2
    pygame.draw.circle(surface, FOOD_COLOR, (cx, cy), CELL_SIZE // 2 - 2)


def show_score(surface: pygame.Surface, font: pygame.font.Font, score: int) -> None:
    """Render the current score in the top-left corner."""
    text = font.render(f"Score: {score}", True, SCORE_COLOR)
    surface.blit(text, (8, 6))


def show_game_over(surface: pygame.Surface,
                   big_font: pygame.font.Font,
                   small_font: pygame.font.Font,
                   score: int) -> None:
    """Draw a semi-transparent overlay and the Game Over message."""
    # Semi-transparent dark overlay
    overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
    overlay.fill(OVERLAY_COLOR)
    surface.blit(overlay, (0, 0))

    # "Game Over" title
    title = big_font.render("GAME OVER", True, GAMEOVER_COLOR)
    surface.blit(title, title.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 50)))

    # Final score
    score_text = small_font.render(f"Final Score: {score}", True, TEXT_COLOR)
    surface.blit(score_text, score_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)))

    # Instructions
    restart = small_font.render("Press  R  to Restart   |   Q  to Quit", True, TEXT_COLOR)
    surface.blit(restart, restart.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 45)))


def current_fps(score: int) -> int:
    """Return the target FPS based on the current score (speeds up over time)."""
    return BASE_FPS + (score // SPEED_EVERY) * SPEED_STEP


# ─────────────────────────────────────────────
#  GAME STATE INITIALISATION
# ─────────────────────────────────────────────

def init_game() -> dict:
    """
    Return a fresh game state dictionary.
    Snake starts in the middle of the grid, moving right.
    """
    start_col = COLS // 2
    start_row = ROWS // 2
    body = [
        (start_col,     start_row),   # head
        (start_col - 1, start_row),   # body segment 1
        (start_col - 2, start_row),   # body segment 2
    ]
    return {
        "body":      body,
        "direction": RIGHT,
        "next_dir":  RIGHT,           # buffered input
        "food":      random_food(body),
        "score":     0,
        "alive":     True,
    }


# ─────────────────────────────────────────────
#  MAIN GAME LOOP
# ─────────────────────────────────────────────

def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("🐍  Snake")

    # Fonts
    big_font   = pygame.font.SysFont("consolas", 48, bold=True)
    small_font = pygame.font.SysFont("consolas", 22)

    clock = pygame.time.Clock()
    state = init_game()

    while True:
        # ── EVENT HANDLING ────────────────────
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                # Direction input — prevent 180° reversal
                if event.key == pygame.K_UP    and state["direction"] != DOWN:
                    state["next_dir"] = UP
                elif event.key == pygame.K_DOWN  and state["direction"] != UP:
                    state["next_dir"] = DOWN
                elif event.key == pygame.K_LEFT  and state["direction"] != RIGHT:
                    state["next_dir"] = LEFT
                elif event.key == pygame.K_RIGHT and state["direction"] != LEFT:
                    state["next_dir"] = RIGHT

                # Game-over controls
                if not state["alive"]:
                    if event.key == pygame.K_r:
                        state = init_game()
                    elif event.key == pygame.K_q:
                        pygame.quit()
                        sys.exit()

        # ── UPDATE LOGIC (only when alive) ───
        if state["alive"]:
            # Apply buffered direction
            state["direction"] = state["next_dir"]
            dx, dy = state["direction"]

            head    = state["body"][0]
            new_head = (head[0] + dx, head[1] + dy)

            # Wall collision
            if not (0 <= new_head[0] < COLS and 0 <= new_head[1] < ROWS):
                state["alive"] = False

            # Self collision
            elif new_head in state["body"]:
                state["alive"] = False

            else:
                state["body"].insert(0, new_head)   # move head forward

                if new_head == state["food"]:
                    # Ate food — grow (don't pop tail) and spawn new food
                    state["score"] += 10
                    state["food"]   = random_food(state["body"])
                else:
                    state["body"].pop()              # normal move — remove tail

        # ── DRAWING ───────────────────────────
        screen.fill(BG_COLOR)
        draw_grid(screen)
        draw_food(screen, state["food"])
        draw_snake(screen, state["body"])
        show_score(screen, small_font, state["score"])

        if not state["alive"]:
            show_game_over(screen, big_font, small_font, state["score"])

        pygame.display.flip()

        # ── FRAME RATE (speed up with score) ──
        clock.tick(current_fps(state["score"]))


# ─────────────────────────────────────────────
if __name__ == "__main__":
    main()
