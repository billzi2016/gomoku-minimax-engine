# 数据模型: Minimax 五子棋电脑对战导出

## MatchBatch

表示一次运行中连续执行的多局电脑对战任务。

**Fields**:
- `batch_id`: 本次运行的标识
- `requested_games`: 计划执行的总局数
- `completed_games`: 已完成局数
- `black_wins`: 黑方累计胜局
- `white_wins`: 白方累计胜局
- `draws`: 平局累计局数
- `started_at`: 批次开始时间
- `ended_at`: 批次结束时间

**Relationships**:
- 包含多个 `GameMatch`

## GameMatch

表示一局完整五子棋电脑对战。

**Fields**:
- `game_index`: 从 1 开始的局编号
- `game_dir_name`: 目录名，如 `game01`
- `first_player`: 先手方
- `winner`: 黑方、白方或平局
- `total_moves`: 本局总步数
- `started_at`: 本局开始时间
- `ended_at`: 本局结束时间
- `elapsed_seconds`: 本局耗时

**Relationships**:
- 包含多个 `MoveRecord`
- 对应一个 `ExportSet`

**State transitions**:
- `pending -> running -> finished`

## BoardState

表示某一步前后棋盘上的当前状态。

**Fields**:
- `board_size`: 棋盘尺寸
- `grid`: 棋子分布
- `current_player`: 当前轮到谁落子
- `move_count`: 已落子数
- `last_move`: 最近一步位置
- `terminal_state`: 是否终局

**Relationships**:
- 被 `MoveRecord` 引用

## MoveRecord

表示一次实际落子及其导出结果。

**Fields**:
- `step_index`: 从 1 开始的步编号
- `player`: 当前落子方
- `position`: 落子坐标
- `evaluation_score`: 搜索评估分值
- `elapsed_seconds`: 该步决策耗时
- `frame_file_name`: 图片名，如 `step001.jpg`

**Relationships**:
- 属于一个 `GameMatch`
- 对应一个 `BoardState`

## ExportSet

表示某局对战生成的全部文件集合。

**Fields**:
- `game_dir_path`: 对局输出目录
- `frame_count`: 已导出图片数量
- `result_log_path`: `result.log` 路径
- `file_naming_pattern`: 固定为 `stepNNN.jpg`

**Validation rules**:
- `game_dir_name` 必须满足 `gameNN` 零填充格式
- `frame_file_name` 必须满足 `stepNNN.jpg` 零填充格式
- `frame_count` 必须等于 `GameMatch.total_moves`

## ProgressSnapshot

表示运行过程中的一次统计快照，用于终端进度展示。

**Fields**:
- `current_game_index`: 当前是第几局
- `current_step_index`: 当前局的第几步
- `batch_elapsed_seconds`: 批次累计耗时
- `game_elapsed_seconds`: 当前局耗时
- `black_win_rate`: 黑方胜率
- `white_win_rate`: 白方胜率
- `draw_rate`: 平局率
- `status_line`: 输出到终端的一行摘要

**Relationships**:
- 来自 `MatchBatch` 与当前 `GameMatch` 的聚合
