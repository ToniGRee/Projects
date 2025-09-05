import pygame
import sys
import numpy as np
from pygame.locals import *

# Initialize pygame
pygame.init()

# Constants
WINDOW_WIDTH = 600
WINDOW_HEIGHT = 600
GRID_SIZE = 9
CELL_SIZE = 60
GRID_OFFSET = 20
BUTTON_HEIGHT = 40
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
LIGHT_BLUE = (173, 216, 230)
RED = (255, 0, 0)
GREEN = (0, 128, 0)

# Set up the display
WINDOW = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption('Sudoku Solver')
FONT = pygame.font.SysFont('Arial', 36)
SMALL_FONT = pygame.font.SysFont('Arial', 24)

class SudokuSolver:
    def __init__(self):
        self.grid = [[0 for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        self.original_grid = [[0 for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        self.selected = None
        self.solving = False
        self.solved = False
        self.unsolvable = False
        self.steps = []

    def draw_grid(self):
        # Fill background
        WINDOW.fill(WHITE)
        
        # Draw the grid
        for i in range(GRID_SIZE + 1):
            # Determine line thickness
            thickness = 2 if i % 3 == 0 else 1
            
            # Vertical lines
            pygame.draw.line(WINDOW, BLACK, 
                           (GRID_OFFSET + i * CELL_SIZE, GRID_OFFSET), 
                           (GRID_OFFSET + i * CELL_SIZE, GRID_OFFSET + GRID_SIZE * CELL_SIZE), 
                           thickness)
            
            # Horizontal lines
            pygame.draw.line(WINDOW, BLACK, 
                           (GRID_OFFSET, GRID_OFFSET + i * CELL_SIZE), 
                           (GRID_OFFSET + GRID_SIZE * CELL_SIZE, GRID_OFFSET + i * CELL_SIZE), 
                           thickness)
        
        # Draw numbers
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                if self.grid[row][col] != 0:
                    # Original numbers are black, filled numbers are blue
                    color = BLACK if self.original_grid[row][col] != 0 else (0, 0, 255)
                    num_text = FONT.render(str(self.grid[row][col]), True, color)
                    WINDOW.blit(num_text, 
                               (GRID_OFFSET + col * CELL_SIZE + CELL_SIZE // 3, 
                                GRID_OFFSET + row * CELL_SIZE + CELL_SIZE // 6))
        
        # Draw selected cell
        if self.selected:
            row, col = self.selected
            pygame.draw.rect(WINDOW, LIGHT_BLUE, 
                           (GRID_OFFSET + col * CELL_SIZE, GRID_OFFSET + row * CELL_SIZE, 
                            CELL_SIZE, CELL_SIZE), 3)
        
        # Draw solve button
        pygame.draw.rect(WINDOW, GREEN, 
                        (WINDOW_WIDTH // 2 - 100, WINDOW_HEIGHT - BUTTON_HEIGHT - 10, 
                         200, BUTTON_HEIGHT))
        solve_text = SMALL_FONT.render("SOLVE", True, WHITE)
        WINDOW.blit(solve_text, 
                   (WINDOW_WIDTH // 2 - solve_text.get_width() // 2, 
                    WINDOW_HEIGHT - BUTTON_HEIGHT - 10 + BUTTON_HEIGHT // 4))
        
        # Draw messages
        if self.unsolvable:
            message = SMALL_FONT.render("Unsolvable Sudoku!", True, RED)
            WINDOW.blit(message, 
                       (WINDOW_WIDTH // 2 - message.get_width() // 2, 
                        WINDOW_HEIGHT - BUTTON_HEIGHT - 50))
        elif self.solved:
            message = SMALL_FONT.render("Solved!", True, GREEN)
            WINDOW.blit(message, 
                       (WINDOW_WIDTH // 2 - message.get_width() // 2, 
                        WINDOW_HEIGHT - BUTTON_HEIGHT - 50))
        
        pygame.display.update()

    def handle_click(self, pos):
        x, y = pos
        
        # Check if solve button was clicked
        if (WINDOW_WIDTH // 2 - 100 <= x <= WINDOW_WIDTH // 2 + 100 and
            WINDOW_HEIGHT - BUTTON_HEIGHT - 10 <= y <= WINDOW_HEIGHT - 10):
            self.solve_sudoku()
            return
        
        # Check if grid was clicked
        if (GRID_OFFSET <= x <= GRID_OFFSET + GRID_SIZE * CELL_SIZE and
            GRID_OFFSET <= y <= GRID_OFFSET + GRID_SIZE * CELL_SIZE):
            col = (x - GRID_OFFSET) // CELL_SIZE
            row = (y - GRID_OFFSET) // CELL_SIZE
            self.selected = (row, col)
        else:
            self.selected = None

    def handle_key(self, key):
        if not self.selected or self.solving:
            return
        
        row, col = self.selected
        
        if key == K_BACKSPACE or key == K_DELETE or key == K_0:
            self.grid[row][col] = 0
            self.original_grid[row][col] = 0
            self.solved = False
            self.unsolvable = False
        elif K_1 <= key <= K_9:
            num = key - K_0
            self.grid[row][col] = num
            self.original_grid[row][col] = num
            self.solved = False
            self.unsolvable = False
        elif K_KP1 <= key <= K_KP9:
            num = key - K_KP0
            self.grid[row][col] = num
            self.original_grid[row][col] = num
            self.solved = False
            self.unsolvable = False

    def solve_sudoku(self):
        if self.solving:
            return
        
        self.solving = True
        self.solved = False
        self.unsolvable = False
        
        # Make a copy of the grid to solve
        grid_copy = [row[:] for row in self.grid]
        
        # Try to solve the Sudoku
        if self.solve_with_advanced_techniques(grid_copy):
            self.grid = grid_copy
            self.solved = True
        else:
            self.unsolvable = True
        
        self.solving = False

    def solve_with_advanced_techniques(self, grid):
        krit = np.asarray(grid)
        if np.count_nonzero(krit > 0) < 17:
            self.unsolvable = True
            
            return
            
        changed = True
        while changed:
            changed = False
            
            # Naked Single
            for row in range(9):
                for col in range(9):
                    if grid[row][col] == 0:
                        possible = self.get_possible_numbers(grid, row, col)
                        if len(possible) == 1:
                            grid[row][col] = possible[0]
                            changed = True
                            self.steps.append(f"Naked Single: Set {possible[0]} at ({row+1}, {col+1})")
            
            if not changed:
                # X-Wing
                xwing_found = self.apply_x_wing(grid)
                if xwing_found:
                    changed = True
                    continue
                
                # Y-Wing
                ywing_found = self.apply_y_wing(grid)
                if ywing_found:
                    changed = True
                    continue
        
        # If still not solved, try backtracking
        if not self.is_solved(grid):
            return self.backtrack_solve(grid)
        
        return True

    def get_possible_numbers(self, grid, row, col):
        if grid[row][col] != 0:
            return []
        
        used_numbers = set()
        
        # Check row
        used_numbers.update(grid[row])
        
        # Check column
        for r in range(9):
            used_numbers.add(grid[r][col])
        
        # Check 3x3 box
        box_row = (row // 3) * 3
        box_col = (col // 3) * 3
        for r in range(box_row, box_row + 3):
            for c in range(box_col, box_col + 3):
                used_numbers.add(grid[r][c])
        
        return [num for num in range(1, 10) if num not in used_numbers]

    def apply_x_wing(self, grid):
        # Check for X-Wing pattern in rows
        for num in range(1, 10):
            # Find rows with exactly two possible positions for this number
            rows_with_two = []
            for row in range(9):
                positions = []
                for col in range(9):
                    if grid[row][col] == 0 and num in self.get_possible_numbers(grid, row, col):
                        positions.append(col)
                if len(positions) == 2:
                    rows_with_two.append((row, positions))
            
            # Check if two rows have the same two columns
            for i in range(len(rows_with_two)):
                for j in range(i+1, len(rows_with_two)):
                    row1, cols1 = rows_with_two[i]
                    row2, cols2 = rows_with_two[j]
                    if cols1 == cols2:
                        # Found X-Wing - eliminate this number from these columns in other rows
                        col1, col2 = cols1
                        changed = False
                        for row in range(9):
                            if row != row1 and row != row2 and grid[row][col1] == 0:
                                possible = self.get_possible_numbers(grid, row, col1)
                                if num in possible:
                                    possible.remove(num)
                                    changed = True
                                    self.steps.append(f"X-Wing (rows): Eliminated {num} from ({row+1}, {col1+1})")
                            
                            if row != row1 and row != row2 and grid[row][col2] == 0:
                                possible = self.get_possible_numbers(grid, row, col2)
                                if num in possible:
                                    possible.remove(num)
                                    changed = True
                                    self.steps.append(f"X-Wing (rows): Eliminated {num} from ({row+1}, {col2+1})")
                        
                        if changed:
                            return True
        
        # Check for X-Wing pattern in columns (similar to rows)
        for num in range(1, 10):
            # Find columns with exactly two possible positions for this number
            cols_with_two = []
            for col in range(9):
                positions = []
                for row in range(9):
                    if grid[row][col] == 0 and num in self.get_possible_numbers(grid, row, col):
                        positions.append(row)
                if len(positions) == 2:
                    cols_with_two.append((col, positions))
            
            # Check if two columns have the same two rows
            for i in range(len(cols_with_two)):
                for j in range(i+1, len(cols_with_two)):
                    col1, rows1 = cols_with_two[i]
                    col2, rows2 = cols_with_two[j]
                    if rows1 == rows2:
                        # Found X-Wing - eliminate this number from these rows in other columns
                        row1, row2 = rows1
                        changed = False
                        for col in range(9):
                            if col != col1 and col != col2 and grid[row1][col] == 0:
                                possible = self.get_possible_numbers(grid, row1, col)
                                if num in possible:
                                    possible.remove(num)
                                    changed = True
                                    self.steps.append(f"X-Wing (cols): Eliminated {num} from ({row1+1}, {col+1})")
                            
                            if col != col1 and col != col2 and grid[row2][col] == 0:
                                possible = self.get_possible_numbers(grid, row2, col)
                                if num in possible:
                                    possible.remove(num)
                                    changed = True
                                    self.steps.append(f"X-Wing (cols): Eliminated {num} from ({row2+1}, {col+1})")
                        
                        if changed:
                            return True
        
        return False

    def apply_y_wing(self, grid):
        # Find all cells with exactly two possibilities (pivot candidates)
        pivot_candidates = []
        for row in range(9):
            for col in range(9):
                if grid[row][col] == 0:
                    possible = self.get_possible_numbers(grid, row, col)
                    if len(possible) == 2:
                        pivot_candidates.append((row, col, possible[0], possible[1]))
        
        # Try to find Y-Wing pattern
        for pivot in pivot_candidates:
            pivot_row, pivot_col, a, b = pivot
            
            # Find pincers (cells that see the pivot and have exactly two possibilities)
            pincers = []
            for row in range(9):
                for col in range(9):
                    if (row == pivot_row or col == pivot_col or 
                        (row // 3 == pivot_row // 3 and col // 3 == pivot_col // 3)):
                        if (row, col) != (pivot_row, pivot_col) and grid[row][col] == 0:
                            possible = self.get_possible_numbers(grid, row, col)
                            if len(possible) == 2:
                                pincers.append((row, col, possible[0], possible[1]))
            
            # Check all pairs of pincers
            for i in range(len(pincers)):
                for j in range(i+1, len(pincers)):
                    row1, col1, a1, b1 = pincers[i]
                    row2, col2, a2, b2 = pincers[j]
                    
                    # Find the common number (c) between the pincers that's not in the pivot
                    pivot_numbers = {a, b}
                    pincer1_numbers = {a1, b1}
                    pincer2_numbers = {a2, b2}
                    
                    # Get all involved numbers
                    involved_numbers = pivot_numbers.union(pincer1_numbers).union(pincer2_numbers)
                    if len(involved_numbers) != 3:
                        continue  # Not a Y-Wing pattern
                    
                    # The common number is the one not in the pivot
                    c = (involved_numbers - pivot_numbers).pop()
                    
                    # Check if the pattern matches Y-Wing requirements
                    if (pivot_numbers.intersection(pincer1_numbers) and 
                        pivot_numbers.intersection(pincer2_numbers) and
                        c in pincer1_numbers and 
                        c in pincer2_numbers):
                        
                        # Cells that see both pincers can't have c
                        changed = False
                        for row in range(9):
                            for col in range(9):
                                if ((row == row1 or col == col1 or 
                                     (row // 3 == row1 // 3 and col // 3 == col1 // 3)) and
                                    (row == row2 or col == col2 or 
                                     (row // 3 == row2 // 3 and col // 3 == col2 // 3)) and
                                    grid[row][col] == 0 and c in self.get_possible_numbers(grid, row, col)):
                                    
                                    possible = self.get_possible_numbers(grid, row, col)
                                    if c in possible:
                                        possible.remove(c)
                                        changed = True
                                        self.steps.append(f"Y-Wing: Eliminated {c} from ({row+1}, {col+1})")
                                    
                        if changed:
                            return True
        return False

    def backtrack_solve(self, grid):
        empty = self.find_empty_cell(grid)
        if not empty:
            return True
        
        row, col = empty
        
        for num in range(1, 10):
            if self.is_valid(grid, row, col, num):
                grid[row][col] = num
                
                if self.backtrack_solve(grid):
                    return True
                
                grid[row][col] = 0
        
        return False

    def find_empty_cell(self, grid):
        for row in range(9):
            for col in range(9):
                if grid[row][col] == 0:
                    return (row, col)
        return None

    def is_valid(self, grid, row, col, num):
        # Check row
        if num in grid[row]:
            return False
        
        # Check column
        for r in range(9):
            if grid[r][col] == num:
                return False
        
        # Check 3x3 box
        box_row = (row // 3) * 3
        box_col = (col // 3) * 3
        for r in range(box_row, box_row + 3):
            for c in range(box_col, box_col + 3):
                if grid[r][c] == num:
                    return False
        
        return True

    def is_solved(self, grid):
        for row in range(9):
            for col in range(9):
                if grid[row][col] == 0:
                    return False
                
                # Check if the number is valid
                temp = grid[row][col]
                grid[row][col] = 0
                if not self.is_valid(grid, row, col, temp):
                    grid[row][col] = temp
                    return False
                grid[row][col] = temp
        
        return True

def main():
    solver = SudokuSolver()
    clock = pygame.time.Clock()
    
    while True:
        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == MOUSEBUTTONDOWN:
                solver.handle_click(event.pos)
            elif event.type == KEYDOWN:
                solver.handle_key(event.key)
        
        solver.draw_grid()
        clock.tick(30)

if __name__ == "__main__":
    main()