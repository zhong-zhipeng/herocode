# HeroCode

<p align="center">
  <img alt="CI" src="https://github.com/zhong-zhipeng/herocode/actions/workflows/ci.yml/badge.svg">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="License: MIT" src="https://img.shields.io/badge/License-MIT-yellow.svg">
</p>

HeroCode 是一个面向本地代码仓库的 AI 编程助手，提供 Textual 终端界面与本地 Web 对话界面，基于 Python 与 `asyncio` 实现。

![HeroCode Web 对话界面](docs/demo.png)

## 快速开始

环境要求：Git（推荐安装 [uv](https://docs.astral.sh/uv/)，会自动准备 Python 3.11+ 与虚拟环境）。打开终端（macOS）或 PowerShell（Windows），复制以下对应命令执行：

### 推荐方式（uv，自动管理 Python 版本）

若终端提示找不到 `uv`，先执行对应系统的一行安装命令（装完后若仍未识别，重开一次终端）：

**macOS / Linux**

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Windows PowerShell**

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

安装完成后运行：

```bash
git clone https://github.com/zhong-zhipeng/herocode.git
cd herocode/app
uv run python -m herocode --remote
```

> Mac、Linux 与 Windows PowerShell 命令完全相同。`uv` 会自动创建项目内的 `.venv/` 并安装依赖；若本机没有 Python 3.11+，也会自动下载隔离版本。

### 备选方式（已有 Python 3.11+ 时使用 pip）

先用 `python3 --version`（Windows 为 `python --version`）确认版本为 **3.11 及以上**，再执行：

**macOS / Linux**

```bash
git clone https://github.com/zhong-zhipeng/herocode.git
cd herocode/app
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
python -m herocode --remote
```

**Windows PowerShell**

```powershell
git clone https://github.com/zhong-zhipeng/herocode.git
cd herocode\app
python -m venv .venv
.venv\Scripts\python.exe -m pip install -e .
.venv\Scripts\python.exe -m herocode --remote
```

服务就绪后会自动打开浏览器访问 `http://127.0.0.1:18888`（加 `--no-browser` 可关闭自动打开）。首次进入点击左下角 **设置** 选择模板并填入 API Key 即可使用。

### 终端与非交互模式

```bash
mkdir -p .herocode
cp ../config.example.yaml .herocode/config.yaml

python -m herocode
python -m herocode -p "列出当前仓库里所有 Python 文件，按目录分组"
python -m herocode --mode plan
```

## 配置示例

完整模板见 [`config.example.yaml`](config.example.yaml)：

```yaml
providers:
  - name: anthropic-official
    protocol: anthropic # anthropic / openai / openai-compat
    base_url: https://api.anthropic.com
    api_key: "your-api-key-here"
    model: claude-sonnet-4-20250514
    thinking: true

permission_mode: default # default / acceptEdits / plan / bypassPermissions

mcp_servers:
  - name: context7
    command: npx
    args: ["-y", "@upstash/context7-mcp"]
```

配置、对话记录、记忆与密钥均保存在项目目录内（默认 `app/.herocode/` 与 `workspace/.herocode/`，可通过 `HEROCODE_HOME` 覆盖），不会写入用户主目录；删除项目目录即可完整移除。

## 使用方式

### Web 对话界面

- **工作区**：默认隔离到仓库根目录 `workspace/`；侧栏支持分组折叠、置顶与原位重命名，输入栏支持调用系统原生文件夹选择框。
- **模型配置**：内置常见供应商模板，填入 API Key 后自动拉取模型列表；每个对话绑定独立的供应商、模型、思考强度与上下文窗口。
- **对话与文件**：工具调用自动折叠为执行过程摘要；回复中的工作区文件可在右侧分栏预览，右键支持打开文件夹、另存为与引用。
- **快捷操作**：`+` 菜单支持上传文件与仅问答模式，输入框支持拖入或粘贴文件；用户消息悬停支持复制、回退与原位编辑。
- **外观与安全**：四档权限模式，顶栏支持全屏（`Alt+F`）与浅色/深色切换。

### 终端命令

`/help` · `/mcp` · `/skill` · `/memory` · `/session` · `/rewind` · `/worktree` · `/tasks` · `/plan` · `/sandbox` · `/trace` · `/status` · `/compact` · `/clear`

## 目录职责

| 路径 | 职责 |
|---|---|
| `app/herocode/__main__.py` | CLI 入口（终端 / 非交互 / `--remote`） |
| `app/herocode/agent.py` | 主 Agent 循环与流式事件 |
| `app/herocode/client.py` | Anthropic / OpenAI / OpenAI 兼容统一客户端 |
| `app/herocode/app.py` | Textual 终端界面 |
| `app/herocode/remote.py` | 本地 HTTP 与 WebSocket 服务 |
| `app/herocode/web_content.py` | 单文件离线 Web 对话界面 |
| `app/herocode/tools/` | 内置工具注册与实现 |
| `app/herocode/permissions/` | 权限模式、规则引擎与危险命令检测 |
| `app/herocode/context/` | 上下文装配、落盘与压缩 |
| `app/herocode/memory/` | 分层记忆与会话持久化 |
| `app/herocode/worktree/` | Git worktree 隔离与检查点 |
| `app/herocode/commands/handlers/rewind.py` | `/rewind` 回退与续跑 |
| `app/herocode/mcp/` | MCP 工具动态装载 |
| `app/herocode/skills/` | Markdown 技能加载与执行 |
| `app/herocode/hooks/` | 事件钩子 |
| `app/herocode/teams/` | 多代理协作 |
| `app/tests/` | 单元测试与集成测试 |

## 验证

```bash
cd app
uv run pytest -q
# 或使用已激活的 Python 3.11+ 环境：
# pip install -e ".[dev]" && python -m pytest -q
```

## 安全与许可

建议在副本或受控目录中运行，密钥只存本地配置文件。MIT 许可，见 [LICENSE](LICENSE)。
