# HeroCode

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="License: MIT" src="https://img.shields.io/badge/License-MIT-yellow.svg">
  <img alt="CI" src="../../actions/workflows/ci.yml/badge.svg">
</p>

HeroCode 是一个面向本地代码仓库的终端 AI 编程 Agent：在终端里完成代码检索、文件修改、命令执行与多轮任务闭环，并提供 macOS 原生桌面端。核心用 Python + asyncio + Textual 实现，桌面端用 Electron 承载本地 Web UI。

## 为什么做这个

| 维度 | 简单 ReAct 脚本 | HeroCode |
|---|---|---|
| 模型接入 | 换模型要改调用代码 | 三种流式协议归一，配置里切 provider |
| 长对话 | 历史全量塞进 prompt | 工具结果落盘、按需回读、按轮压缩 |
| 改文件 | 出错只能整段重来 | 检查点 + `/rewind`，文件和对话可分别恢复 |
| 多任务 | 单 Agent 串行做 | 主从分工，子 Agent 在独立 worktree 执行 |
| 扩展 | 工具写死在代码里 | MCP 动态装载、Skills、Hooks |

## 终端交互示意

```text
$ herocode
╭─ HeroCode ─────────────────────────────────────────────╮
│ > 找出 main() 的入口，顺手看一下参数解析在哪个文件       │
│                                                        │
│ ● read_file   app/herocode/__main__.py                  │
│ ● grep        "ArgumentParser"  app/herocode            │
│                                                        │
│ 入口在 __main__.py 的 main()；参数解析也在同一个文件里。 │
│ /rewind 1    恢复上一步                                  │
╰──────────────────────────────────────────────────────────╯
```

## 桌面端界面

桌面端把同一套 Agent 放进一个本地 Web UI。下面是一次真实的"让 Agent 梳理项目结构"的会话：用户提问后，Agent 依次调用 `Bash`、`Glob`、`ReadFile` 读取源码，写操作会先弹出确认，确认后再继续。

![HeroCode 桌面端会话界面](docs/demo.png)

## 核心能力

| 能力 | 说明 | 代码入口 |
|---|---|---|
| 多模型协议归一 | 统一 Anthropic Messages、OpenAI Responses 与 Chat Completions 三种流式协议，把文本、工具调用与错误归一成同一套事件流 | [`app/herocode/client.py`](app/herocode/client.py) |
| 上下文治理 | 大体量工具结果落盘、回传摘要、按需回读；临近窗口上限时按轮次边界做压缩，并保留文件读取与技能调用记录用于恢复 | [`app/herocode/context/manager.py`](app/herocode/context/manager.py) |
| 分层记忆 | 用户级与项目级记忆分离，Markdown 文件 + 入口索引，按轮次提取偏好、纠正反馈与项目知识 | [`app/herocode/memory/`](app/herocode/memory/) |
| 回退与续跑 | 工具交互后写检查点，`/rewind` 可只恢复文件、只恢复对话或两者都恢复；会话与文件状态绑定 | [`app/herocode/commands/handlers/rewind.py`](app/herocode/commands/handlers/rewind.py) · [`app/herocode/worktree/`](app/herocode/worktree/) |
| 多代理协同 | 主 Agent 分解与验收，子 Agent 在独立 worktree 中执行，支持 tmux / iTerm2 窗口与进程内队友 | [`app/herocode/teams/`](app/herocode/teams/) |
| MCP 动态装载 | 从配置加载多个 MCP Server，发现工具后注册进统一 Tool Registry，支持按需加载策略 | [`app/herocode/mcp/`](app/herocode/mcp/) |
| Skills | Markdown 格式的技能定义，支持 inline 与 fork 两种执行模式 | [`app/herocode/skills/`](app/herocode/skills/) |
| 权限与沙箱 | 默认 / 接受编辑 / 计划 / 完全访问四档权限，`bypassPermissions` 需二次确认；支持 seatbelt 与 bubblewrap 沙箱 | [`app/herocode/permissions/`](app/herocode/permissions/) · [`app/herocode/sandbox/`](app/herocode/sandbox/) |
| Hooks | 按事件触发命令或校验，条件匹配后执行 | [`app/herocode/hooks/`](app/herocode/hooks/) |

## 运行链路

```mermaid
flowchart LR
    U[用户输入] --> P[权限检查 / Hook]
    P --> C[上下文装配<br/>历史 / 摘要 / 记忆 / 工具结果]
    C --> M[Provider 选择<br/>anthropic / openai / openai-compat]
    M --> E[流式事件归一<br/>文本 / 工具调用 / 错误]
    E --> T[工具执行<br/>本地工具 / MCP / Skill / 子 Agent]
    T --> K[检查点落盘]
    K --> R[回复与状态更新]
```

对应代码：`app/herocode/permissions/`、`app/herocode/context/`、`app/herocode/client.py`、`app/herocode/tools/`、`app/herocode/worktree/`。

## 目录结构

```text
herocode/
├── app/                      # Python 核心包与测试
│   ├── herocode/             # Agent、工具、权限、会话、MCP、Skills、Teams
│   ├── tests/
│   └── pyproject.toml
├── patches/                  # 构建时应用到源码的补丁（幂等）
├── electron/                 # Electron 主进程与打包脚本
├── build.sh / build-native.sh
├── stop.command
└── config.example.yaml       # 配置模板
```

运行时数据不随仓库分发。终端版默认在 `.herocode/config.yaml`（项目目录）或 `~/.herocode/config.yaml` 读取配置；桌面版把配置、会话与日志放在 `~/Library/Application Support/HeroCodeDesktop/`。

## 快速开始

### 终端版

环境要求：Python 3.11+。

```bash
cd app
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

mkdir -p .herocode
cp ../config.example.yaml .herocode/config.yaml
# 编辑 .herocode/config.yaml，填入模型与 api_key

herocode
```

非交互示例：

```bash
herocode -p "列出当前仓库里所有 Python 文件，按目录分组"
```

常用命令：`/mcp`、`/skill`、`/memory`、`/session`、`/rewind`、`/worktree`、`/tasks`、`/plan`、`/sandbox`、`/trace`、`/status`、`/compact`、`/clear`。

### macOS 桌面端

环境要求：macOS arm64、Node.js 20+、Python 3.11+。

```bash
python3 -m venv runtime
./runtime/bin/pip install -e ./app

cd electron && npm install && cd ..
./build.sh
```

`build-native.sh` 会应用 `patches/` 下的补丁，打包 arm64 App，并把运行时和源码装配进 `HeroCode.app`。首次启动后，在 `~/Library/Application Support/HeroCodeDesktop/.herocode/config.yaml` 填入模型密钥；关闭窗口即退出后端服务，也可用 `./stop.command` 强制停止。App 未签名，macOS 首次拦截时右键 → 打开。

## 配置

`config.example.yaml` 给出 Anthropic 与 OpenAI 兼容协议示例。常用字段：

- `protocol`：`anthropic` / `openai` / `openai-compat`
- `reasoning_effort`：`off` / `low` / `high` / `max`
- `permission_mode`：`default` / `acceptEdits` / `plan` / `bypassPermissions`
- `mcp_servers`：本地命令型或远程 HTTP/SSE 型 MCP Server
- `enable_coordinator_mode`：是否启用主从式多代理

密钥只放在本地配置，不写入仓库或打包产物。

## 测试

```bash
cd app
python -m pytest -q
```

## 边界

- 需要配置可用的模型凭据；没有凭据时无法进行生成与工具调用。
- 工具执行直接作用于本地文件系统，请先理解权限模式与沙箱选项。
- 桌面端目前只提供 macOS arm64 构建。
- 子 Agent 的 worktree 模式依赖本机 Git 可用。

## 安全

HeroCode 会在本机执行命令、读写文件并调用外部模型。默认权限模式不会直接放行写操作；`bypassPermissions` 需要二次确认。建议在副本仓库或受控目录中体验，重要仓库先提交或备份。

密钥只放在 `.herocode/config.yaml`，不要提交到版本库。发现安全问题请通过 GitHub Security Advisory 反馈，不要公开 issue。

## 许可

MIT，见 [LICENSE](LICENSE)。
