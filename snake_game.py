import random
import sys
from dataclasses import dataclass

import pygame

# Настройки окна (разрешение) — под exe-версию
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
FPS = 12
CELL_SIZE = 24

# Цвета
BG_COLOR = (11, 19, 43)
GRID_COLOR = (28, 42, 74)
SNAKE_HEAD_COLOR = (6, 214, 160)
SNAKE_BODY_COLOR = (76, 201, 240)
FOOD_COLOR = (239, 71, 111)
TEXT_COLOR = (241, 250, 238)
ACCENT_COLOR = (255, 209, 102)


@dataclass(frozen=True)
class Point:
    x: int
    y: int


class SnakeGame:
    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption("Snake EXE Edition")
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()

        self.font = pygame.font.SysFont("Segoe UI", 30, bold=True)
        self.small_font = pygame.font.SysFont("Segoe UI", 22)

        self.grid_cols = WINDOW_WIDTH // CELL_SIZE
        self.grid_rows = WINDOW_HEIGHT // CELL_SIZE

        self.best_score = 0
        self.reset()

    def reset(self) -> None:
        start_x = self.grid_cols // 2
        start_y = self.grid_rows // 2

        self.snake = [
            Point(start_x, start_y),
            Point(start_x - 1, start_y),
            Point(start_x - 2, start_y),
        ]
        self.direction = Point(1, 0)
        self.pending_direction = self.direction
        self.score = 0
        self.game_over = False
        self.paused = False
        self.status_text = "Стрелки/WASD — управление, Space — пауза"
        self.food = self.spawn_food()

    def spawn_food(self) -> Point:
        while True:
            p = Point(
                random.randint(0, self.grid_cols - 1),
                random.randint(0, self.grid_rows - 1),
            )
            if p not in self.snake:
                return p

    def set_direction(self, new_direction: Point) -> None:
        reverse = Point(-self.direction.x, -self.direction.y)
        if new_direction != reverse:
            self.pending_direction = new_direction

    def update(self) -> None:
        if self.game_over or self.paused:
            return

        self.direction = self.pending_direction
        head = self.snake[0]
        next_head = Point(head.x + self.direction.x, head.y + self.direction.y)

        hit_wall = (
            next_head.x < 0
            or next_head.x >= self.grid_cols
            or next_head.y < 0
            or next_head.y >= self.grid_rows
        )
        hit_self = next_head in self.snake

        if hit_wall or hit_self:
            self.game_over = True
            self.status_text = "Игра окончена. Нажмите Enter для рестарта"
            self.best_score = max(self.best_score, self.score)
            return

        self.snake.insert(0, next_head)

        if next_head == self.food:
            self.score += 1
            self.best_score = max(self.best_score, self.score)
            self.food = self.spawn_food()
            self.status_text = "Отлично! +1"
        else:
            self.snake.pop()

    def draw_grid(self) -> None:
        for x in range(0, WINDOW_WIDTH, CELL_SIZE):
            pygame.draw.line(self.screen, GRID_COLOR, (x, 0), (x, WINDOW_HEIGHT), 1)
        for y in range(0, WINDOW_HEIGHT, CELL_SIZE):
            pygame.draw.line(self.screen, GRID_COLOR, (0, y), (WINDOW_WIDTH, y), 1)

    def draw_cell(self, point: Point, color: tuple[int, int, int]) -> None:
        rect = pygame.Rect(
            point.x * CELL_SIZE + 2,
            point.y * CELL_SIZE + 2,
            CELL_SIZE - 4,
            CELL_SIZE - 4,
        )
        pygame.draw.rect(self.screen, color, rect, border_radius=6)

    def draw(self) -> None:
        self.screen.fill(BG_COLOR)
        self.draw_grid()

        self.draw_cell(self.food, FOOD_COLOR)

        for index, segment in enumerate(self.snake):
            color = SNAKE_HEAD_COLOR if index == 0 else SNAKE_BODY_COLOR
            self.draw_cell(segment, color)

        title = self.font.render("🐍 Snake EXE Edition", True, TEXT_COLOR)
        score_text = self.small_font.render(f"Счёт: {self.score}", True, TEXT_COLOR)
        best_text = self.small_font.render(f"Рекорд: {self.best_score}", True, TEXT_COLOR)
        status = self.small_font.render(self.status_text, True, ACCENT_COLOR)

        self.screen.blit(title, (20, 14))
        self.screen.blit(score_text, (20, 58))
        self.screen.blit(best_text, (180, 58))
        self.screen.blit(status, (20, WINDOW_HEIGHT - 36))

        if self.paused and not self.game_over:
            pause_msg = self.font.render("Пауза", True, ACCENT_COLOR)
            self.screen.blit(
                pause_msg,
                (
                    WINDOW_WIDTH // 2 - pause_msg.get_width() // 2,
                    WINDOW_HEIGHT // 2 - pause_msg.get_height() // 2,
                ),
            )

        pygame.display.flip()

    def handle_key(self, key: int) -> None:
        if key in (pygame.K_UP, pygame.K_w):
            self.set_direction(Point(0, -1))
        elif key in (pygame.K_DOWN, pygame.K_s):
            self.set_direction(Point(0, 1))
        elif key in (pygame.K_LEFT, pygame.K_a):
            self.set_direction(Point(-1, 0))
        elif key in (pygame.K_RIGHT, pygame.K_d):
            self.set_direction(Point(1, 0))
        elif key == pygame.K_SPACE and not self.game_over:
            self.paused = not self.paused
            self.status_text = "Пауза" if self.paused else "Игра продолжается"
        elif key == pygame.K_RETURN and self.game_over:
            self.reset()

    def run(self) -> None:
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit(0)
                if event.type == pygame.KEYDOWN:
                    self.handle_key(event.key)

            self.update()
            self.draw()
            self.clock.tick(FPS)


if __name__ == "__main__":
    SnakeGame().run()
