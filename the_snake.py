"""
Модуль игры "Змейка" на Pygame.

Игра представляет собой классическую змейку, где игрок управляет змейкой,
собирает яблоки и избегает столкновений с самой собой.
"""

from random import choice, randint

import pygame


# Константы для размеров поля и сетки:
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Направления движения:
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Цвет фона - черный:
BOARD_BACKGROUND_COLOR = (30, 30, 30)

# Цвета границ
BORDER_SNAKE_COLOR = (0, 100, 0)
BORDER_APPLE_COLOR = (128, 0, 0)
BORDER_WRONGFOOD_COLOR = (179, 116, 0)
BORDER_STONES_COLOR = (64, 64, 64)

# Цвет яблока
APPLE_COLOR = (255, 0, 0)

# Цвет плохой еды - оранжевый:
WRONGFOOD_COLOR = (255, 165, 0)

# Цвет камня
STONES_COLOR = (128, 128, 128)

# Цвет змейки
SNAKE_COLOR = (0, 255, 0)

# Скорость движения змейки:
SPEED = 11


# Настройка игрового окна:
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)

# Заголовок окна игрового поля:
pygame.display.set_caption("Змейка")

# Настройка времени:
clock = pygame.time.Clock()


class GameManager:
    """
    Класс для управления всеми игровыми объектами.

    Решает проблему циклических зависимостей.
    """

    def __init__(self):
        """Инициирующий метод класса GameManager."""
        self.snake = Snake((SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.apples = []
        self.wrong_foods = []
        self.stones = []

        # Настройки количества объектов
        self.apple_count = randint(4, 8)
        self.wrong_food_count = randint(3, 6)
        self.stone_count = randint(5, 20)
        self.new_apple_count = randint(0, 2)
        self.new_wrong_food_count = randint(1, 4)

        self.generate_all_objects()

    def get_used_positions(self):
        """Возвращает все занятые позиции на поле."""
        occupied = set(self.snake.positions)

        # Добавляем позиции всех объектов
        for apple in self.apples:
            occupied.add(apple.position)
        for wrong_food in self.wrong_foods:
            occupied.add(wrong_food.position)
        for stone in self.stones:
            occupied.add(stone.position)

        return occupied

    def generate_all_objects(self):
        """Генерирует все игровые объекты с учетом занятых позиций."""
        occupied = self.get_used_positions()

        # Генерация яблок
        self.apples = []
        for _ in range(self.apple_count):
            apple = Apple()
            apple.randomize_position(occupied)
            self.apples.append(apple)
            occupied.add(apple.position)

        # Генерация плохой еды
        self.wrong_foods = []
        for _ in range(self.wrong_food_count):
            wrong_food = WrongFood()
            wrong_food.randomize_position(occupied)
            self.wrong_foods.append(wrong_food)
            occupied.add(wrong_food.position)

        # Генерация камней
        self.stones = []
        for _ in range(self.stone_count):
            stone = Stone()
            stone.randomize_position(occupied)
            self.stones.append(stone)
            occupied.add(stone.position)

    def conflicts(self):
        """Обрабатывает все столкновения змейки с другими объектами."""
        head_position = self.snake.get_head_position()

        self._handle_apple_collisions(head_position)
        self._handle_wrong_food_collisions(head_position)
        self._handle_stone_collisions(head_position)

    def _handle_apple_collisions(self, head_position):
        """Обрабатывает столкновения с яблоками."""
        for i, apple in enumerate(self.apples):
            if head_position == apple.position:
                self.snake.length += 1
                self.apples.pop(i)

                # Добавляем новые яблоки
                occupied = self.get_used_positions()
                for _ in range(self.new_apple_count):
                    new_apple = Apple()
                    new_apple.randomize_position(occupied)
                    self.apples.append(new_apple)
                    occupied.add(new_apple.position)
                break

    def _handle_wrong_food_collisions(self, head_position):
        """Обрабатывает столкновения с плохой едой."""
        for i, wrong_food in enumerate(self.wrong_foods):
            if head_position == wrong_food.position:
                self.snake.length -= 1
                if len(self.snake.positions) > self.snake.length:
                    self.snake.positions.pop()

                if self.snake.length < 1:
                    self.reset_game()
                else:
                    self.wrong_foods.pop(i)
                    # Добавляем новую плохую еду
                    occupied = self.get_used_positions()
                    for _ in range(self.new_wrong_food_count):
                        new_wrong_food = WrongFood()
                        new_wrong_food.randomize_position(occupied)
                        self.wrong_foods.append(new_wrong_food)
                        occupied.add(new_wrong_food.position)
                break

    def _handle_stone_collisions(self, head_position):
        """Обрабатывает столкновения с камнями."""
        for stone in self.stones:
            if head_position == stone.position:
                self.reset_game()
                break

    def reset_game(self):
        """Сбрасывает игру в начальное состояние."""
        self.snake.reset()
        self.generate_all_objects()
        print("Поражение :(")

    def draw_all(self, surface):
        """Отрисовывает все объекты на поверхности."""
        for apple in self.apples:
            apple.draw()
        for wrong_food in self.wrong_foods:
            wrong_food.draw()
        for stone in self.stones:
            stone.draw()
        self.snake.draw()


class GameObject:
    """
    Базовый класс для всех игровых объектов.

    Attributes:
        position (tuple): Координаты объекта на игровом поле.
    """

    body_color = None

    def __init__(self, position=None):
        """
        Инициализирует игровой объект.

        Args:
            position (tuple): Начальная позиция объекта. Если None,
                            устанавливается в центр экрана.
        """
        if position is None:
            position = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.position = position

    def draw(self):
        """Абстрактный метод для отрисовки объекта на экране."""
        pass


class Apple(GameObject):
    """
    Класс яблока, которое может быть съедено змейкой.

    Attributes:
        body_color (tuple): Цвет яблока в формате RGB.
    """

    def __init__(self, position=None):
        """
        Инициализирует яблоко.

        Args:
            position (tuple): Начальная позиция яблока.
        """
        super().__init__(position)
        self.body_color = APPLE_COLOR

    def randomize_position(self, used_positions=None):
        """
        Устанавливает случайную позицию для яблока.

        Args:
            occupied_positions (list, optional): Список занятых позиций
                для избежания пересечения.
        """
        if used_positions is None:
            used_positions = []

        while True:
            self.position = (
                randint(0, GRID_WIDTH - 1) * GRID_SIZE,
                randint(0, GRID_HEIGHT - 1) * GRID_SIZE,
            )
            if self.position not in used_positions:
                break

    def draw(self):
        """Отрисовывает яблоко на игровом поле."""
        rect = pygame.Rect(self.position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_APPLE_COLOR, rect, 1)


class WrongFood(Apple):
    """Класс плохой еды, уменьшающей длину змейки."""

    def __init__(self, position=None):
        """
        Инициализирует плохую еду.

        Args:
            position (tuple): Начальная позиция плохой еды.
        """
        super().__init__(position)
        self.body_color = WRONGFOOD_COLOR

    def randomize_position(self, occupied_positions=None):
        """
        Устанавливает случайную позицию для плохой еды.

        Args:
            occupied_positions (list, optional): Список занятых позиций
                для избежания пересечения.
        """
        if occupied_positions is None:
            occupied_positions = []

        while True:
            self.position = (
                randint(0, GRID_WIDTH - 1) * GRID_SIZE,
                randint(0, GRID_HEIGHT - 1) * GRID_SIZE,
            )
            if self.position not in occupied_positions:
                break

    def draw(self):
        """Отрисовывает плохую еду на игровом поле."""
        rect = pygame.Rect(self.position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_WRONGFOOD_COLOR, rect, 1)


class Stone(Apple):
    """
    Класс камней, являющихся препятствием для змейки.

    При столкновении с камнями игры начинается заново.
    """

    def __init__(self, position=None):
        """
        Инициализирует камни.

        Args:
            position (tuple): Начальная позиция камней.
        """
        super().__init__(position=None)
        self.body_color = STONES_COLOR

    def randomize_position(self, occupied_positions=None):
        """
        Устанавливает случайную позицию для камней.

        Args:
            occupied_positions (list, optional): Список занятых позиций
                для избежания пересечения.
        """
        if occupied_positions is None:
            occupied_positions = []

        while True:
            self.position = (
                randint(0, GRID_WIDTH - 1) * GRID_SIZE,
                randint(0, GRID_HEIGHT - 1) * GRID_SIZE,
            )
            if self.position not in occupied_positions:
                break

    def draw(self):
        """Отрисовывает камни на игровом поле."""
        rect = pygame.Rect(self.position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_STONES_COLOR, rect, 1)


class Snake(GameObject):
    """
    Класс змейки, управляемой игроком.

    Attributes:
        length (int): Текущая длина змейки.
        positions (list): Список позиций всех сегментов змейки.
        direction (tuple): Текущее направление движения.
        next_direction (tuple): Следующее направление движения.
        body_color (tuple): Цвет змейки в формате RGB.
        last (tuple): Позиция последнего удаленного сегмента.
    """

    def __init__(self, position=None):
        """
        Инициализирует змейку.

        Args:
            position (tuple): Начальная позиция головы змейки.
        """
        super().__init__(position)
        self.length = 1
        self.positions = [self.position]
        self.direction = RIGHT
        self.next_direction = None
        self.body_color = SNAKE_COLOR
        self.last = None

    def update_direction(self):
        """Метод обновления направления после нажатия на кнопку."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self):
        """
        Перемещает змейку в текущем направлении.

        Вычисляет новую позицию головы, добавляет ее в начало списка
        и при необходимости удаляет последний сегмент.
        """
        head_x, head_y = self.positions[0]
        dir_x, dir_y = self.direction

        new_x = (head_x + dir_x * GRID_SIZE) % SCREEN_WIDTH
        new_y = (head_y + dir_y * GRID_SIZE) % SCREEN_HEIGHT
        new_position = (new_x, new_y)

        self.last = self.positions[-1]
        self.positions.insert(0, new_position)

        if self.length < len(self.positions):
            self.positions.pop()

        if new_position in self.positions[1:]:
            self.reset()

    def draw(self):
        """
        Отрисовывает змейку на игровом поле.

        Отрисовывает все сегменты змейки
        и затирает последний удаленный сегмент.
        """
        for position in self.positions:
            rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, self.body_color, rect)
            pygame.draw.rect(screen, BORDER_SNAKE_COLOR, rect, 1)

        # Затирание последнего сегмента
        if self.last:
            last_rect = pygame.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, BOARD_BACKGROUND_COLOR, last_rect)

        # Отрисовка головы змейки
        head_rect = pygame.Rect(self.positions[0], (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, head_rect)
        pygame.draw.rect(screen, BORDER_SNAKE_COLOR, head_rect, 1)

    def get_head_position(self):
        """
        Возвращает позицию головы змейки.

        Returns:
            tuple: Координаты головы змейки.
        """
        return self.positions[0]

    def reset(self):
        """Сбрасывает змейку в начальное состояние после столкновения."""
        self.length = 1
        self.positions = [(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)]
        self.direction = choice([UP, DOWN, LEFT, RIGHT])
        self.next_direction = None
        print("Поражение :(")


def handle_keys(game_object):
    """
    Обрабатывает события клавиатуры для управления змейкой.

    Возможно управлять змейкой и стречками с помощью клавиш WASD

    Args:
        game_object (Snake): Объект змейки, которым управляет игрок.
    """
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit
        elif event.type == pygame.KEYDOWN:
            if (
                event.key == pygame.K_UP or event.key == pygame.K_w
            ) and game_object.direction != DOWN:
                game_object.next_direction = UP
            elif (
                event.key == pygame.K_DOWN or event.key == pygame.K_s
            ) and game_object.direction != UP:
                game_object.next_direction = DOWN
            elif (
                event.key == pygame.K_LEFT or event.key == pygame.K_a
            ) and game_object.direction != RIGHT:
                game_object.next_direction = LEFT
            elif (
                event.key == pygame.K_RIGHT or event.key == pygame.K_d
            ) and game_object.direction != LEFT:
                game_object.next_direction = RIGHT


def main():
    """
    Главная функция игры.

    Содержит основной игровой цикл, инициализацию объектов
    и логику обновления игры.
    """
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)
    pygame.display.set_caption("Змейка")
    clock = pygame.time.Clock()

    game_manager = GameManager()

    while True:
        clock.tick(SPEED)

        handle_keys(game_manager.snake)
        game_manager.snake.update_direction()

        old_length = game_manager.snake.length

        game_manager.snake.move()

        # Если длина змейки была сброшена из-за столкновения с собой
        if game_manager.snake.length == 1 and old_length > 1:
            game_manager.reset_game()

        # Обрабатываем столкновения через менеджер
        game_manager.conflicts()

        screen.fill(BOARD_BACKGROUND_COLOR)  # Очистка экрана

        # Отрисовываем все объекты через менеджер
        game_manager.draw_all(screen)

        pygame.display.update()


if __name__ == "__main__":
    main()
