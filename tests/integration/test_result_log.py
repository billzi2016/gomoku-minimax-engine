from pathlib import Path

from src.match_runner import RuntimeConfig, run_batch


def test_run_batch_writes_result_log_with_summary(tmp_path: Path) -> None:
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

    result_log = tmp_path / "game01" / "result.log"
    content = result_log.read_text(encoding="utf-8")

    assert result_log.exists()
    assert "局编号: game01" in content
    assert "总步数:" in content
    assert "终局结果:" in content
    assert "黑方胜率:" in content
    assert batch.games[0].winner_label in content
