from __future__ import annotations

import argparse
from pathlib import Path

from src.file_layout import DEFAULT_BOARD_SIZE, DEFAULT_OUTPUT_DIR
from src.match_runner import RuntimeConfig, run_batch
from src.progress_reporter import normalize_runtime_options


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="运行 minimax 五子棋电脑对战，并导出逐步图片和结果日志。"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser(
        "run",
        help="执行一批自动对战，并输出 gameNN 目录、stepNNN.jpg 和 result.log。",
    )
    run_parser.add_argument("--games", type=int, default=1, help="要执行的对局数量，默认 1。")
    run_parser.add_argument(
        "--output-dir",
        default=DEFAULT_OUTPUT_DIR,
        help=f"输出根目录，默认 {DEFAULT_OUTPUT_DIR}。",
    )
    run_parser.add_argument(
        "--board-size",
        type=int,
        default=DEFAULT_BOARD_SIZE,
        help=f"棋盘尺寸，默认 {DEFAULT_BOARD_SIZE}。",
    )
    run_parser.add_argument(
        "--max-depth",
        type=int,
        default=2,
        help="minimax 搜索深度，默认 2。",
    )
    run_parser.add_argument(
        "--workers",
        type=int,
        default=0,
        help="多进程 worker 数量，0 表示自动选择。",
    )
    run_parser.add_argument(
        "--cell-size",
        type=int,
        default=48,
        help="导出图片中每个棋盘格的像素尺寸，默认 48。",
    )
    run_parser.add_argument(
        "--frame-delay",
        type=float,
        default=0.0,
        help="预览窗口每步停留秒数，默认 0。",
    )
    run_parser.add_argument(
        "--no-gui-preview",
        action="store_true",
        help="仅导出图片，不显示 pygame 实时预览窗口。",
    )
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    if args.command != "run":
        parser.error(f"不支持的命令: {args.command}")

    options = normalize_runtime_options(args)
    config = RuntimeConfig(
        games=options["games"],
        output_dir=Path(options["output_dir"]).expanduser(),
        board_size=options["board_size"],
        max_depth=options["max_depth"],
        workers=options["workers"],
        cell_size=options["cell_size"],
        frame_delay=options["frame_delay"],
        no_gui_preview=options["no_gui_preview"],
    )

    batch = run_batch(config)
    print(
        "\n批次完成:"
        f" 总局数={batch.completed_games},"
        f" 黑胜={batch.black_wins},"
        f" 白胜={batch.white_wins},"
        f" 平局={batch.draws},"
        f" 总耗时={batch.elapsed_seconds:.2f}s"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
