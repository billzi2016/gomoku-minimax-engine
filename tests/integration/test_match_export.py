from pathlib import Path

from src.match_runner import RuntimeConfig, run_batch


def test_run_batch_exports_sequential_jpg_frames(tmp_path: Path) -> None:
    config = RuntimeConfig(
        games=1,
        output_dir=tmp_path,
        board_size=5,
        max_depth=1,
        workers=1,
        cell_size=24,
        frame_delay=0.0,
        no_gui_preview=True,
    )

    batch = run_batch(config)

    game_dir = tmp_path / "game01"
    frames = sorted(game_dir.glob("step*.jpg"))

    assert batch.completed_games == 1
    assert game_dir.exists()
    assert len(frames) == batch.games[0].total_moves
    assert frames[0].name == "step001.jpg"
    assert frames[-1].name == f"step{batch.games[0].total_moves:03d}.jpg"
