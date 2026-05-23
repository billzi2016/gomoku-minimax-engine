# Quickstart: Minimax 五子棋电脑对战导出

## 1. 安装依赖

在用户确认后安装运行依赖：

```bash
pip install pygame tqdm pytest
```

如果后续决定不直接依赖 `tqdm`，可改为项目内置的等价进度输出模块。

## 2. 运行单局对战

```bash
python main.py run --games 1 --output-dir outputs
```

预期结果：
- 生成 `outputs/game01/`
- 在该目录下生成 `step001.jpg`、`step002.jpg` ...
- 同目录生成 `result.log`
- 终端显示当前步数、已耗时和胜率摘要

## 3. 运行多局对战

```bash
python main.py run --games 10 --output-dir outputs
```

预期结果：
- 生成 `outputs/game01/` 到 `outputs/game10/`
- 每局都包含完整逐步图片和 `result.log`
- 终端持续显示总体进度、当前局步数、总耗时、黑白胜率和平局率

## 4. 验证输出结构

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

## 5. 验证重点

- 每局目录编号必须连续且零填充
- 每局内图片编号必须从 `step001.jpg` 开始连续增长
- `result.log` 必须记录本局结果、总步数和耗时
- 最后一张图片必须与 `result.log` 中的终局结果一致
