from src.gomoku_board import BLACK, BoardState, WHITE
from src.minimax_engine import choose_move


def test_choose_move_prefers_immediate_winning_move() -> None:
    board = BoardState(6)
    board.current_player = BLACK
    for col in range(1, 5):
        board.grid[2][col] = BLACK
    board.move_count = 4

    result = choose_move(board, depth=1, workers=1)

    assert result.move in {(2, 0), (2, 5)}
    assert result.elapsed_seconds >= 0


def test_choose_move_returns_center_on_empty_board() -> None:
    board = BoardState(7)

    result = choose_move(board, depth=1, workers=1)

    assert result.move == (3, 3)
