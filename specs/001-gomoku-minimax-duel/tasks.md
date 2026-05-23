# 任务清单: Minimax 五子棋电脑对战导出

**输入**: 来自 `/specs/001-gomoku-minimax-duel/` 的设计文档

**前置文档**: `plan.md`（必需）、`spec.md`（必需，用于用户故事）、`research.md`、`data-model.md`、`contracts/`

**测试说明**: 本次任务清单不预置测试实现任务，因为规格没有明确要求 TDD 或先写测试；后续如需测试优先策略，可在实现前补充独立测试任务。

**组织方式**: 按用户故事分组，确保每个故事都可以独立实现和独立验证。

## 格式: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- 描述中必须包含明确文件路径
- 任何涉及命令执行、依赖安装、图片生成验证或 Git 操作的任务，执行前仍需用户明确确认

## 路径约定

- 主入口文件：`main.py`
- 默认源代码目录：`src/`
- 默认测试目录：`tests/`
- 对局输出目录：`<output-dir>/gameNN/stepNNN.jpg` 与 `<output-dir>/gameNN/result.log`

## 第一阶段：初始化（共享基础设施）

**目的**: 建立项目基础目录、入口骨架和依赖声明

- [X] T001 在 main.py 中创建根入口流程
- [X] T002 在 requirements.txt 中创建基于 pygame 的 CLI 依赖清单
- [X] T003 [P] 在 src/file_layout.py 中创建棋盘常量和共享默认值
- [X] T004 [P] 在 src/progress_reporter.py 中创建 run 命令的 CLI 参数解析骨架

---

## 第二阶段：基础能力（阻塞前置条件）

**目的**: 建立所有用户故事都依赖的核心规则、搜索和文件布局能力

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T005 在 src/gomoku_board.py 中实现棋盘状态模型和合法落子规则
- [X] T006 在 src/gomoku_board.py 中实现终局检测和胜负判断
- [X] T007 在 src/file_layout.py 中实现稳定的对局目录和步骤图片命名规则
- [X] T008 在 src/minimax_engine.py 中实现顶层 minimax 评分接口
- [X] T009 在 src/minimax_engine.py 中实现候选走法的多进程并行评估协调
- [X] T010 在 src/progress_reporter.py 中实现批次进度快照格式化
- [X] T011 在 main.py 中接入共享运行配置和流程分发

**检查点**: 基础能力完成后，用户故事实现才能开始，并且可以并行推进

---

## 第三阶段：用户故事 1 - 自动完成一局对战（Priority: P1）🎯 MVP

**目标**: 让两方电脑自动完成一局合法五子棋对战，并稳定输出终局结果

**独立验证**: 触发一局新对战后，程序无需人工输入即可持续落子直到终局，并返回明确的胜负或平局结果。

### 用户故事 1 的实现任务

- [X] T012 [P] [US1] 在 src/match_runner.py 中创建批次、对局和落子记录的数据结构
- [X] T013 [US1] 在 src/match_runner.py 中实现轮流落子的对局主循环
- [X] T014 [US1] 在 src/match_runner.py 中将 minimax 选点接入对局主循环
- [X] T015 [US1] 在 src/match_runner.py 中实现终局收尾和结果摘要对象构建
- [X] T016 [US1] 在 main.py 中接通 run 命令，通过 src/match_runner.py 执行单局自动对战

**检查点**: 用户故事 1 完成后，应能运行一局完整电脑对战，并在内存中得到最终结果

---

## 第四阶段：用户故事 2 - 导出逐步棋盘图片（Priority: P2）

**目标**: 为每局对战生成 `gameNN/stepNNN.jpg` 图片序列和局级输出目录

**独立验证**: 完成一局对战后，输出目录中应生成 `game01/`，并包含从 `step001.jpg` 开始连续命名的逐步图片。

### 用户故事 2 的实现任务

- [X] T017 [P] [US2] 在 src/render_frames.py 中实现带风格化棋盘和棋子绘制的 pygame 渲染器
- [X] T018 [US2] 在 src/render_frames.py 中实现逐步导出 jpg 图片
- [X] T019 [US2] 在 src/file_layout.py 中实现按局创建输出目录和清理策略
- [X] T020 [US2] 在 src/match_runner.py 中把逐步图片导出接入对局主循环
- [X] T021 [US2] 在 main.py 中加入输出目录参数，并传递给 src/match_runner.py

**检查点**: 用户故事 2 完成后，应能为一局已结束的对战导出完整的逐步图片序列

---

## 第五阶段：用户故事 3 - 回看最终结果（Priority: P3）

**目标**: 输出终局摘要、批次统计和每局 `result.log`，便于回看结果

**独立验证**: 对局完成后，`result.log` 必须记录该局结果、总步数、耗时和批次胜率摘要，最后一张图片与终局状态一致。

### 用户故事 3 的实现任务

- [X] T022 [P] [US3] 在 src/file_layout.py 中实现按局结果摘要写入 `result.log`
- [X] T023 [P] [US3] 在 src/progress_reporter.py 中实现类似 tqdm 的终端状态输出，展示步数、耗时和胜率
- [X] T024 [US3] 在 src/match_runner.py 中接入批次级别的胜率统计汇总
- [X] T025 [US3] 在 src/match_runner.py 中于每局结束后写出 `result.log`
- [X] T026 [US3] 在 main.py 中支持多局运行，并通过 src/progress_reporter.py 持续输出进度

**检查点**: 用户故事 1、2、3 完成后，应能实现自动对战、逐步导图和可回看结果日志

---

## 第六阶段：打磨与横切关注点

**目的**: 收敛体验、文档和实现细节

- [X] T027 [P] 在 src/render_frames.py 中完善 pygame 视觉细节和最后一步高亮
- [X] T028 [P] 在 main.py 中完善 CLI 帮助信息和运行时报错提示
- [X] T029 在 specs/001-gomoku-minimax-duel/quickstart.md 中核对记录的运行流程和输出结构
- [X] T030 检查 src/gomoku_board.py、src/minimax_engine.py 和 src/match_runner.py 之间的 DRY 收敛机会

---

## 第七阶段：测试与验证

**目的**: 补齐关键单元测试和集成测试，并确认导出结果真实可用

- [X] T031 [P] 在 tests/test_board_rules.py 中补充棋盘规则与终局判定测试
- [X] T032 [P] 在 tests/test_minimax_engine.py 中补充 minimax 选点测试
- [X] T033 [P] 在 tests/test_file_layout.py 中补充目录与命名规则测试
- [X] T034 [P] 在 tests/unit/test_progress_reporter.py 中补充进度输出测试
- [X] T035 在 tests/integration/test_match_export.py 中补充逐步图片导出集成测试
- [X] T036 在 tests/integration/test_result_log.py 中补充结果日志集成测试

---

## 依赖与执行顺序

### 阶段依赖

- **初始化（第一阶段）**: 无依赖，可立即开始
- **基础能力（第二阶段）**: 依赖初始化完成，并阻塞所有用户故事
- **用户故事 1（第三阶段）**: 依赖基础能力完成
- **用户故事 2（第四阶段）**: 依赖用户故事 1，因为图片导出需要先有可运行的自动对战主循环
- **用户故事 3（第五阶段）**: 依赖用户故事 1 和 2，因为结果日志和批次统计依赖已完成的对局与导出结果
- **打磨阶段（第六阶段）**: 依赖所有目标用户故事完成

### 用户故事依赖

- **用户故事 1（P1）**: 第一个具备独立价值的增量，也是推荐的 MVP 范围
- **用户故事 2（P2）**: 建立在已完成的自动对战执行之上，重点解决图片导出
- **用户故事 3（P3）**: 建立在已完成的对战和导出之上，重点提供结果回看与统计
- **测试与验证（第七阶段）**: 建立在全部实现完成之后，用于确认规则、导出和日志都可实际运行

### 每个用户故事内部顺序

- Shared models and rules before orchestration
- Match orchestration before frame export hooks
- Frame export before result log completion
- Batch progress reporting after single-game flow is stable
- 所有命令、依赖安装、运行验证和 Git 操作在执行前仍需用户明确确认

### 可并行机会

- T003 and T004 can run in parallel
- T017 and T019 can run in parallel after foundational work
- T022 and T023 can run in parallel before final integration
- T027 and T028 can run in parallel during polish
- T031, T032, T033 and T034 can run in parallel

---

## 并行示例：用户故事 2

```text
Task: "Implement pygame board renderer with styled board and piece drawing in src/render_frames.py"
Task: "Implement per-game output directory creation and cleanup strategy in src/file_layout.py"
```

---

## 实施策略

### 先做 MVP（只做用户故事 1）

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational
3. Complete Phase 3: User Story 1
4. STOP and validate one autonomous match reaches a final result

### 增量交付

1. Complete Setup + Foundational
2. Add User Story 1 for autonomous play
3. Add User Story 2 for per-move image export
4. Add User Story 3 for result logs and progress statistics
5. Finish with visual and CLI polish

### 并行协作策略

1. One developer finalizes board rules and minimax foundations
2. Another can prepare renderer and file layout once foundations stabilize
3. A third can prepare progress reporting before final batch integration

---

## 备注

- 总任务数：30
- 测试任务数：6
- User Story 1 任务数：5
- User Story 2 任务数：5
- User Story 3 任务数：5
- Suggested MVP scope: Phase 1 + Phase 2 + Phase 3
- 所有任务均符合 `- [ ] Txxx [P?] [US?] 描述 + 文件路径` 格式
