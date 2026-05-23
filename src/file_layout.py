from __future__ import annotations

from pathlib import Path
import shutil
import re

DEFAULT_BOARD_SIZE = 15
DEFAULT_OUTPUT_DIR = "outputs"
GAME_NAME_WIDTH = 2
STEP_NAME_WIDTH = 3
DEFAULT_CELL_SIZE = 48
BOARD_MARGIN = 36


def game_dir_name(game_index: int) -> str:
    return f"game{game_index:0{GAME_NAME_WIDTH}d}"


def step_file_name(step_index: int) -> str:
    return f"step{step_index:0{STEP_NAME_WIDTH}d}.jpg"


def ensure_output_root(output_root: Path) -> Path:
    output_root.mkdir(parents=True, exist_ok=True)
    return output_root


def next_game_index(output_root: Path) -> int:
    ensure_output_root(output_root)
    max_index = 0
    pattern = re.compile(r"^game(\d+)$")
    for entry in output_root.iterdir():
        if not entry.is_dir():
            continue
        match = pattern.match(entry.name)
        if not match:
            continue
        max_index = max(max_index, int(match.group(1)))
    return max_index + 1


def ensure_clean_game_dir(output_root: Path, game_index: int) -> Path:
    ensure_output_root(output_root)
    game_dir = output_root / game_dir_name(game_index)
    if game_dir.exists():
        shutil.rmtree(game_dir)
    game_dir.mkdir(parents=True, exist_ok=True)
    return game_dir


def frame_path(game_dir: Path, step_index: int) -> Path:
    return game_dir / step_file_name(step_index)


def result_log_path(game_dir: Path) -> Path:
    return game_dir / "result.log"


def format_elapsed(seconds: float) -> str:
    total_seconds = max(int(seconds), 0)
    hours, remainder = divmod(total_seconds, 3600)
    minutes, secs = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


def write_result_log(game_dir: Path, game: object, batch: object) -> None:
    lines = [
        f"局编号: {getattr(game, 'game_dir_name')}",
        f"开始时间: {getattr(game, 'started_at_iso')}",
        f"结束时间: {getattr(game, 'ended_at_iso')}",
        f"总耗时: {getattr(game, 'elapsed_seconds'):.2f}s",
        f"总步数: {getattr(game, 'total_moves')}",
        f"先手方: {getattr(game, 'first_player_label')}",
        f"终局结果: {getattr(game, 'winner_label')}",
        f"黑方胜率: {getattr(batch, 'black_win_rate'):.1%}",
        f"白方胜率: {getattr(batch, 'white_win_rate'):.1%}",
        f"平局率: {getattr(batch, 'draw_rate'):.1%}",
    ]
    result_log_path(game_dir).write_text("\n".join(lines) + "\n", encoding="utf-8")
