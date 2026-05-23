# Implementation Plan: Minimax 五子棋电脑对战导出

**Branch**: `001-gomoku-minimax-duel` | **Date**: 2026-05-22 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/001-gomoku-minimax-duel/spec.md`

## Summary

实现一个基于 `Python` 和 `pygame` 的五子棋电脑对电脑对战程序，以
`main.py` 作为统一入口。双方使用 `minimax` 驱动决策，并通过
`multiprocessing` 并行评估候选走法以提升搜索速度。每局对战输出到独立目录
`gameNN/`，目录中保存逐步棋盘图片 `step001.jpg`、`step002.jpg` 等，以及
`result.log` 记录对局结果、耗时、步数和统计信息。运行期间展示类似 `tqdm`
的进度视图，显示当前步数、累计耗时、局数进度和胜率摘要。界面风格采用
清晰可读且稍具表现力的棋盘渲染，而不是纯调试输出。

## Technical Context

**Language/Version**: Python 3.11

**Primary Dependencies**: `pygame` 用于棋盘渲染与图片输出，标准库
`multiprocessing` 用于候选走法并行评估，可选 `tqdm` 或等价文本进度组件用于运行进度展示

**Storage**: 本地文件系统；按局输出 `gameNN/` 目录、逐步 `jpg` 图片和 `result.log`

**Testing**: `pytest`，外加针对渲染输出和目录结构的集成验证

**Target Platform**: 本地桌面环境，优先 macOS / Linux 命令行运行，支持 `pygame` 离屏渲染

**Project Type**: 单项目 CLI/桌面渲染工具

**Performance Goals**: 单局自动对战过程中，每一步都能持续产出可见进度；在常见本地机器上，多进程搜索相较单进程具有明确加速收益

**Constraints**: 主入口固定为 `main.py`；结构保持扁平；核心规则与搜索逻辑必须单一来源；每局输出目录编号稳定；图片命名必须零填充连续

**Scale/Scope**: 先覆盖单次运行多局电脑对战与导出；同一批次内支持至少 10 局连续生成并累积胜率统计

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- `PASS`: 后续命令执行、依赖安装、测试运行和 Git 提交仍需要用户逐次确认；本次计划仅生成设计文档。
- `PASS`: 棋盘规则、终局判定、步骤编号、目录编号和 `minimax` 评估接口各自保持单一来源。
- `PASS`: 计划采用显式命名，如 `gomoku_board.py`、`minimax_engine.py`、`match_runner.py`、`render_frames.py`。
- `PASS`: 结构维持 `main.py + src/ + tests/` 的浅层布局，不引入额外嵌套目录。
- `PASS`: 所有运行方式最终都由 `main.py` 进入，并分发到对战执行和导出流程。

## Project Structure

### Documentation (this feature)

```text
specs/001-gomoku-minimax-duel/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── cli-contract.md
└── tasks.md
```

### Source Code (repository root)

```text
main.py
src/
├── gomoku_board.py
├── minimax_engine.py
├── match_runner.py
├── render_frames.py
├── progress_reporter.py
└── file_layout.py

tests/
├── test_board_rules.py
├── test_minimax_engine.py
├── test_file_layout.py
├── integration/
│   ├── test_match_export.py
│   └── test_result_log.py
└── unit/
    └── test_progress_reporter.py
```

**Structure Decision**: 采用单项目扁平结构。`main.py` 负责参数解析与流程分发；
`src/` 顶层模块按职责拆分为棋盘规则、搜索、对局调度、渲染、进度展示和输出布局。
没有增加子包嵌套，以便控制复杂度并符合宪章的整洁命名与浅层结构要求。

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| 多进程搜索 | `minimax` 在候选走法较多时搜索代价高，需要并行评估顶层分支 | 单进程实现更简单，但难以在连续多局导出时保持可接受速度 |
