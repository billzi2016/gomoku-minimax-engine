from types import SimpleNamespace

from src.progress_reporter import ProgressReporter, ProgressSnapshot, normalize_runtime_options


def test_normalize_runtime_options_clamps_values() -> None:
    namespace = SimpleNamespace(
        games=0,
        board_size=3,
        max_depth=0,
        workers=-1,
        cell_size=10,
        frame_delay=-5,
        output_dir="outputs",
        no_gui_preview=True,
    )

    options = normalize_runtime_options(namespace)

    assert options["games"] == 1
    assert options["board_size"] == 5
    assert options["max_depth"] == 1
    assert options["workers"] == 0
    assert options["cell_size"] == 20
    assert options["frame_delay"] == 0.0


def test_progress_reporter_emits_status_line(capsys) -> None:
    reporter = ProgressReporter()
    snapshot = ProgressSnapshot(
        current_game_index=2,
        requested_games=5,
        current_step_index=7,
        batch_elapsed_seconds=12.0,
        black_win_rate=0.5,
        white_win_rate=0.25,
        draw_rate=0.25,
    )

    reporter.update(snapshot)
    reporter.finish()
    captured = capsys.readouterr().out

    assert "game 02/05" in captured
    assert "step 007" in captured
    assert "black 50.0%" in captured
    assert "总运行时长" in captured
