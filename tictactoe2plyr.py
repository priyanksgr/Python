#!/usr/bin/env python3
"""
Tic-Tac-Toe Game
A graphical mouse-driven implementation using Tkinter
"""

import tkinter as tk
from tkinter import messagebox
import os

class TicTacToeGUI:
    def __init__(self):
        """Initialize the GUI game"""
        self.root = tk.Tk()
        self.root.title("Tic-Tac-Toe")
        self.root.geometry("400x500")
        self.root.resizable(False, False)
        
        # Game state
        self.board = [['' for _ in range(3)] for _ in range(3)]
        self.current_player = 'X'
        self.game_over = False
        self.winner = None
        self.moves_count = 0
        
        # Colors
        self.bg_color = "#2C3E50"
        self.button_color = "#34495E"
        self.x_color = "#E74C3C"
        self.o_color = "#3498DB"
        self.text_color = "#ECF0F1"
        
        self.setup_gui()
        
    def setup_gui(self):
        """Setup the graphical user interface"""
        # Configure main window
        self.root.configure(bg=self.bg_color)
        
        # Title label
        title_label = tk.Label(
            self.root,
            text="TIC-TAC-TOE",
            font=("Arial", 24, "bold"),
            bg=self.bg_color,
            fg=self.text_color
        )
        title_label.pack(pady=20)
        
        # Current player label
        self.player_label = tk.Label(
            self.root,
            text=f"Current Player: {self.current_player}",
            font=("Arial", 14),
            bg=self.bg_color,
            fg=self.text_color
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
        
        # New game button
        new_game_button = tk.Button(
            self.root,
            text="New Game",
            font=("Arial", 12, "bold"),
            bg="#27AE60",
            fg=self.text_color,
            relief="raised",
            command=self.new_game
        )
        new_game_button.pack(pady=20)
        
        # Status label
        self.status_label = tk.Label(
            self.root,
            text="Click any square to start!",
            font=("Arial", 12),
            bg=self.bg_color,
            fg=self.text_color
        )
        self.status_label.pack(pady=10)
        
    def button_click(self, row, col):
        """Handle button clicks"""
        if self.game_over:
            return
            
        if self.board[row][col] == '':
            # Make the move
            self.board[row][col] = self.current_player
            self.buttons[row][col].config(
                text=self.current_player,
                bg=self.x_color if self.current_player == 'X' else self.o_color,
                state="disabled"
            )
            self.moves_count += 1
            
            # Check for winner
            if self.check_winner():
                self.game_over = True
                self.winner = self.current_player
                self.show_winner()
                return
            
            # Check for tie
            if self.moves_count == 9:
                self.game_over = True
                self.show_tie()
                return
            
            # Switch players
            self.switch_player()
            self.update_display()
        else:
            # Square already taken
            self.status_label.config(text="Square already taken! Choose another.")
            self.root.after(1500, lambda: self.status_label.config(text=""))
    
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
    
    def switch_player(self):
        """Switch to the other player"""
        self.current_player = 'O' if self.current_player == 'X' else 'X'
    
    def update_display(self):
        """Update the display with current game state"""
        self.player_label.config(text=f"Current Player: {self.current_player}")
        self.status_label.config(text="")
    
    def show_winner(self):
        """Show winner message"""
        self.status_label.config(text=f"Player {self.winner} wins!")
        messagebox.showinfo("Game Over", f"🎉 Player {self.winner} wins! 🎉")
    
    def show_tie(self):
        """Show tie message"""
        self.status_label.config(text="It's a tie!")
        messagebox.showinfo("Game Over", "🤝 It's a tie! 🤝")
    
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
        
        # Update display
        self.update_display()
        self.status_label.config(text="New game started! Click any square to play.")
    
    def run(self):
        """Start the game"""
        self.root.mainloop()

def main():
    """Main function to run the game"""
    game = TicTacToeGUI()
    game.run()

if __name__ == "__main__":
    main()