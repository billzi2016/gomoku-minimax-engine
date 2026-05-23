Codex配合GitHub speckit很垃圾 一定要盯住了 不然管不住 就写出来一堆垃圾 这也是codex他没有claude code那种强制需要你同意git diff的设计问题(这个主要给原型工程师使用 可以说 并不好用)

另外当前文件目录中包含了spec 我认为 spec也是project的一部分,所以也弄上来了,但是实际提交工程的时候 不应该这么做

# Speckit 使用心得

本文记录一次从安装 `specify-cli` 到在 `Codex` 中实际使用 `Speckit` 的完整过程，并结合当前目录的实践结果，说明常见命令形式和容易踩坑的地方。

## 1. 安装 Specify CLI

先安装 `uv`，然后安装指定版本的 `specify-cli`：

```bash
uv tool install specify-cli --from git+https://github.com/github/spec-kit.git@v0.8.13
```

如果后续要换版本，把 `v0.8.13` 替换成目标版本即可。

## 2. 初始化项目

官方示例初始化方式：

```bash
specify init my-project --integration copilot
cd my-project
```

如果是直接参考当前目录，可以理解为这里已经是一个初始化后的 `spec-kit` 项目，关键目录包括：

```text
.agents/skills/
.specify/
AGENTS.md
```

其中：

- `.agents/skills/` 放的是 `Codex` 可用的 skills
- `.specify/` 放的是 `Speckit` 的模板、工作流、集成配置和宪章
- `AGENTS.md` 约束当前代理的行为方式

## 3. 进入项目目录后启动 Codex

进入项目根目录后启动 `Codex`。这一步之后，重点不是继续手动调用 `specify-cli`，而是通过代理命令触发 `Speckit` 的各个阶段。

这里最容易混淆的是命令格式。

大多数资料会写成 slash command：

```text
/speckit.constitution
/speckit.specify
/speckit.plan
/speckit.tasks
/speckit.implement
```

但在 `Codex CLI` 的 skills 模式下，正确格式通常不是 `/speckit.xxx`，而是：

```text
$speckit-constitution
$speckit-specify
$speckit-plan
$speckit-tasks
$speckit-implement
```

这次在当前目录里的排查结论也是这个：

- 当前项目安装的是 `codex` integration
- `Codex` 这套集成把 `Speckit` 暴露为 skills
- 因此更应该使用 `$speckit-xxx`
- 不要默认认为一定存在 `/speckit` 或 `/speckit.constitution`

## 4. 先建立项目原则

如果在支持 slash command 的环境里，常见写法会是：

```text
/speckit.constitution Create principles focused on code quality, testing standards, user experience consistency, and performance requirements
```

但在 `Codex` 里，应改写为：

```text
$speckit-constitution
建立项目原则，重点约束代码质量、测试标准、一致的交互体验和性能要求
```

如果希望一次把规则说清楚，可以继续补充具体要求，例如：

```text
$speckit-constitution
建立项目原则：
1. 必须遵循 DRY，避免重复实现
2. 命名要整洁、统一、易读
3. 目录和模块不要嵌套太深
4. 主入口文件命名为 main.py
5. 任何操作前都先找我确认
```

本目录这次实际落地的宪章内容就是按这一思路整理出来的。

## 5. 创建需求规格

官方示例：

```text
/speckit.specify Build an application that can help me organize my photos in separate photo albums. Albums are grouped by date and can be re-organized by dragging and dropping on the main page. Albums are never in other nested albums. Within each album, photos are previewed in a tile-like interface.
```

在 `Codex` 里建议改写为：

```text
$speckit-specify
做一个照片整理应用。照片放在不同相册里，相册按日期分组，可以在主页拖拽重排。相册不会再嵌套相册。每个相册里的照片用平铺预览展示。
```

这一阶段重点是说清楚“要做什么”和“为什么做”，不要急着先讲技术栈。

## 6. 生成技术实现方案

官方示例：

```text
/speckit.plan The application uses Vite with minimal number of libraries. Use vanilla HTML, CSS, and JavaScript as much as possible. Images are not uploaded anywhere and metadata is stored in a local SQLite database.
```

在 `Codex` 里建议改写为：

```text
$speckit-plan
应用使用 Vite，并尽量减少依赖。尽可能使用原生 HTML、CSS 和 JavaScript。图片不上传，元数据保存在本地 SQLite 数据库。
```

这一阶段才开始明确技术栈、结构和约束。

## 7. 拆分任务

官方示例：

```text
/speckit.tasks
```

在 `Codex` 里对应：

```text
$speckit-tasks
```

它会基于前面的 `spec` 和 `plan` 生成可执行任务列表。

## 8. 执行实现

官方示例：

```text
/speckit.implement
```

在 `Codex` 里对应：

```text
$speckit-implement
```

它会按任务清单推进实现。

## 9. 这次实践里确认下来的几点

- `Speckit` 的核心流程是：`constitution -> specify -> plan -> tasks -> implement`
- 不同宿主环境的命令形式可能不同，不能只看文档截图
- 在 `Codex` skills 模式里，优先尝试 `$speckit-xxx`
- 如果项目里已经有 `.agents/skills/speckit-*.md`，通常说明 `Codex` 侧是按 skill 方式集成的
- 先定义宪章很重要，后面的 `spec / plan / tasks` 都会受到它影响

## 10. 当前目录这次实际做了什么

这次在当前目录里，先确认了两件事：

1. `constitution` 能力是存在的
2. 当前环境下更合适的触发形式是 `$speckit-constitution`

随后又把项目原则正式写入了宪章，核心内容包括：

- 任何操作必须先确认
- 严格遵循 `DRY`
- 命名整洁统一
- 结构保持扁平，避免过深嵌套
- 主入口文件固定为 `main.py`

这些原则已经写入当前项目的宪章文件：

```text
.specify/memory/constitution.md
```

## 11. 最后一个实用判断

如果你看到文档里写的是：

```text
/speckit.constitution
```

不要立刻照抄。先判断当前环境到底是哪一种：

- 如果宿主支持 slash command，用 `/speckit.xxx`
- 如果是 `Codex CLI` 的 skills 模式，优先用 `$speckit-xxx`

在当前项目里，应优先记住这一组：

```text
$speckit-constitution
$speckit-specify
$speckit-plan
$speckit-tasks
$speckit-implement
```
