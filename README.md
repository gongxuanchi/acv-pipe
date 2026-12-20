# acv-pipe

**Architecture（架构）→ Constraint（约束）→ Verification（验证）**

一个面向 AI 编程助手的轻量开源 skill：先从需求抽象出核心架构，再写出防止走捷径的行为约束，最后通过独立、可复现的观察验收结果。

它来自三条开发经验：局部功能能跑，不代表架构一致；实现简单，不代表满足约束；模型自检通过，不代表业务结果正确。

## 30 秒理解

例如你想做“把 CSV 库存汇总成 JSON”：

| 阶段 | AI 助手会做什么 |
| --- | --- |
| A 架构 | 提炼 CSV 读取、校验、汇总、输出的职责与接口，先打通一条完整路径 |
| C 约束 | 明确重复商品要累加；非法数量必须失败；失败不能覆盖已有结果 |
| V 验证 | 独立进程运行程序，读取真实输出，对照事先算好的答案；故意写错结果时，验证必须能发现 |

正常开发时，它会继续生成业务代码与验证代码，并执行检查。默认只维护一份 `docs/acv.md`，复用项目原有测试工具。skill 本身是指导 Agent 工作的文件，不是后台服务，也不需要部署。

## 安装

下载或克隆本仓库，在包含 `SKILL.md` 的目录内执行以下命令。示例安装路径为 `~/.agents/skills/acv-pipe`；如助手要求其他目录，请按其约定调整。目标已存在时，先比较现有内容再更新。

Windows PowerShell：

```powershell
$skillTarget = Join-Path $HOME '.agents\skills\acv-pipe'
if (Test-Path -LiteralPath $skillTarget) { throw '目标已存在，请先比较已有版本。' }
New-Item -ItemType Directory -Path $skillTarget -Force | Out-Null
Copy-Item -LiteralPath 'SKILL.md','LICENSE','README.md','agents','assets','examples' -Destination $skillTarget -Recurse
```

macOS / Linux：

```sh
mkdir -p "$HOME/.agents/skills"
if [ -e "$HOME/.agents/skills/acv-pipe" ]; then
  echo '目标已存在，请先比较已有版本。'
else
  mkdir -p "$HOME/.agents/skills/acv-pipe"
  cp -R SKILL.md LICENSE README.md agents assets examples "$HOME/.agents/skills/acv-pipe/"
fi
```

重新开启 Agent 会话后使用。Cindy 中可显式使用 `/acv-pipe`；支持 `$skill-name` 的助手中可用 `$acv-pipe`。其他支持 `SKILL.md` 的助手可按各自约定放置该文件夹，或直接让助手读取它。调用方式和发现目录由宿主决定。

## 直接这样说

```text
使用 acv-pipe，给当前项目增加 CSV 库存汇总功能：
输入 name,quantity 两列，同名商品累加，输出 JSON。
非法数量要报错，失败时保留已有输出。请直接实现并验证，保持简单。
```

已有项目也能用：

```text
使用 acv-pipe，修复任务完成状态在重启后丢失的问题。
请保留现有架构，补上关键约束和独立的持久化验证。
```

只需要设计时说“只做 ACV 设计，暂不写业务代码”。常规细节由助手选简单默认值；真正影响业务含义的未知项才需要你补充。

## 你会拿到什么

- 业务实现和简短的架构 / 约束记录。
- 可执行验证：从公开入口触发功能，从输出文件、数据库或其他结果位置观察。
- 本次运行的证据：输入、预期、实际结果、命令、代码版本和原始产物。
- 清楚的结论：**PASS 通过 / FAIL 失败 / BLOCKED 未验证**。缺少必要环境时标为未验证。

“独立”指验收依据独立于业务实现：验证不调用实现中的汇总函数来算期望值。它可以由同一个助手编写，不要求多 Agent。

验证应包含故意做错的反例，检查验证程序是否能识别错误。验证结论仅覆盖实际检查的场景；这里的 `proof` 是验收证据，不是形式化证明。

## 跑一次入门例子

只有这个例子需要 Python 3.9+，仅使用标准库。skill 自身没有运行时依赖，也不限定你的项目语言。

在本目录执行：

```sh
python examples/csv-report/verify.py
```

每次运行会新建 `artifacts/acv/run-.../`，保存输入、实际输出、原始命令结果和 `evidence.json`。终端打印状态和证据路径；退出码分别是 0（通过）、1（失败）、2（未验证）。全部测试使用隔离目录。

程序会执行正常汇总、空数据、非法数量和错误表头的检查；还会运行一个“退出码为 0、但结果错误”的替身，确认验证器能拒绝它。你也可以检查自己的兼容实现：

```sh
python examples/csv-report/verify.py --app path/to/your_report.py
```

该实现需支持 `python your_report.py INPUT.csv OUTPUT.json`，遵循 [示例契约与验证计划](examples/csv-report/acv.md)。这个验证器只用于 CSV 示例，实际项目应由助手根据自己的需求生成验证。

## 文件

```text
acv-pipe/
├── SKILL.md                     AI 助手的核心工作流程
├── agents/openai.yaml           可选的宿主展示信息
├── assets/acv-plan.md           一页 ACV 记录模板
├── examples/csv-report/
│   ├── acv.md                   示例契约与验证计划
│   ├── report.py                示例业务实现
│   └── verify.py                不导入业务逻辑的验收程序
├── README.md                    使用说明
└── LICENSE                      MIT 许可证
```

欢迎通过 Issue 或 PR 提供具体案例：哪条需求被错误实现、现有验证为什么没发现、怎样观察真实结果。

源码和文档采用 [MIT License](LICENSE)。
