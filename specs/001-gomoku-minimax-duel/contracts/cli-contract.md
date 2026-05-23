# CLI Contract: Minimax 五子棋电脑对战导出

## Command

```text
python main.py run [options]
```

## Required Behavior

- 启动指定局数的电脑对电脑五子棋对战
- 对每一局创建独立输出目录 `gameNN/`
- 对每一步输出 `stepNNN.jpg`
- 在每局目录中写入 `result.log`
- 在终端持续显示运行进度和累计统计

## Options

| Option | Type | Required | Description |
|--------|------|----------|-------------|
| `--games` | integer | No | 要执行的对局数量，默认 `1` |
| `--output-dir` | path | No | 输出根目录，默认 `outputs/` |
| `--board-size` | integer | No | 棋盘尺寸，默认使用项目标准尺寸 |
| `--max-depth` | integer | No | `minimax` 搜索深度 |
| `--workers` | integer | No | 多进程 worker 数量，默认使用可用 CPU 的合理值 |
| `--no-gui-preview` | flag | No | 只导出图片，不显示实时窗口 |

## Output Contract

### Standard Output

运行中应持续输出类似以下信息：

```text
game 03/10 | step 041 | elapsed 00:01:32 | black 33.3% | white 50.0% | draw 16.7%
```

### Filesystem Output

```text
<output-dir>/
└── gameNN/
    ├── result.log
    ├── step001.jpg
    ├── step002.jpg
    └── ...
```

### `result.log` Minimum Content

- 局编号
- 开始时间
- 结束时间
- 总耗时
- 总步数
- 先手方
- 终局结果
- 最终胜率摘要（基于当前批次进度）

## Failure Conditions

- 输出目录不可写时，命令必须失败并说明原因
- 图片导出失败时，命令必须标记当前局失败并输出明确信息
- 非法棋盘状态或无法选择合法落子时，命令必须停止当前局并记录错误
