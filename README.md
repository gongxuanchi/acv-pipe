<div align="center">

# acv-pipe

### 让 AI 编程有架构、有约束、有验收证据。

**Architecture → Constraint → Verification**

从需求出发，把核心设计、行为边界和独立验证连成一条开发管线。

**中文友好 · 轻量流程 · MIT 开源**

[开始使用](#开始使用) · [运行示例](#亲手试一次验证能否发现错误) · [阅读 Skill](SKILL.md)

</div>

---

## 你把需求交给 AI，然后呢？

功能很快写好了。但新增一种场景，需要改动好几个模块；点击“保存”显示成功，重启后数据却消失；测试全部通过，验收时才发现检查的只是文件是否存在。

**acv-pipe 把三个关键问题带进每一次开发：**

| 阶段 | 要回答的问题 | 留下的结果 |
| --- | --- | --- |
| **A · 架构** | 需求经过哪些模块，数据最终流向哪里？ | 最小完整路径、职责边界和接口 |
| **C · 约束** | 哪些做法看起来完成了功能，却违背了需求？ | 可检查的行为约束与验收预期 |
| **V · 验证** | 从哪里能观察到需求确实被实现？ | 可执行验证、本次运行的原始证据与结论 |

它是一个给 AI 编程助手使用的 **Skill**：安装后，助手按这套流程设计、实现和验收功能。无需部署服务，也不要求多 Agent；小功能可以只有一个业务文件和一份简短记录。

## 一个需求，走完整条管线

> “把 CSV 库存汇总成 JSON，同名商品累加。非法数量要报错，失败时保留已有结果。”

```mermaid
flowchart TD
    R[需求：汇总库存，失败保留旧结果] --> A[A 架构：读取 → 校验 → 汇总 → 写入]
    A --> C[C 约束：全部输入校验通过后才能写入]
    C --> I[实现最小完整路径]
    I --> V[V 验证：独立进程运行，读取真实输出]
    V --> E[证据：预期、实际结果、原始产物]
```

具体到验证时，助手需要回答这些问题：

- **算得对吗？** 输入 `apple=2`、`apple=5`，读取实际 JSON，确认总数为事先算好的 `7`。
- **失败处理对吗？** 在合法行后加入负数，确认程序报错，且旧输出逐字节不变。
- **验证本身管用吗？** 换成一个“退出码为 0、总数却错误”的测试替身，确认验证会拒绝它。

验证程序从公开入口驱动应用，以预先确定的答案检查结果，**不调用业务实现的汇总函数来计算期望值**。这就是这里所说的“独立验证”。

## 开始使用

### 1. 获取 Skill

点击仓库上方的 **Code → Download ZIP** 并解压，或使用 Git：

```sh
git clone https://github.com/gongxuanchi/acv-pipe.git
cd acv-pipe
```

没有 Git 也没关系。下载解压后，进入包含 `SKILL.md` 的文件夹即可。

### 2. 安装到助手的 Skill 目录

下面的命令把 Skill 复制到 `~/.agents/skills/acv-pipe`，只复制使用所需的文件。请在上一步的文件夹内执行。

<details>
<summary><strong>Windows：展开 PowerShell 安装命令</strong></summary>

在文件夹空白处右键，选择“在终端中打开”，粘贴执行：

```powershell
$skillTarget = Join-Path $HOME '.agents\skills\acv-pipe'
if (Test-Path -LiteralPath $skillTarget) { throw '目标已存在，请先比较已有版本。' }
New-Item -ItemType Directory -Path $skillTarget -Force | Out-Null
Copy-Item -LiteralPath 'SKILL.md','LICENSE','README.md','agents','assets','examples' -Destination $skillTarget -Recurse
```

</details>

<details>
<summary><strong>macOS / Linux：展开终端安装命令</strong></summary>

```sh
skill_target="$HOME/.agents/skills/acv-pipe"
if [ -e "$skill_target" ]; then
  echo '目标已存在，请先比较已有版本。'
else
  mkdir -p "$skill_target"
  cp -R SKILL.md LICENSE README.md agents assets examples "$skill_target/"
fi
```

</details>

安装后重新开启助手会话。Cindy 中可用 `/acv-pipe`，支持 `$skill-name` 的助手中可用 `$acv-pipe`。发现目录由宿主决定；其他支持 `SKILL.md` 的助手可按自身约定放置整个文件夹，也可以直接让助手读取 [SKILL.md](SKILL.md)。

### 3. 带着真实需求调用

```text
使用 acv-pipe，给当前项目增加 CSV 库存汇总功能：
输入 name,quantity 两列，同名商品累加，输出 JSON。
非法数量要报错，失败时保留已有输出。
请直接实现并运行验证，保持简单。
```

也可以用于修复已有项目：

```text
使用 acv-pipe，修复任务完成状态在重启后丢失的问题。
请保留现有架构，补上关键约束和独立的持久化验证。
```

只需要设计时，加一句 **“只做 ACV 设计，暂不写业务代码”**。常规细节由助手选择简单默认值，影响业务含义的未知项会向你澄清。

## 你会得到什么

默认复用项目现有架构和测试工具，交付业务代码、可执行验证，以及一份简短的 `docs/acv.md` 记录：

```text
需求 R1 → 行为约束 C1 → 验证 V1 → 本次运行的证据
```

每条关键需求都能追溯到相应检查。证据包含代码版本、执行命令、输入、预期、实际观察和原始产物位置，结论按检查项标明：

| 结论 | 含义 |
| --- | --- |
| **PASS · 通过** | 已执行，独立观察符合预期 |
| **FAIL · 失败** | 已执行，实际行为违反需求 |
| **BLOCKED · 未验证** | 缺少环境、权限、依赖或证据，尚无法判断 |

**只有关键项全部通过，才能声称本次范围验收通过。**

## 亲手试一次：验证能否发现错误？

仓库附带一个完整的 [CSV 入门示例](examples/csv-report/acv.md)，用 **Python 3.9+ 标准库**运行，无需安装第三方包。Python 仅是示例的依赖，Skill 不限定项目语言。

在仓库目录执行：

```sh
python examples/csv-report/verify.py
```

验证器包含 **9 项检查**：正常汇总、空数据、非法数量、错误表头、空白名称、缺少字段、多余字段，以及故意算错的测试替身。非法数量分别检查负数和小数，覆盖拒绝新建输出与保留旧输出两种情况。

终端会打印状态和证据位置，例如：

```text
PASS: .../artifacts/acv/run-.../evidence.json
```

每次运行创建独立目录，保存原始输入、实际输出和进程结果。打开 `evidence.json`，就能查看每一项如何判定。退出码为 `0`（通过）、`1`（失败）、`2`（未验证）。

想检验你自己的兼容实现？

```sh
python examples/csv-report/verify.py --app path/to/your_report.py
```

实现需支持 `python your_report.py INPUT.csv OUTPUT.json`，并符合 [示例契约](examples/csv-report/acv.md)。实际项目的验证程序由助手根据对应需求生成。

## 保持轻量，也明确边界

- **先打通，再扩展。** 先验证一条最小完整路径，再增加同类功能；已有项目只调整本次需要的模块。
- **约束写行为。** 例如“重启后仍可读取”，具体实现结合项目选择。
- **证据来自运行。** 文件存在、命令成功和自报日志只能作为辅助信息，验收要继续检查业务结果。
- **结论有范围。** 这里的 `proof` 是有限场景下可复现的验收证据，不是数学证明。Skill 提供工作指引，执行效果仍取决于助手、需求质量和可用环境。

## 阅读与贡献

| 想了解什么 | 从这里开始 |
| --- | --- |
| 助手具体怎样执行 ACV | [核心工作流程](SKILL.md) |
| 在自己的项目里记录 ACV | [一页记录模板](assets/acv-plan.md) |
| 看一次完整的小型实践 | [示例需求、约束与验证计划](examples/csv-report/acv.md) |
| 看独立验证如何编写 | [验证器源码](examples/csv-report/verify.py) |

欢迎提交 Issue 或 PR。最有帮助的反馈，是一个具体案例：**哪条需求被错误实现、现有检查为什么没发现、应该从哪里观察真实结果。**

源码和文档采用 [MIT License](LICENSE)。欢迎使用、修改和分享。
