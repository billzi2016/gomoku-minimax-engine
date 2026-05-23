from __future__ import annotations

from dataclasses import dataclass
from math import inf
import multiprocessing
import time

from src.gomoku_board import BLACK, WHITE, BoardState, EMPTY


@dataclass
class SearchResult:
    move: tuple[int, int] | None
    score: float
    elapsed_seconds: float


def choose_move(board: BoardState, depth: int, workers: int) -> SearchResult:
    started_at = time.perf_counter()
    moves = board.candidate_moves(limit=10)
    if not moves:
        return SearchResult(move=None, score=0.0, elapsed_seconds=time.perf_counter() - started_at)

    if len(moves) == 1:
        return SearchResult(move=moves[0], score=0.0, elapsed_seconds=time.perf_counter() - started_at)

    effective_workers = _resolve_workers(workers, len(moves))
    if effective_workers > 1 and depth > 1:
        context = multiprocessing.get_context("spawn")
        payloads = [(board, move, depth) for move in moves]
        with context.Pool(processes=effective_workers) as pool:
            results = pool.map(_score_root_move, payloads)
    else:
        results = [_score_root_move((board, move, depth)) for move in moves]

    best_move, best_score = max(results, key=lambda item: item[1])
    return SearchResult(
        move=best_move,
        score=best_score,
        elapsed_seconds=time.perf_counter() - started_at,
    )


def _resolve_workers(configured_workers: int, move_count: int) -> int:
    if configured_workers > 0:
        return min(configured_workers, move_count)
    cpu_count = multiprocessing.cpu_count()
    return max(1, min(cpu_count - 1, move_count))


def _score_root_move(payload: tuple[BoardState, tuple[int, int], int]) -> tuple[tuple[int, int], float]:
    board, move, depth = payload
    candidate = board.clone()
    candidate.apply_move(*move)
    if candidate.is_terminal():
        return move, inf
    score = -_negamax(candidate, depth - 1, -inf, inf)
    return move, score


def _negamax(board: BoardState, depth: int, alpha: float, beta: float) -> float:
    if depth <= 0 or board.is_terminal():
        return _evaluate_board(board, board.current_player)

    best_score = -inf
    for move in board.candidate_moves(limit=8):
        child = board.clone()
        child.apply_move(*move)
        score = -_negamax(child, depth - 1, -beta, -alpha)
        if score > best_score:
            best_score = score
        if best_score > alpha:
            alpha = best_score
        if alpha >= beta:
            break
    return best_score


def _evaluate_board(board: BoardState, perspective: int) -> float:
    if board.winner == perspective:
        return 1_000_000.0
    if board.winner == -perspective:
        return -1_000_000.0
    if board.is_draw():
        return 0.0
    return _score_player(board, perspective) - (_score_player(board, -perspective) * 1.05)


def _score_player(board: BoardState, player: int) -> float:
    total = 0.0
    for line in board.iter_lines():
        total += _score_line(line, player)
    return total


def _score_line(line: list[int], player: int) -> float:
    line_score = 0.0
    index = 0
    while index < len(line):
        if line[index] != player:
            index += 1
            continue

        end_index = index
        while end_index < len(line) and line[end_index] == player:
            end_index += 1

        length = end_index - index
        left_open = index - 1 >= 0 and line[index - 1] == EMPTY
        right_open = end_index < len(line) and line[end_index] == EMPTY
        open_ends = int(left_open) + int(right_open)
        line_score += _pattern_score(length, open_ends)
        index = end_index
    return line_score


def _pattern_score(length: int, open_ends: int) -> float:
    if length >= 5:
        return 200_000.0
    if length == 4:
        return 40_000.0 if open_ends == 2 else 8_000.0
    if length == 3:
        return 6_000.0 if open_ends == 2 else 800.0
    if length == 2:
        return 600.0 if open_ends == 2 else 120.0
    if length == 1:
        return 40.0 if open_ends == 2 else 8.0
    return 0.0
