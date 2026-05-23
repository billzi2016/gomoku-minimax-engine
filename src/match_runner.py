from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
import time

from src.file_layout import ensure_clean_game_dir, frame_path, game_dir_name, next_game_index, write_result_log
from src.gomoku_board import BLACK, BoardState, player_label
from src.minimax_engine import SearchResult, choose_move
from src.progress_reporter import ProgressReporter, ProgressSnapshot
from src.render_frames import BoardRenderer


@dataclass
class RuntimeConfig:
    games: int
    output_dir: Path
    board_size: int
    max_depth: int
    workers: int
    cell_size: int
    frame_delay: float
    no_gui_preview: bool


@dataclass
class MoveRecord:
    step_index: int
    player: int
    position: tuple[int, int]
    evaluation_score: float
    elapsed_seconds: float
    frame_file_name: str


@dataclass
class GameMatch:
    game_index: int
    game_dir: Path
    first_player: int = BLACK
    moves: list[MoveRecord] = field(default_factory=list)
    winner: int = 0
    started_at: datetime = field(default_factory=datetime.now)
    ended_at: datetime | None = None
    elapsed_seconds: float = 0.0

    @property
    def game_dir_name(self) -> str:
        return game_dir_name(self.game_index)

    @property
    def total_moves(self) -> int:
        return len(self.moves)

    @property
    def started_at_iso(self) -> str:
        return self.started_at.isoformat(timespec="seconds")

    @property
    def ended_at_iso(self) -> str:
        assert self.ended_at is not None
        return self.ended_at.isoformat(timespec="seconds")

    @property
    def first_player_label(self) -> str:
        return player_label(self.first_player)

    @property
    def winner_label(self) -> str:
        if self.winner == 0 and self.ended_at is not None:
            return "平局"
        return player_label(self.winner)


@dataclass
class MatchBatch:
    requested_games: int
    completed_games: int = 0
    black_wins: int = 0
    white_wins: int = 0
    draws: int = 0
    started_at: datetime = field(default_factory=datetime.now)
    ended_at: datetime | None = None
    games: list[GameMatch] = field(default_factory=list)
    elapsed_seconds: float = 0.0

    @property
    def black_win_rate(self) -> float:
        return self.black_wins / self.completed_games if self.completed_games else 0.0

    @property
    def white_win_rate(self) -> float:
        return self.white_wins / self.completed_games if self.completed_games else 0.0

    @property
    def draw_rate(self) -> float:
        return self.draws / self.completed_games if self.completed_games else 0.0


def run_batch(config: RuntimeConfig) -> MatchBatch:
    batch = MatchBatch(requested_games=config.games)
    reporter = ProgressReporter()
    renderer = BoardRenderer(
        board_size=config.board_size,
        cell_size=config.cell_size,
        preview=not config.no_gui_preview,
    )
    batch_started = time.perf_counter()
    first_game_index = next_game_index(config.output_dir)

    try:
        for offset in range(config.games):
            game_index = first_game_index + offset
            game = _run_single_game(config, batch, reporter, renderer, game_index, batch_started)
            batch.games.append(game)
            batch.completed_games += 1
            if game.winner == 1:
                batch.black_wins += 1
            elif game.winner == -1:
                batch.white_wins += 1
            else:
                batch.draws += 1
            write_result_log(game.game_dir, game, batch)
        return batch
    finally:
        batch.ended_at = datetime.now()
        batch.elapsed_seconds = time.perf_counter() - batch_started
        reporter.finish()
        renderer.close()


def _run_single_game(
    config: RuntimeConfig,
    batch: MatchBatch,
    reporter: ProgressReporter,
    renderer: BoardRenderer,
    game_index: int,
    batch_started: float,
) -> GameMatch:
    board = BoardState(config.board_size)
    game_dir = ensure_clean_game_dir(config.output_dir, game_index)
    game = GameMatch(game_index=game_index, game_dir=game_dir)
    started = time.perf_counter()

    while not board.is_terminal():
        player = board.current_player
        search_result = _choose_and_apply_move(board, config)
        if search_result.move is None:
            break

        move = MoveRecord(
            step_index=board.move_count,
            player=player,
            position=search_result.move,
            evaluation_score=search_result.score,
            elapsed_seconds=search_result.elapsed_seconds,
            frame_file_name=frame_path(game_dir, board.move_count).name,
        )
        game.moves.append(move)

        renderer.export_frame(
            board=board,
            target_path=frame_path(game_dir, board.move_count),
            game_label=game.game_dir_name,
            step_label=move.frame_file_name.replace(".jpg", ""),
            status_label=f"{_player_english(player)} move · score {move.evaluation_score:.1f}",
        )
        renderer.maybe_pause(config.frame_delay)

        snapshot = ProgressSnapshot(
            current_game_index=(game_index - batch.games[0].game_index + 1) if batch.games else 1,
            requested_games=config.games,
            current_step_index=board.move_count,
            batch_elapsed_seconds=time.perf_counter() - batch_started,
            black_win_rate=batch.black_win_rate,
            white_win_rate=batch.white_win_rate,
            draw_rate=batch.draw_rate,
        )
        reporter.update(snapshot)

    game.ended_at = datetime.now()
    game.elapsed_seconds = time.perf_counter() - started
    game.winner = board.winner
    return game


def _choose_and_apply_move(board: BoardState, config: RuntimeConfig) -> SearchResult:
    result = choose_move(board, depth=config.max_depth, workers=config.workers)
    if result.move is not None:
        board.apply_move(*result.move)
    return result


def _player_english(player: int) -> str:
    return "Black" if player == BLACK else "White"
