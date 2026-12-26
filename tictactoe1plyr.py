#!/usr/bin/env python3
"""
Tic-Tac-Toe Game
A one-player graphical game where you play against the computer
"""

import tkinter as tk
from tkinter import messagebox
import random
import os

class TicTacToeGUI:
    def __init__(self):
        """Initialize the GUI game"""
        self.root = tk.Tk()
        self.root.title("Tic-Tac-Toe vs Computer")
        self.root.geometry("450x600")
        self.root.resizable(False, False)
        
        # Game state
        self.board = [['' for _ in range(3)] for _ in range(3)]
        self.current_player = 'X'  # Human player
        self.computer_player = 'O'  # Computer player
        self.game_over = False
        self.winner = None
        self.moves_count = 0
        
        # Colors
        self.bg_color = "#2C3E50"
        self.button_color = "#34495E"
        self.x_color = "#E74C3C"  # Human player (red)
        self.o_color = "#3498DB"  # Computer player (blue)
        self.text_color = "#ECF0F1"
        
        self.setup_gui()
        
    def setup_gui(self):
        """Setup the graphical user interface"""
        # Configure main window
        self.root.configure(bg=self.bg_color)
        
        # Title label
        title_label = tk.Label(
            self.root,
            text="TIC-TAC-TOE vs COMPUTER",
            font=("Arial", 20, "bold"),
            bg=self.bg_color,
            fg=self.text_color
        )
        title_label.pack(pady=15)
        
        # Player info
        player_info = tk.Label(
            self.root,
            text="You: X (Red) | Computer: O (Blue)",
            font=("Arial", 12),
            bg=self.bg_color,
            fg=self.text_color
        )
        player_info.pack(pady=5)
        
        # Current player label
        self.player_label = tk.Label(
            self.root,
            text="Your turn (X)",
            font=("Arial", 14, "bold"),
            bg=self.bg_color,
            fg=self.x_color
        )
        self.player_label.pack(pady=10)
        
        # Game board frame
        board_frame = tk.Frame(self.root, bg=self.bg_color)
        board_frame.pack(pady=20)
        
        # Create buttons for the game board
        self.buttons = []
        for i in range(3):
            row = []
            for j in range(3):
                button = tk.Button(
                    board_frame,
                    text="",
                    font=("Arial", 20, "bold"),
                    width=6,
                    height=3,
                    bg=self.button_color,
                    fg=self.text_color,
                    relief="raised",
                    command=lambda row=i, col=j: self.button_click(row, col)
                )
                button.grid(row=i, column=j, padx=5, pady=5)
                row.append(button)
            self.buttons.append(row)
        
        # Control buttons frame
        control_frame = tk.Frame(self.root, bg=self.bg_color)
        control_frame.pack(pady=15)
        
        # New game button
        new_game_button = tk.Button(
            control_frame,
            text="New Game",
            font=("Arial", 12, "bold"),
            bg="#27AE60",
            fg=self.text_color,
            relief="raised",
            command=self.new_game
        )
        new_game_button.pack(side=tk.LEFT, padx=5)
        
        # Difficulty button
        self.difficulty_var = tk.StringVar(value="Hard")
        self.difficulty_button = tk.Button(
            control_frame,
            text="Difficulty: Hard",
            font=("Arial", 12, "bold"),
            bg="#F39C12",
            fg=self.text_color,
            relief="raised",
            command=self.toggle_difficulty
        )
        self.difficulty_button.pack(side=tk.LEFT, padx=5)
        
        # Play Again button - ALWAYS VISIBLE
        self.play_again_button = tk.Button(
            self.root,
            text="🎮 PLAY AGAIN 🎮",
            font=("Arial", 14, "bold"),
            bg="#E74C3C",
            fg="white",
            relief="raised",
            command=self.play_again,
            width=20,
            height=2
        )
        self.play_again_button.pack(pady=10)
        
        # Status label
        self.status_label = tk.Label(
            self.root,
            text="Click any square to start!",
            font=("Arial", 12),
            bg=self.bg_color,
            fg=self.text_color
        )
        self.status_label.pack(pady=10)
        
        # Initially disable play again button
        self.play_again_button.config(state="disabled")
        
    def toggle_difficulty(self):
        """Toggle between Easy and Hard difficulty"""
        current = self.difficulty_var.get()
        new_difficulty = "Easy" if current == "Hard" else "Hard"
        self.difficulty_var.set(new_difficulty)
        self.difficulty_button.config(text=f"Difficulty: {new_difficulty}")
        self.status_label.config(text=f"Difficulty changed to {new_difficulty}")
        self.root.after(1500, lambda: self.status_label.config(text=""))
        
    def button_click(self, row, col):
        """Handle human player button clicks"""
        if self.game_over or self.current_player != 'X':
            return
            
        if self.board[row][col] == '':
            # Human makes move
            self.make_move(row, col, 'X')
            
            # Check for human win
            if self.check_winner():
                self.game_over = True
                self.winner = 'X'
                self.show_winner()
                return
            
            # Check for tie
            if self.moves_count == 9:
                self.game_over = True
                self.show_tie()
                return
            
            # Switch to computer's turn
            self.current_player = 'O'
            self.update_display()
            
            # Computer makes move after a short delay
            self.root.after(500, self.computer_move)
        else:
            # Square already taken
            self.status_label.config(text="Square already taken! Choose another.")
            self.root.after(1500, lambda: self.status_label.config(text=""))
    
    def computer_move(self):
        """Computer makes its move"""
        if self.game_over:
            return
            
        # Get computer's move
        row, col = self.get_computer_move()
        
        # Make the move
        self.make_move(row, col, 'O')
        
        # Check for computer win
        if self.check_winner():
            self.game_over = True
            self.winner = 'O'
            self.show_winner()
            return
        
        # Check for tie
        if self.moves_count == 9:
            self.game_over = True
            self.show_tie()
            return
        
        # Switch back to human's turn
        self.current_player = 'X'
        self.update_display()
    
    def get_computer_move(self):
        """Get the computer's move based on difficulty"""
        difficulty = self.difficulty_var.get()
        
        if difficulty == "Hard":
            # Try to win, then block, then take center, then random
            move = self.get_best_move()
            if move:
                return move
        
        # Easy mode or fallback: random move
        empty_positions = []
        for i in range(3):
            for j in range(3):
                if self.board[i][j] == '':
                    empty_positions.append((i, j))
        
        return random.choice(empty_positions)
    
    def get_best_move(self):
        """Get the best move for the computer (Hard difficulty)"""
        # First, try to win
        for i in range(3):
            for j in range(3):
                if self.board[i][j] == '':
                    self.board[i][j] = 'O'
                    if self.check_winner():
                        self.board[i][j] = ''
                        return (i, j)
                    self.board[i][j] = ''
        
        # Second, block human from winning
        for i in range(3):
            for j in range(3):
                if self.board[i][j] == '':
                    self.board[i][j] = 'X'
                    if self.check_winner():
                        self.board[i][j] = ''
                        return (i, j)
                    self.board[i][j] = ''
        
        # Third, take center if available
        if self.board[1][1] == '':
            return (1, 1)
        
        # Fourth, take corners
        corners = [(0, 0), (0, 2), (2, 0), (2, 2)]
        available_corners = [corner for corner in corners if self.board[corner[0]][corner[1]] == '']
        if available_corners:
            return random.choice(available_corners)
        
        # Finally, take any available edge
        edges = [(0, 1), (1, 0), (1, 2), (2, 1)]
        available_edges = [edge for edge in edges if self.board[edge[0]][edge[1]] == '']
        if available_edges:
            return random.choice(available_edges)
        
        return None
    
    def make_move(self, row, col, player):
        """Make a move on the board"""
        self.board[row][col] = player
        self.buttons[row][col].config(
            text=player,
            bg=self.x_color if player == 'X' else self.o_color,
            state="disabled"
        )
        self.moves_count += 1
    
    def check_winner(self):
        """Check if there's a winner"""
        # Check rows
        for row in self.board:
            if row[0] == row[1] == row[2] != '':
                return True
        
        # Check columns
        for col in range(3):
            if (self.board[0][col] == self.board[1][col] == 
                self.board[2][col] != ''):
                return True
        
        # Check diagonals
        if (self.board[0][0] == self.board[1][1] == 
            self.board[2][2] != ''):
            return True
        
        if (self.board[0][2] == self.board[1][1] == 
            self.board[2][0] != ''):
            return True
        
        return False
    
    def update_display(self):
        """Update the display with current game state"""
        if self.current_player == 'X':
            self.player_label.config(text="Your turn (X)", fg=self.x_color)
        else:
            self.player_label.config(text="Computer thinking...", fg=self.o_color)
        self.status_label.config(text="")
    
    def show_winner(self):
        """Show winner message"""
        if self.winner == 'X':
            self.status_label.config(text="🎉 YOU WIN! Click PLAY AGAIN to restart! 🎉")
            messagebox.showinfo("Game Over", "🎉 Congratulations! You win! 🎉")
        else:
            self.status_label.config(text="😔 Computer wins! Click PLAY AGAIN to restart! 😔")
            messagebox.showinfo("Game Over", "😔 Computer wins! Better luck next time! 😔")
        
        # Enable play again button
        self.play_again_button.config(state="normal", bg="#27AE60")
    
    def show_tie(self):
        """Show tie message"""
        self.status_label.config(text="🤝 It's a tie! Click PLAY AGAIN to restart! 🤝")
        messagebox.showinfo("Game Over", "🤝 It's a tie! Good game! 🤝")
        
        # Enable play again button
        self.play_again_button.config(state="normal", bg="#27AE60")
    
    def new_game(self):
        """Start a new game"""
        # Reset game state
        self.board = [['' for _ in range(3)] for _ in range(3)]
        self.current_player = 'X'
        self.game_over = False
        self.winner = None
        self.moves_count = 0
        
        # Reset buttons
        for i in range(3):
            for j in range(3):
                self.buttons[i][j].config(
                    text="",
                    bg=self.button_color,
                    state="normal"
                )
        
        # Disable play again button during active game
        self.play_again_button.config(state="disabled", bg="#E74C3C")
        
        # Update display
        self.update_display()
        self.status_label.config(text="New game started! Click any square to play.")
    
    def play_again(self):
        """Play again after game ends"""
        self.new_game()
    
    def run(self):
        """Start the game"""
        self.root.mainloop()

def main():
    """Main function to run the game"""
    game = TicTacToeGUI()
    game.run()

if __name__ == "__main__":
    main()