try:
    import pygame
except Exception:
    print("pygame is required to run this script. Install with: pip install pygame")
    if __name__ == "__main__":
        raise SystemExit(1)
    else:
        pygame = None
import sys
import random

# Initialize pygame
pygame.init()

WIDTH, HEIGHT = 400, 400
LINE_COLOR = (0, 0, 0)
BG_COLOR = (255, 255, 255)
X_COLOR = (200, 0, 0)
O_COLOR = (0, 0, 200)
LINE_WIDTH = 6
CELL_SIZE = WIDTH // 3

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('Tic Tac Toe')
font = pygame.font.SysFont(None, 100)
small_font = pygame.font.SysFont(None, 40)

EMPTY = 0
PLAYER = 1
AI = 2

def draw_board(board):
    screen.fill(BG_COLOR)
    # Draw grid
    for i in range(1, 3):
        pygame.draw.line(screen, LINE_COLOR, (0, i * CELL_SIZE), (WIDTH, i * CELL_SIZE), LINE_WIDTH)
        pygame.draw.line(screen, LINE_COLOR, (i * CELL_SIZE, 0), (i * CELL_SIZE, HEIGHT), LINE_WIDTH)
    # Draw X and O
    for row in range(3):
        for col in range(3):
            x = col * CELL_SIZE + CELL_SIZE // 2
            y = row * CELL_SIZE + CELL_SIZE // 2
            if board[row][col] == PLAYER:
                text = font.render('X', True, X_COLOR)
                rect = text.get_rect(center=(x, y))
                screen.blit(text, rect)
            elif board[row][col] == AI:
                text = font.render('O', True, O_COLOR)
                rect = text.get_rect(center=(x, y))
                screen.blit(text, rect)

def check_winner(board):
    # Rows, columns, diagonals
    for i in range(3):
        if board[i][0] == board[i][1] == board[i][2] != EMPTY:
            return board[i][0]
        if board[0][i] == board[1][i] == board[2][i] != EMPTY:
            return board[0][i]
    if board[0][0] == board[1][1] == board[2][2] != EMPTY:
        return board[0][0]
    if board[0][2] == board[1][1] == board[2][0] != EMPTY:
        return board[0][2]
    return None

def board_full(board):
    return all(cell != EMPTY for row in board for cell in row)

def ai_move(board):
    # Simple AI: random empty cell
    empty = [(r, c) for r in range(3) for c in range(3) if board[r][c] == EMPTY]
    if empty:
        row, col = random.choice(empty)
        board[row][col] = AI

def main():
    board = [[EMPTY for _ in range(3)] for _ in range(3)]
    running = True
    player_turn = True
    winner = None
    while running:
        draw_board(board)
        if winner:
            if winner == PLAYER:
                msg = 'You Win!'
            elif winner == AI:
                msg = 'AI Wins!'
            else:
                msg = 'Empate!'
            text = small_font.render(msg, True, (0,0,0))
            rect = text.get_rect(center=(WIDTH//2, HEIGHT-30))
            screen.blit(text, rect)
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if winner:
                # Restart automatically after a short delay if draw
                if winner == 0:
                    pygame.time.wait(1200)
                    board = [[EMPTY for _ in range(3)] for _ in range(3)]
                    winner = None
                    player_turn = True
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                    board = [[EMPTY for _ in range(3)] for _ in range(3)]
                    winner = None
                    player_turn = True
            elif player_turn and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = event.pos
                row, col = my // CELL_SIZE, mx // CELL_SIZE
                if board[row][col] == EMPTY:
                    board[row][col] = PLAYER
                    winner = check_winner(board)
                    if not winner and not board_full(board):
                        player_turn = False
        if not player_turn and not winner:
            ai_move(board)
            winner = check_winner(board)
            player_turn = True
        if not winner and board_full(board):
            winner = 0  # Empate
            pygame.display.flip()
            pygame.time.wait(1200)
            board = [[EMPTY for _ in range(3)] for _ in range(3)]
            winner = None
            player_turn = True

if __name__ == '__main__':
    main()
