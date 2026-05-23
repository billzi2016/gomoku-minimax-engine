from pathlib import Path

from src.file_layout import ensure_clean_game_dir, format_elapsed, frame_path, game_dir_name, step_file_name


def test_game_and_step_naming_are_zero_padded() -> None:
    assert game_dir_name(1) == "game01"
    assert game_dir_name(12) == "game12"
    assert step_file_name(1) == "step001.jpg"
    assert step_file_name(42) == "step042.jpg"


def test_ensure_clean_game_dir_recreates_directory(tmp_path: Path) -> None:
    game_dir = ensure_clean_game_dir(tmp_path, 1)
    stale_file = game_dir / "stale.txt"
    stale_file.write_text("old", encoding="utf-8")

    recreated = ensure_clean_game_dir(tmp_path, 1)

    assert recreated == game_dir
    assert not stale_file.exists()
    assert frame_path(recreated, 2).name == "step002.jpg"


def test_format_elapsed_renders_hh_mm_ss() -> None:
    assert format_elapsed(0) == "00:00:00"
    assert format_elapsed(65) == "00:01:05"
    assert format_elapsed(3661) == "01:01:01"
