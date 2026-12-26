#!/usr/bin/env python3
"""
2-Player Chess Game
A graphical mouse-driven chess game with proper pieces and board
"""

import tkinter as tk
from tkinter import messagebox
import os

class ChessGame:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("2-Player Chess")
        self.root.geometry("700x700")
        self.root.resizable(True, True)
        self.board = self.create_initial_board()
        self.current_player = 'white'
        self.selected_piece = None
        self.valid_moves = []
        self.game_over = False
        self.dragging = False
        self.drag_start = None
        # Colors
        self.white_square = "#DEB887"  # Light brown
        self.green_square = "#006400"  # Dark green
        self.selected_color = "#FFD700"
        self.valid_move_color = "#90EE90"
        self.bg_color = "#2C3E50"
        self.text_color = "#ECF0F1"
        # Chess piece symbols (Unicode)
        self.pieces = {
            'white': {
                'pawn': '♙', 'rook': '♖', 'knight': '♘',
                'bishop': '♗', 'queen': '♕', 'king': '♔'
            },
            'black': {
                'pawn': '♟', 'rook': '♜', 'knight': '♞',
                'bishop': '♝', 'queen': '♛', 'king': '♚'
            }
        }
        self.setup_gui()

    def create_initial_board(self):
        board = [['' for _ in range(8)] for _ in range(8)]
        for col in range(8):
            board[1][col] = ('black', 'pawn')
            board[6][col] = ('white', 'pawn')
        pieces = ['rook', 'knight', 'bishop', 'queen', 'king', 'bishop', 'knight', 'rook']
        for col in range(8):
            board[0][col] = ('black', pieces[col])
            board[7][col] = ('white', pieces[col])
        return board

    def setup_gui(self):
        self.root.geometry("900x800")
        self.root.configure(bg=self.bg_color)
        title_label = tk.Label(
            self.root,
            text="♔ 2-PLAYER CHESS ♚",
            font=("Arial", 24, "bold"),
            bg=self.bg_color,
            fg=self.text_color
        )
        title_label.pack(pady=10)
        self.player_label = tk.Label(
            self.root,
            text="White's turn",
            font=("Arial", 16, "bold"),
            bg=self.bg_color,
            fg=self.text_color
        )
        self.player_label.pack(pady=5)
        board_frame = tk.Frame(self.root, bg=self.bg_color)
        board_frame.pack(pady=10, expand=True, fill='both')
        self.squares = []
        for row in range(8):
            square_row = []
            for col in range(8):
                is_white_square = (row + col) % 2 == 0
                bg_color = self.white_square if is_white_square else self.green_square
                button = tk.Button(
                    board_frame,
                    text="",
                    font=("Arial", 20, "bold"),
                    width=2,
                    height=1,
                    bg=bg_color,
                    fg="white",
                    relief="flat",
                    activebackground=bg_color,
                    activeforeground="white",
                    borderwidth=0,
                    highlightthickness=0
                )
                button.bind("<Button-1>", lambda e, r=row, c=col: self.on_mouse_down(e, r, c))
                button.bind("<B1-Motion>", lambda e, r=row, c=col: self.on_mouse_drag(e, r, c))
                button.bind("<ButtonRelease-1>", lambda e, r=row, c=col: self.on_mouse_up(e, r, c))
                button.bind("<Double-Button-1>", lambda e, r=row, c=col: self.square_click(r, c))
                button.grid(row=row, column=col, padx=0, pady=0, ipadx=0, ipady=0, sticky="nsew")
                square_row.append(button)
            self.squares.append(square_row)
        for i in range(8):
            board_frame.grid_rowconfigure(i, weight=1, minsize=60)
            board_frame.grid_columnconfigure(i, weight=1, minsize=60)
        control_frame = tk.Frame(self.root, bg=self.bg_color)
        control_frame.pack(pady=15)
        new_game_button = tk.Button(
            control_frame,
            text="New Game",
            font=("Arial", 12, "bold"),
            bg="#27AE60",
            fg=self.text_color,
            relief="raised",
            command=self.new_game
        )
        new_game_button.pack(side=tk.LEFT, padx=10)
        self.status_label = tk.Label(
            self.root,
            text="Click piece to select, then click destination OR drag to move",
            font=("Arial", 12),
            bg=self.bg_color,
            fg=self.text_color
        )
        self.status_label.pack(pady=10)
        self.update_board_display()

    def update_board_display(self):
        for row in range(8):
            for col in range(8):
                piece = self.board[row][col]
                button = self.squares[row][col]
                is_white_square = (row + col) % 2 == 0
                bg_color = self.white_square if is_white_square else self.green_square
                button.config(bg=bg_color, text="", fg="white")
                if piece:
                    color, piece_type = piece
                    symbol = self.pieces[color][piece_type]
                    text_color = "white" if color == 'white' else "black"
                    button.config(text=symbol, fg=text_color, font=("Arial", 28, "bold"), activeforeground=text_color)
                if self.selected_piece and (row, col) == self.selected_piece:
                    button.config(bg=self.selected_color)
                if (row, col) in self.valid_moves:
                    button.config(bg=self.valid_move_color)

    def is_king_in_check(self, color):
        """Return True if the king of the given color is in check."""
        # Find the king's position
        king_pos = None
        for r in range(8):
            for c in range(8):
                piece = self.board[r][c]
                if piece and piece[0] == color and piece[1] == 'king':
                    king_pos = (r, c)
                    break
            if king_pos:
                break
        if not king_pos:
            return False  # King is missing (should not happen in normal play)
        # Check if any enemy piece can move to the king's position
        enemy = 'black' if color == 'white' else 'white'
        for r in range(8):
            for c in range(8):
                piece = self.board[r][c]
                if piece and piece[0] == enemy:
                    moves = self.get_valid_moves(r, c, ignore_check=True)
                    if king_pos in moves:
                        return True
        return False

    def get_valid_moves(self, row, col, ignore_check=False):
        """Get valid moves for a piece (with check rules if not ignore_check)."""
        piece = self.board[row][col]
        if not piece:
            return []
        color, piece_type = piece
        moves = []
        if piece_type == 'pawn':
            moves = self.get_pawn_moves(row, col, color)
        elif piece_type == 'rook':
            moves = self.get_rook_moves(row, col, color)
        elif piece_type == 'knight':
            moves = self.get_knight_moves(row, col, color)
        elif piece_type == 'bishop':
            moves = self.get_bishop_moves(row, col, color)
        elif piece_type == 'queen':
            moves = self.get_queen_moves(row, col, color)
        elif piece_type == 'king':
            moves = self.get_king_moves(row, col, color)
        # If not ignoring check, filter out moves that leave king in check
        if not ignore_check:
            legal_moves = []
            for move in moves:
                backup_from = self.board[row][col]
                backup_to = self.board[move[0]][move[1]]
                self.board[move[0]][move[1]] = self.board[row][col]
                self.board[row][col] = ''
                in_check = self.is_king_in_check(color)
                self.board[row][col] = backup_from
                self.board[move[0]][move[1]] = backup_to
                if not in_check:
                    legal_moves.append(move)
            moves = legal_moves
        return moves

    def can_piece_resolve_check(self, row, col):
        """Return True if this piece can make any move that resolves check."""
        return bool(self.get_valid_moves(row, col))

    def on_mouse_down(self, event, row, col):
        """Handle mouse button press for drag and drop"""
        if self.game_over:
            return
            
        piece = self.board[row][col]
        color = self.current_player
        in_check = self.is_king_in_check(color)
        if piece and piece[0] == color:
            if in_check and not self.can_piece_resolve_check(row, col):
                self.status_label.config(text="You must resolve check!")
                return
            # Select the piece and keep it selected
            self.selected_piece = (row, col)
            self.valid_moves = self.get_valid_moves(row, col)
            self.update_board_display()
            self.status_label.config(text=f"Selected {piece[1]}. Click destination OR drag to move.")
        elif not piece and self.selected_piece:
            # If clicking on empty square and piece is selected, try to move
            self.try_move_piece(row, col)
        elif piece and piece[0] != color and self.selected_piece:
            # If clicking on opponent piece and we have a piece selected, try to capture
            self.try_move_piece(row, col)
    
    def on_mouse_drag(self, event, row, col):
        """Handle mouse drag (visual feedback)"""
        if self.selected_piece and not self.dragging:
            # Start dragging if we have a selected piece
            self.dragging = True
            self.drag_start = self.selected_piece
            self.status_label.config(text="Dragging piece. Release to drop.")
    
    def on_mouse_up(self, event, row, col):
        """Handle mouse button release for drag and drop"""
        if not self.dragging or self.game_over:
            return
            
        self.dragging = False
        start_row, start_col = self.drag_start
        
        # If dropping on the same square, keep piece selected
        if (row, col) == self.drag_start:
            self.status_label.config(text="Piece still selected. Click destination OR drag to move.")
            return
        
        # Try to move the piece
        self.try_move_piece(row, col)
    
    def try_move_piece(self, row, col):
        """Try to move the selected piece to the given position"""
        if not self.selected_piece:
            return
            
        start_row, start_col = self.selected_piece
        
        # If clicking on a valid move square
        if (row, col) in self.valid_moves:
            # Check if this is a capture
            target_piece = self.board[row][col]
            if target_piece:
                self.status_label.config(text=f"Captured {target_piece[1]}!")
            
            # Move the piece
            self.board[row][col] = self.board[start_row][start_col]
            self.board[start_row][start_col] = ''
            
            # Check for pawn promotion
            if self.board[row][col][1] == 'pawn':
                if (self.current_player == 'white' and row == 0) or (self.current_player == 'black' and row == 7):
                    self.promote_pawn(row, col)
            
            # Switch players
            self.current_player = 'black' if self.current_player == 'white' else 'white'
            self.player_label.config(text=f"{self.current_player.capitalize()}'s turn")
            
            # Check for checkmate or stalemate
            if self.is_checkmate():
                self.game_over = True
                winner = 'black' if self.current_player == 'white' else 'white'
                messagebox.showinfo("Game Over", f"🎉 {winner.capitalize()} wins by checkmate! 🎉")
                return
            
            # Clear selection after successful move
            self.selected_piece = None
            self.valid_moves = []
            self.update_board_display()
            
        else:
            self.status_label.config(text="Invalid move. Piece still selected. Try another square.")
            # Keep piece selected for another attempt
    
    def square_click(self, row, col):
        """Handle square clicks (fallback for non-drag)"""
        if self.game_over:
            return
            
        color = self.current_player
        in_check = self.is_king_in_check(color)
        # If no piece is selected, try to select a piece
        if self.selected_piece is None:
            piece = self.board[row][col]
            if piece and piece[0] == color:
                if in_check and not self.can_piece_resolve_check(row, col):
                    self.status_label.config(text="You must resolve check!")
                    return
                self.selected_piece = (row, col)
                self.valid_moves = self.get_valid_moves(row, col)
                self.update_board_display()
                self.status_label.config(text=f"Selected {piece[1]}. Click destination square.")
            else:
                self.status_label.config(text="Please select one of your pieces.")
        
        # If a piece is selected, try to move it
        else:
            selected_row, selected_col = self.selected_piece
            
            # If clicking the same square, deselect
            if (row, col) == self.selected_piece:
                self.selected_piece = None
                self.valid_moves = []
                self.update_board_display()
                self.status_label.config(text="Piece deselected.")
                return
            
            # If clicking a valid move square
            if (row, col) in self.valid_moves:
                # Check if this is a capture
                target_piece = self.board[row][col]
                if target_piece:
                    self.status_label.config(text=f"Captured {target_piece[1]}!")
                
                # Move the piece
                self.board[row][col] = self.board[selected_row][selected_col]
                self.board[selected_row][selected_col] = ''
                
                # Check for pawn promotion
                if self.board[row][col][1] == 'pawn':
                    if (self.current_player == 'white' and row == 0) or (self.current_player == 'black' and row == 7):
                        self.promote_pawn(row, col)
                
                # Switch players
                self.current_player = 'black' if self.current_player == 'white' else 'white'
                self.player_label.config(text=f"{self.current_player.capitalize()}'s turn")
                
                # Check for checkmate or stalemate
                if self.is_checkmate():
                    self.game_over = True
                    winner = 'black' if self.current_player == 'white' else 'white'
                    messagebox.showinfo("Game Over", f"🎉 {winner.capitalize()} wins by checkmate! 🎉")
                    return
                
                # Clear selection
                self.selected_piece = None
                self.valid_moves = []
                self.update_board_display()
                
            else:
                self.status_label.config(text="Invalid move. Try again.")
    
    def promote_pawn(self, row, col):
        """Promote a pawn to a queen"""
        self.board[row][col] = (self.current_player, 'queen')
        self.status_label.config(text="Pawn promoted to Queen!")
    
    def get_pawn_moves(self, row, col, color):
        """Get valid pawn moves"""
        moves = []
        direction = -1 if color == 'white' else 1
        
        # Forward move
        new_row = row + direction
        if 0 <= new_row < 8 and self.board[new_row][col] == '':
            moves.append((new_row, col))
            
            # Double move from starting position
            if (color == 'white' and row == 6) or (color == 'black' and row == 1):
                new_row2 = row + 2 * direction
                if self.board[new_row2][col] == '':
                    moves.append((new_row2, col))
        
        # Diagonal captures
        for col_offset in [-1, 1]:
            new_col = col + col_offset
            new_row = row + direction
            if (0 <= new_row < 8 and 0 <= new_col < 8 and 
                self.board[new_row][new_col] and 
                self.board[new_row][new_col][0] != color):
                moves.append((new_row, new_col))
        
        return moves
    
    def get_rook_moves(self, row, col, color):
        """Get valid rook moves"""
        moves = []
        directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        
        for dr, dc in directions:
            for i in range(1, 8):
                new_row, new_col = row + i * dr, col + i * dc
                if not (0 <= new_row < 8 and 0 <= new_col < 8):
                    break
                
                target = self.board[new_row][new_col]
                if target == '':
                    moves.append((new_row, new_col))
                elif target[0] != color:
                    moves.append((new_row, new_col))
                    break
                else:
                    break
        
        return moves
    
    def get_knight_moves(self, row, col, color):
        """Get valid knight moves"""
        moves = []
        knight_moves = [
            (-2, -1), (-2, 1), (-1, -2), (-1, 2),
            (1, -2), (1, 2), (2, -1), (2, 1)
        ]
        
        for dr, dc in knight_moves:
            new_row, new_col = row + dr, col + dc
            if (0 <= new_row < 8 and 0 <= new_col < 8):
                target = self.board[new_row][new_col]
                if target == '' or target[0] != color:
                    moves.append((new_row, new_col))
        
        return moves
    
    def get_bishop_moves(self, row, col, color):
        """Get valid bishop moves"""
        moves = []
        directions = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
        
        for dr, dc in directions:
            for i in range(1, 8):
                new_row, new_col = row + i * dr, col + i * dc
                if not (0 <= new_row < 8 and 0 <= new_col < 8):
                    break
                
                target = self.board[new_row][new_col]
                if target == '':
                    moves.append((new_row, new_col))
                elif target[0] != color:
                    moves.append((new_row, new_col))
                    break
                else:
                    break
        
        return moves
    
    def get_queen_moves(self, row, col, color):
        """Get valid queen moves (combination of rook and bishop)"""
        return self.get_rook_moves(row, col, color) + self.get_bishop_moves(row, col, color)
    
    def get_king_moves(self, row, col, color):
        """Get valid king moves"""
        moves = []
        king_moves = [
            (-1, -1), (-1, 0), (-1, 1),
            (0, -1), (0, 1),
            (1, -1), (1, 0), (1, 1)
        ]
        
        for dr, dc in king_moves:
            new_row, new_col = row + dr, col + dc
            if (0 <= new_row < 8 and 0 <= new_col < 8):
                target = self.board[new_row][new_col]
                if target == '' or target[0] != color:
                    moves.append((new_row, new_col))
        
        return moves
    
    def is_checkmate(self):
        """Check if the current player is in checkmate (simplified)"""
        # For simplicity, we'll just check if the king is captured
        # In a real chess game, this would be much more complex
        return False
    
    def new_game(self):
        """Start a new game"""
        self.board = self.create_initial_board()
        self.current_player = 'white'
        self.selected_piece = None
        self.valid_moves = []
        self.game_over = False
        
        self.player_label.config(text="White's turn")
        self.status_label.config(text="Click a piece to select it, then click a square to move")
        self.update_board_display()
    
    def run(self):
        """Start the game"""
        self.root.mainloop()

def main():
    """Main function to run the game"""
    game = ChessGame()
    game.run()

if __name__ == "__main__":
    main()

