from __future__ import annotations

from dataclasses import dataclass
import sys
import time

from src.file_layout import format_elapsed


def normalize_runtime_options(namespace: object) -> dict[str, object]:
    games = max(1, int(getattr(namespace, "games")))
    board_size = max(5, int(getattr(namespace, "board_size")))
    max_depth = max(1, int(getattr(namespace, "max_depth")))
    workers = max(0, int(getattr(namespace, "workers")))
    cell_size = max(20, int(getattr(namespace, "cell_size")))
    frame_delay = max(0.0, float(getattr(namespace, "frame_delay")))
    output_dir = str(getattr(namespace, "output_dir"))
    no_gui_preview = bool(getattr(namespace, "no_gui_preview"))
    return {
        "games": games,
        "board_size": board_size,
        "max_depth": max_depth,
        "workers": workers,
        "cell_size": cell_size,
        "frame_delay": frame_delay,
        "output_dir": output_dir,
        "no_gui_preview": no_gui_preview,
    }


@dataclass
class ProgressSnapshot:
    current_game_index: int
    requested_games: int
    current_step_index: int
    batch_elapsed_seconds: float
    black_win_rate: float
    white_win_rate: float
    draw_rate: float


class ProgressReporter:
    def __init__(self) -> None:
        self._last_line_length = 0
        self._started_at = time.perf_counter()

    def update(self, snapshot: ProgressSnapshot) -> None:
        progress_fraction = snapshot.current_game_index / max(snapshot.requested_games, 1)
        bar_width = 18
        filled = min(bar_width, max(0, int(progress_fraction * bar_width)))
        bar = "#" * filled + "-" * (bar_width - filled)
        line = (
            f"\r[{bar}] "
            f"game {snapshot.current_game_index:02d}/{snapshot.requested_games:02d} | "
            f"step {snapshot.current_step_index:03d} | "
            f"elapsed {format_elapsed(snapshot.batch_elapsed_seconds)} | "
            f"black {snapshot.black_win_rate:.1%} | "
            f"white {snapshot.white_win_rate:.1%} | "
            f"draw {snapshot.draw_rate:.1%}"
        )
        padding = " " * max(0, self._last_line_length - len(line))
        sys.stdout.write(line + padding)
        sys.stdout.flush()
        self._last_line_length = len(line)

    def finish(self) -> None:
        total_elapsed = time.perf_counter() - self._started_at
        sys.stdout.write(f"\n总运行时长: {format_elapsed(total_elapsed)}\n")
        sys.stdout.flush()
