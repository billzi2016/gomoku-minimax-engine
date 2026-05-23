# gomoku-minimax-engine

一个基于 `Python`、`pygame` 和 `minimax` 的五子棋电脑对战项目。

当前功能：
- 两个电脑自动对战
- 每局输出到独立目录 `gameNN/`
- 每一步导出一张 `jpg`
- 每局生成 `result.log`
- 终端显示步数、耗时、黑白胜率和平局率

## 安装依赖

```bash
pip install -r requirements.txt
```

## 运行一局

```bash
python main.py run --games 1 --output-dir outputs --no-gui-preview
```

## 运行多局

```bash
python main.py run --games 3 --output-dir outputs --no-gui-preview
```

## 输出结构

```text
outputs/
├── game01/
│   ├── result.log
│   ├── step001.jpg
│   ├── step002.jpg
│   └── ...
├── game02/
│   ├── result.log
│   ├── step001.jpg
│   └── ...
└── ...
```

说明：
- 每次新运行都会自动扫描现有 `gameNN/`
- 如果已经有 `game01/`，下一次会从 `game02/` 开始
- 不会覆盖已有对局结果

## 图片文字说明

为了避免 `pygame` 默认字体把中文渲染成方块，导出的图片内文字统一使用英文：
- `game01`
- `step001`
- `Black move`
- `White move`

终端输出、日志文件和项目文档仍保留中文。

## 运行测试

```bash
python3 -m pytest
```

当前测试覆盖：
- 棋盘规则和终局判断
- `minimax` 基本选点
- 输出目录和命名规则
- 进度输出
- 逐步图片导出
- `result.log` 内容生成
