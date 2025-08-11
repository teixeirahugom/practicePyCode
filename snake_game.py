#!/usr/bin/env python3
"""
Terminal Snake Game
A classic Snake game that runs in the terminal using Python curses library.

Controls:
- Arrow keys or WASD to move
- Q to quit
- R to restart after game over

Author: Terminal Snake Game
"""

import curses
import random
import time
from enum import Enum
from typing import List, Tuple

class Direction(Enum):
    UP = (-1, 0)
    DOWN = (1, 0)
    LEFT = (0, -1)
    RIGHT = (0, 1)

class SnakeGame:
    def __init__(self, stdscr):
        self.stdscr = stdscr
        self.setup_screen()
        self.reset_game()
        
    def setup_screen(self):
        """Initialize the screen and colors"""
        curses.curs_set(0)  # Hide cursor
        self.stdscr.nodelay(1)  # Non-blocking input
        self.game_speed = 100  # Game speed in milliseconds
        self.stdscr.timeout(self.game_speed)
        
        # Initialize colors
        curses.start_color()
        curses.init_pair(1, curses.COLOR_GREEN, curses.COLOR_BLACK)  # Snake
        curses.init_pair(2, curses.COLOR_RED, curses.COLOR_BLACK)    # Food
        curses.init_pair(3, curses.COLOR_YELLOW, curses.COLOR_BLACK) # Score
        curses.init_pair(4, curses.COLOR_WHITE, curses.COLOR_BLACK)  # Border
        
        # Get screen dimensions
        self.height, self.width = self.stdscr.getmaxyx()
        self.game_height = self.height - 4  # Leave space for UI
        self.game_width = self.width - 2
        
    def reset_game(self):
        """Reset the game to initial state"""
        # Snake starts in the middle, moving right
        start_y = self.game_height // 2
        start_x = self.game_width // 4
        
        self.snake = [
            (start_y, start_x),
            (start_y, start_x - 1),
            (start_y, start_x - 2)
        ]
        
        self.direction = Direction.RIGHT
        self.score = 0
        self.game_over = False
        self.paused = False
        
        # Reset game speed
        self.game_speed = 100
        self.stdscr.timeout(self.game_speed)
        
        # Place first food
        self.place_food()
        
    def place_food(self):
        """Place food at a random location not occupied by snake"""
        while True:
            food_y = random.randint(1, self.game_height - 2)
            food_x = random.randint(1, self.game_width - 2)
            
            if (food_y, food_x) not in self.snake:
                self.food = (food_y, food_x)
                break
                
    def handle_input(self):
        """Handle user input"""
        try:
            key = self.stdscr.getch()
            
            if key == ord('q') or key == ord('Q'):
                return False  # Quit game
                
            if key == ord('r') or key == ord('R'):
                if self.game_over:
                    self.reset_game()
                return True
                
            if key == ord('p') or key == ord('P'):
                self.paused = not self.paused
                return True
                
            if self.game_over or self.paused:
                return True
                
            # Movement keys
            new_direction = None
            if key == curses.KEY_UP or key == ord('w') or key == ord('W'):
                new_direction = Direction.UP
            elif key == curses.KEY_DOWN or key == ord('s') or key == ord('S'):
                new_direction = Direction.DOWN
            elif key == curses.KEY_LEFT or key == ord('a') or key == ord('A'):
                new_direction = Direction.LEFT
            elif key == curses.KEY_RIGHT or key == ord('d') or key == ord('D'):
                new_direction = Direction.RIGHT
                
            # Prevent snake from moving backward into itself
            if new_direction and self.is_valid_direction(new_direction):
                self.direction = new_direction
                
        except curses.error:
            pass  # No input available
            
        return True
        
    def is_valid_direction(self, new_direction: Direction) -> bool:
        """Check if the new direction is valid (not opposite to current)"""
        current = self.direction.value
        new = new_direction.value
        return (current[0] + new[0], current[1] + new[1]) != (0, 0)
        
    def move_snake(self):
        """Move the snake in the current direction"""
        if self.game_over or self.paused:
            return
            
        head_y, head_x = self.snake[0]
        dy, dx = self.direction.value
        new_head = (head_y + dy, head_x + dx)
        
        # Check wall collision
        if (new_head[0] <= 0 or new_head[0] >= self.game_height - 1 or
            new_head[1] <= 0 or new_head[1] >= self.game_width - 1):
            self.game_over = True
            return
            
        # Check self collision
        if new_head in self.snake:
            self.game_over = True
            return
            
        # Add new head
        self.snake.insert(0, new_head)
        
        # Check food collision
        if new_head == self.food:
            self.score += 10
            self.place_food()
            # Increase game speed slightly
            if self.game_speed > 50:
                self.game_speed = max(50, self.game_speed - 2)
                self.stdscr.timeout(self.game_speed)
        else:
            # Remove tail if no food eaten
            self.snake.pop()
            
    def draw_border(self):
        """Draw the game border"""
        # Top and bottom borders
        for x in range(self.game_width):
            self.stdscr.addch(0, x, '─', curses.color_pair(4))
            self.stdscr.addch(self.game_height - 1, x, '─', curses.color_pair(4))
            
        # Left and right borders
        for y in range(self.game_height):
            self.stdscr.addch(y, 0, '│', curses.color_pair(4))
            self.stdscr.addch(y, self.game_width - 1, '│', curses.color_pair(4))
            
        # Corners
        self.stdscr.addch(0, 0, '┌', curses.color_pair(4))
        self.stdscr.addch(0, self.game_width - 1, '┐', curses.color_pair(4))
        self.stdscr.addch(self.game_height - 1, 0, '└', curses.color_pair(4))
        self.stdscr.addch(self.game_height - 1, self.game_width - 1, '┘', curses.color_pair(4))
        
    def draw_snake(self):
        """Draw the snake"""
        for i, (y, x) in enumerate(self.snake):
            if i == 0:  # Head
                char = '●'
            else:  # Body
                char = '○'
            self.stdscr.addch(y, x, char, curses.color_pair(1))
            
    def draw_food(self):
        """Draw the food"""
        y, x = self.food
        self.stdscr.addch(y, x, '*', curses.color_pair(2))
        
    def draw_ui(self):
        """Draw the user interface"""
        # Score
        score_text = f"Score: {self.score}"
        self.stdscr.addstr(self.game_height + 1, 2, score_text, curses.color_pair(3))
        
        # Length
        length_text = f"Length: {len(self.snake)}"
        self.stdscr.addstr(self.game_height + 1, 20, length_text, curses.color_pair(3))
        
        # Controls
        controls = "Controls: Arrow keys/WASD=Move, P=Pause, Q=Quit"
        if len(controls) < self.width:
            self.stdscr.addstr(self.game_height + 2, 2, controls)
            
        # Game over message
        if self.game_over:
            game_over_text = "GAME OVER! Press R to restart or Q to quit."
            x = max(0, (self.width - len(game_over_text)) // 2)
            y = self.game_height // 2
            
            # Create a box around the message
            try:
                self.stdscr.addstr(y - 1, x - 2, "+" + "─" * (len(game_over_text) + 2) + "+")
                self.stdscr.addstr(y, x - 2, "│ " + game_over_text + " │")
                self.stdscr.addstr(y + 1, x - 2, "+" + "─" * (len(game_over_text) + 2) + "+")
            except curses.error:
                # Fallback if box doesn't fit
                self.stdscr.addstr(y, x, game_over_text)
                
        # Paused message
        if self.paused and not self.game_over:
            paused_text = "PAUSED - Press P to continue"
            x = max(0, (self.width - len(paused_text)) // 2)
            y = self.game_height // 2
            self.stdscr.addstr(y, x, paused_text, curses.color_pair(3))
            
    def draw(self):
        """Draw the entire game"""
        self.stdscr.clear()
        
        self.draw_border()
        self.draw_snake()
        self.draw_food()
        self.draw_ui()
        
        self.stdscr.refresh()
        
    def run(self):
        """Main game loop"""
        while True:
            if not self.handle_input():
                break
                
            self.move_snake()
            self.draw()

def main(stdscr):
    """Main function to run the game"""
    try:
        game = SnakeGame(stdscr)
        
        # Show welcome message
        welcome_lines = [
            "=== TERMINAL SNAKE GAME ===",
            "",
            "How to play:",
            "* Use arrow keys or WASD to move",
            "* Eat the red food (*) to grow and score points",
            "* Don't hit the walls or yourself!",
            "* Press P to pause, Q to quit",
            "",
            "Press any key to start..."
        ]
        
        stdscr.clear()
        height, width = stdscr.getmaxyx()
        
        for i, line in enumerate(welcome_lines):
            x = max(0, (width - len(line)) // 2)
            y = max(0, (height - len(welcome_lines)) // 2 + i)
            if y < height and x + len(line) < width:
                stdscr.addstr(y, x, line)
                
        stdscr.refresh()
        stdscr.getch()  # Wait for keypress
        
        game.run()
        
    except KeyboardInterrupt:
        pass

if __name__ == "__main__":
    # Check terminal size
    try:
        stdscr = curses.initscr()
        height, width = stdscr.getmaxyx()
        curses.endwin()
        
        if height < 20 or width < 60:
            print("Terminal too small! Please resize to at least 60x20 characters.")
            print(f"Current size: {width}x{height}")
            exit(1)
            
    except:
        print("Could not initialize terminal. Make sure you're running in a proper terminal.")
        exit(1)
        
    # Run the game
    curses.wrapper(main)

