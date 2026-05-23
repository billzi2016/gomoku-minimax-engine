from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable

EMPTY = 0
BLACK = 1
WHITE = -1
DIRECTIONS = ((1, 0), (0, 1), (1, 1), (1, -1))


def player_label(player: int) -> str:
    if player == BLACK:
        return "黑方"
    if player == WHITE:
        return "白方"
    return "平局"


@dataclass
class BoardState:
    board_size: int
    grid: list[list[int]] = field(init=False)
    current_player: int = BLACK
    move_count: int = 0
    last_move: tuple[int, int] | None = None
    winner: int = EMPTY

    def __post_init__(self) -> None:
        self.grid = [[EMPTY for _ in range(self.board_size)] for _ in range(self.board_size)]

    def clone(self) -> "BoardState":
        copied = BoardState(self.board_size)
        copied.grid = [row[:] for row in self.grid]
        copied.current_player = self.current_player
        copied.move_count = self.move_count
        copied.last_move = self.last_move
        copied.winner = self.winner
        return copied

    def is_in_bounds(self, row: int, col: int) -> bool:
        return 0 <= row < self.board_size and 0 <= col < self.board_size

    def is_legal_move(self, row: int, col: int) -> bool:
        return self.is_in_bounds(row, col) and self.grid[row][col] == EMPTY and not self.is_terminal()

    def legal_moves(self) -> list[tuple[int, int]]:
        return [
            (row, col)
            for row in range(self.board_size)
            for col in range(self.board_size)
            if self.grid[row][col] == EMPTY
        ]

    def occupied_positions(self) -> list[tuple[int, int]]:
        return [
            (row, col)
            for row in range(self.board_size)
            for col in range(self.board_size)
            if self.grid[row][col] != EMPTY
        ]

    def apply_move(self, row: int, col: int) -> None:
        if not self.is_legal_move(row, col):
            raise ValueError(f"非法落子: ({row}, {col})")

        self.grid[row][col] = self.current_player
        self.move_count += 1
        self.last_move = (row, col)

        if self.has_five_from(row, col, self.current_player):
            self.winner = self.current_player
            return

        if self.move_count == self.board_size * self.board_size:
            self.winner = EMPTY
            return

        self.current_player *= -1

    def has_five_from(self, row: int, col: int, player: int) -> bool:
        for delta_row, delta_col in DIRECTIONS:
            count = 1
            count += self._count_direction(row, col, delta_row, delta_col, player)
            count += self._count_direction(row, col, -delta_row, -delta_col, player)
            if count >= 5:
                return True
        return False

    def is_terminal(self) -> bool:
        return self.winner != EMPTY or self.move_count == self.board_size * self.board_size

    def is_draw(self) -> bool:
        return self.winner == EMPTY and self.move_count == self.board_size * self.board_size

    def result_label(self) -> str:
        if self.winner != EMPTY:
            return player_label(self.winner)
        if self.is_draw():
            return "平局"
        return "进行中"

    def candidate_moves(self, radius: int = 2, limit: int = 12) -> list[tuple[int, int]]:
        occupied = self.occupied_positions()
        if not occupied:
            center = self.board_size // 2
            return [(center, center)]

        candidates: set[tuple[int, int]] = set()
        for row, col in occupied:
            for next_row in range(row - radius, row + radius + 1):
                for next_col in range(col - radius, col + radius + 1):
                    if self.is_in_bounds(next_row, next_col) and self.grid[next_row][next_col] == EMPTY:
                        candidates.add((next_row, next_col))

        center = self.board_size // 2

        def sort_key(move: tuple[int, int]) -> tuple[int, int]:
            row, col = move
            neighbor_score = sum(
                1
                for near_row in range(max(0, row - 1), min(self.board_size, row + 2))
                for near_col in range(max(0, col - 1), min(self.board_size, col + 2))
                if self.grid[near_row][near_col] != EMPTY
            )
            center_bias = abs(row - center) + abs(col - center)
            return (-neighbor_score, center_bias)

        ordered = sorted(candidates, key=sort_key)
        return ordered[:limit]

    def iter_lines(self) -> Iterable[list[int]]:
        for row in self.grid:
            yield row

        for col in range(self.board_size):
            yield [self.grid[row][col] for row in range(self.board_size)]

        for offset in range(-(self.board_size - 1), self.board_size):
            diagonal = []
            anti_diagonal = []
            for row in range(self.board_size):
                col = row + offset
                anti_col = self.board_size - 1 - row - offset
                if 0 <= col < self.board_size:
                    diagonal.append(self.grid[row][col])
                if 0 <= anti_col < self.board_size:
                    anti_diagonal.append(self.grid[row][anti_col])
            if diagonal:
                yield diagonal
            if anti_diagonal:
                yield anti_diagonal

    def _count_direction(self, row: int, col: int, delta_row: int, delta_col: int, player: int) -> int:
        count = 0
        next_row = row + delta_row
        next_col = col + delta_col
        while self.is_in_bounds(next_row, next_col) and self.grid[next_row][next_col] == player:
            count += 1
            next_row += delta_row
            next_col += delta_col
        return count
