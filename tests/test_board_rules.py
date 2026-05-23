from src.gomoku_board import BLACK, BoardState, WHITE


def test_apply_move_updates_board_and_turn() -> None:
    board = BoardState(5)
    board.apply_move(2, 2)

    assert board.grid[2][2] == BLACK
    assert board.move_count == 1
    assert board.last_move == (2, 2)
    assert board.current_player == WHITE


def test_horizontal_five_sets_winner() -> None:
    board = BoardState(5)
    for col in range(5):
        board.grid[0][col] = BLACK
    board.last_move = (0, 4)

    assert board.has_five_from(0, 4, BLACK) is True


def test_full_small_board_without_winner_is_draw() -> None:
    board = BoardState(4)
    pattern = [
        [BLACK, WHITE, BLACK, WHITE],
        [WHITE, BLACK, WHITE, BLACK],
        [BLACK, WHITE, BLACK, WHITE],
        [WHITE, BLACK, WHITE, BLACK],
    ]
    board.grid = pattern
    board.move_count = 16

    assert board.is_draw() is True
    assert board.result_label() == "平局"
