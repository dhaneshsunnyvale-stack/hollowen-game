import pygame
import random
import sys
import os

# Initialize Pygame
pygame.init()

# Constants
WIDTH, HEIGHT = 700, 800
GRID_SIZE = 10
CELL_SIZE = WIDTH // GRID_SIZE
FPS = 60
MAX_MOVES = 5
TARGET_SCORE = 600

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (128, 128, 128)

# Load images
try:
    pumpkin_img = pygame.image.load('assets/pumpkin.png')
    ghost_img = pygame.image.load('assets/ghost.png')
    bat_img = pygame.image.load('assets/bat.png')
    candy_img = pygame.image.load('assets/candy.png')
    background_img = pygame.image.load('assets/background.png')
    background_img = pygame.transform.scale(background_img, (WIDTH, HEIGHT))
except pygame.error as e:
    print(f"Error loading images: {e}")
    sys.exit(1)

# Scale images to fit cells
pumpkin_img = pygame.transform.scale(pumpkin_img, (CELL_SIZE, CELL_SIZE))
ghost_img = pygame.transform.scale(ghost_img, (CELL_SIZE, CELL_SIZE))
bat_img = pygame.transform.scale(bat_img, (CELL_SIZE, CELL_SIZE))
candy_img = pygame.transform.scale(candy_img, (CELL_SIZE, CELL_SIZE))

# Item types
ITEMS = [pumpkin_img, ghost_img, bat_img, candy_img]

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Halloween Match-3 Puzzle")
        self.clock = pygame.time.Clock()
        self.grid = [[random.choice(ITEMS) for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        self.selected = None
        self.score = 0
        self.moves = MAX_MOVES
        self.won = False
        self.lost = False
        self.font = pygame.font.SysFont(None, 36)
        self.big_font = pygame.font.SysFont(None, 72)
        # Remove any initial matches
        self.remove_initial_matches()

    def draw_grid(self):
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                x = col * CELL_SIZE
                y = row * CELL_SIZE
                if self.grid[row][col] is not None:
                    self.screen.blit(self.grid[row][col], (x, y))
                if self.selected == (row, col):
                    pygame.draw.rect(self.screen, WHITE, (x, y, CELL_SIZE, CELL_SIZE), 3)

    def get_cell_from_pos(self, pos):
        x, y = pos
        col = x // CELL_SIZE
        row = y // CELL_SIZE
        if 0 <= row < GRID_SIZE and 0 <= col < GRID_SIZE:
            return row, col
        return None

    def swap(self, pos1, pos2):
        r1, c1 = pos1
        r2, c2 = pos2
        self.grid[r1][c1], self.grid[r2][c2] = self.grid[r2][c2], self.grid[r1][c1]

    def find_matches(self):
        matches = set()
        # Check rows
        for row in range(GRID_SIZE):
            count = 1
            for col in range(1, GRID_SIZE):
                if self.grid[row][col] == self.grid[row][col-1]:
                    count += 1
                else:
                    if count >= 3:
                        for c in range(col - count, col):
                            matches.add((row, c))
                    count = 1
            if count >= 3:
                for c in range(GRID_SIZE - count, GRID_SIZE):
                    matches.add((row, c))
        # Check columns
        for col in range(GRID_SIZE):
            count = 1
            for row in range(1, GRID_SIZE):
                if self.grid[row][col] == self.grid[row-1][col]:
                    count += 1
                else:
                    if count >= 3:
                        for r in range(row - count, row):
                            matches.add((r, col))
                    count = 1
            if count >= 3:
                for r in range(GRID_SIZE - count, GRID_SIZE):
                    matches.add((r, col))
        return matches

    def remove_matches(self, matches, add_score=True):
        for row, col in matches:
            self.grid[row][col] = None
        if add_score:
            self.score += len(matches) * 10

    def drop_pieces(self):
        for col in range(GRID_SIZE):
            empty = []
            for row in range(GRID_SIZE):
                if self.grid[row][col] is None:
                    empty.append(row)
                elif empty:
                    self.grid[empty.pop(0)][col] = self.grid[row][col]
                    self.grid[row][col] = None
                    empty.append(row)
            for row in empty:
                self.grid[row][col] = random.choice(ITEMS)

    def remove_initial_matches(self):
        matches = self.find_matches()
        while matches:
            self.remove_matches(matches, add_score=False)
            self.drop_pieces()
            matches = self.find_matches()

    def run(self):
        running = True
        while running:
            self.screen.blit(background_img, (0, 0))
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    pos = self.get_cell_from_pos(event.pos)
                    if pos:
                        if self.selected is None:
                            self.selected = pos
                        else:
                            if self.selected != pos:
                                # Check if adjacent
                                r1, c1 = self.selected
                                r2, c2 = pos
                                if abs(r1 - r2) + abs(c1 - c2) == 1:
                                    self.swap(self.selected, pos)
                                    matches = self.find_matches()
                                    if matches:
                                        self.remove_matches(matches)
                                        self.drop_pieces()
                                    else:
                                        self.swap(self.selected, pos)  # Swap back if no match
                                        self.moves -= 1  # Decrement moves for invalid swap
                            self.selected = None

            self.draw_grid()
            score_text = self.font.render(f"Score: {self.score}/600", True, WHITE)
            self.screen.blit(score_text, (10, HEIGHT - 40))
            moves_text = self.font.render(f"Moves: {self.moves}", True, WHITE)
            self.screen.blit(moves_text, (WIDTH - 150, HEIGHT - 40))
            if self.score >= TARGET_SCORE and not self.won:
                self.won = True
                # Clear the grid
                self.grid = [[None for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
            if self.moves <= 0 and not self.lost:
                self.lost = True
                # Clear the grid
                self.grid = [[None for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
            if self.won:
                win_text = self.big_font.render("You Win!", True, WHITE)
                self.screen.blit(win_text, (WIDTH // 2 - 150, HEIGHT // 2 - 50))
            elif self.lost:
                lose_text = self.big_font.render("Game Over!", True, WHITE)
                self.screen.blit(lose_text, (WIDTH // 2 - 150, HEIGHT // 2 - 50))
            pygame.display.flip()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()
