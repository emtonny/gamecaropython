import tkinter as tk
from tkinter import messagebox

BOARD_SIZE = 10
CELL_SIZE = 40
DEPTH = 2  # Độ sâu tìm kiếm của AI

class CaroGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Caro 10x10 - Người vs AI")
        self.canvas = tk.Canvas(root, width=BOARD_SIZE * CELL_SIZE, height=BOARD_SIZE * CELL_SIZE, bg="white")
        self.canvas.pack()

        self.board = [["" for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        self.current_player = "X"  # Người chơi là "X", AI là "O"
        self.canvas.bind("<Button-1>", self.click)
        self.draw_board()

    def draw_board(self):
        for i in range(BOARD_SIZE):
            self.canvas.create_line(0, i * CELL_SIZE, BOARD_SIZE * CELL_SIZE, i * CELL_SIZE)
            self.canvas.create_line(i * CELL_SIZE, 0, i * CELL_SIZE, BOARD_SIZE * CELL_SIZE)

    def click(self, event):
        if self.current_player != "X":
            return  # Chỉ người chơi được click

        col = event.x // CELL_SIZE
        row = event.y // CELL_SIZE

        if self.board[row][col] == "":
            self.make_move(row, col)

            if not self.check_game_end(row, col):
                self.root.after(300, self.ai_move)

    def make_move(self, row, col):
        self.board[row][col] = self.current_player
        self.draw_mark(row, col)
        self.current_player = "O" if self.current_player == "X" else "X"

    def draw_mark(self, row, col):
        x = col * CELL_SIZE + CELL_SIZE // 2
        y = row * CELL_SIZE + CELL_SIZE // 2
        mark = self.board[row][col]
        color = "blue" if mark == "X" else "red"
        self.canvas.create_text(x, y, text=mark, font=("Arial", 20), fill=color)

    def check_game_end(self, row, col):
        if self.check_winner(row, col):
            winner = self.board[row][col]
            messagebox.showinfo("Kết thúc", f"Người chơi {winner} thắng!")
            self.reset_game()
            return True
        elif self.check_draw():
            messagebox.showinfo("Kết thúc", "Hòa!")
            self.reset_game()
            return True
        return False

    def check_draw(self):
        return all(self.board[r][c] != "" for r in range(BOARD_SIZE) for c in range(BOARD_SIZE))

    def check_winner(self, row, col):
        for dr, dc in [(0, 1), (1, 0), (1, 1), (1, -1)]:
            count, block = self.count_direction(row, col, dr, dc)
            if count >= 5 and block < 2:
                return True
            if count == 4 and block == 0:
                return True
        return False

    def count_direction(self, row, col, dr, dc):
        count = 1
        block = 0
        r, c = row + dr, col + dc
        while 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and self.board[r][c] == self.board[row][col]:
            count += 1
            r += dr
            c += dc
        if not (0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE) or self.board[r][c] not in ["", self.board[row][col]]:
            block += 1
        r, c = row - dr, col - dc
        while 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and self.board[r][c] == self.board[row][col]:
            count += 1
            r -= dr
            c -= dc
        if not (0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE) or self.board[r][c] not in ["", self.board[row][col]]:
            block += 1
        return count, block

    def reset_game(self):
        self.board = [["" for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        self.canvas.delete("all")
        self.draw_board()
        self.current_player = "X"

    def ai_move(self):
        # Kiểm tra nếu người chơi sắp thắng → chặn
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                if self.board[r][c] == "":
                    self.board[r][c] = "X"
                    for dr, dc in [(0, 1), (1, 0), (1, 1), (1, -1)]:
                        cnt, blk = self.count_direction(r, c, dr, dc)
                        if (cnt == 4 and blk == 0) or (cnt >= 4 and blk == 1):
                            self.board[r][c] = ""
                            self.make_move(r, c)
                            self.check_game_end(r, c)
                            return
                    self.board[r][c] = ""

        # Nếu không, dùng minimax
        _, move = self.minimax(self.board, DEPTH, True, "O", "X")
        if move:
            self.make_move(*move)
            self.check_game_end(*move)

    def minimax(self, board, depth, maximizing, ai, human):
        if depth == 0:
            return self.evaluate(board, ai) - self.evaluate(board, human), None

        best_score = float('-inf') if maximizing else float('inf')
        best_move = None

        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                if board[r][c] == "":
                    board[r][c] = ai if maximizing else human
                    score, _ = self.minimax(board, depth - 1, not maximizing, ai, human)
                    board[r][c] = ""

                    if maximizing and score > best_score:
                        best_score = score
                        best_move = (r, c)
                    elif not maximizing and score < best_score:
                        best_score = score
                        best_move = (r, c)

        return best_score, best_move

    def evaluate(self, board, player):
        score = 0
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                if board[r][c] == player:
                    score += self.count_sequence(board, r, c, player)
        return score

    def count_sequence(self, board, r, c, player):
        total = 0
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
        for dr, dc in directions:
            count = 0
            i, j = r, c
            while 0 <= i < BOARD_SIZE and 0 <= j < BOARD_SIZE and board[i][j] == player:
                count += 1
                i += dr
                j += dc
            total += count ** 2
        return total

if __name__ == "__main__":
    root = tk.Tk()
    game = CaroGame(root)
    root.mainloop()
