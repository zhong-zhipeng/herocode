
"""
Remote Control 服务器：通过 WebSocket 桥接 Agent 事件和 Web UI。

使用 websockets 库提供 HTTP（静态 HTML）+ WebSocket 服务，
让用户在浏览器中与 HeroCode Agent 交互。
"""

from __future__ import annotations

import asyncio
import json
import logging
import mimetypes
import os
import subprocess
import sys
import time
import webbrowser
from dataclasses import replace
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, quote, urlparse

import websockets
import yaml
from websockets.asyncio.server import Server as WSServer, ServerConnection
from websockets.http11 import Request, Response

from herocode.agent import (
    Agent,
    CompactNotification,
    ErrorEvent,
    HookEvent,
    LoopComplete,
    PermissionRequest,
    PermissionResponse,
    RetryEvent,
    StreamText,
    ThinkingText,
    ToolResultEvent,
    ToolUseEvent,
    TurnComplete,
    UsageEvent,
)
from herocode.client import LLMClient, create_client, list_provider_models
from herocode.commands import CommandContext, CommandRegistry, CommandType
from herocode.commands.handlers import register_all_commands
from herocode.commands.parser import parse_command
from herocode.config import MCPServerConfig, ProviderConfig
from herocode.conversation import ConversationManager, Message
from herocode.hooks import HookEngine
from herocode.mcp import MCPManager
from herocode.mcp.tool_wrapper import mcp_tool_name_prefix
from herocode.memory import MemoryManager, load_instructions
from herocode.memory.session import Session, SessionManager
from herocode.permissions import (
    DangerousCommandDetector,
    PathSandbox,
    PermissionChecker,
    PermissionMode,
    RuleEngine,
)
from herocode.skills.loader import SkillLoader
from herocode.tools import ToolRegistry, create_default_registry
from herocode.tools.impl.tool_search import ToolSearchTool
from herocode.tools.mcp_call import McpCallTool
from herocode.tools.load_skill import LoadSkill
from herocode.web_content import INDEX_HTML

log = logging.getLogger(__name__)


class RemoteServer:
    """Remote Control 核心：桥接 Agent 事件和 WebSocket 客户端。"""

    def __init__(
        self,
        providers: list[ProviderConfig],
        mcp_servers: list[MCPServerConfig] | None = None,
        hook_engine: HookEngine | None = None,
        addr: str = "0.0.0.0",
        port: int = 18888,
        config: object | None = None,
        open_browser: bool = False,
    ) -> None:
        self._config = config
        self._open_browser = open_browser
        self.providers = providers
        self._default_provider = providers[0]
        self._active_provider = self._default_provider
        self._model_ids = [self._default_provider.model]
        self._model_clients: dict[str, LLMClient] = {}
        self._model_catalog_loading = False
        self._model_catalog_error = ""
        self._model_catalog_loaded = False
        self._mcp_server_configs = mcp_servers or []
        self.hook_engine = hook_engine
        self.addr = addr
        self.port = port

        # WebSocket 连接池（支持多客户端广播）
        self._connections: set[ServerConnection] = set()

        # Agent 相关状态
        self.agent: Agent | None = None
        self.conversation: ConversationManager | None = None
        self.registry: ToolRegistry | None = None
        self.session_id: str = ""
        self._streaming = False
        self._cancel_event: asyncio.Event | None = None

        # 权限请求的 pending 队列：id -> Future
        self._pending_perms: dict[str, asyncio.Future[PermissionResponse]] = {}

        # 命令注册表
        self.command_registry = CommandRegistry()
        register_all_commands(self.command_registry)

        # MCP 相关
        self.mcp_manager: MCPManager | None = None
        self._mcp_instructions: str = ""

        # Skill 加载器
        self.skill_loader: SkillLoader | None = None

        # Memory / Session
        self.memory_manager: MemoryManager | None = None
        self.session_manager: SessionManager | None = None
        self.session: Session | None = None
        self._recent_files: list[str] = []
        self._default_work_dir = os.getcwd()
        self._config_path = self._resolve_initial_config_path()
        self._context_window_override = 0

    # ------------------------------------------------------------------
    # 启动入口
    # ------------------------------------------------------------------

    async def run(self) -> None:
        """启动 HTTP + WebSocket 服务器。"""
        # 默认把演示/对话产物隔离到仓库根目录的 workspace/，不污染 app/ 源码目录
        cwd = Path(os.getcwd()).resolve()
        if (cwd / "pyproject.toml").exists() and (cwd.parent / "app").is_dir():
            default_ws = cwd.parent / "workspace"
            default_ws.mkdir(parents=True, exist_ok=True)
            os.chdir(default_ws)
            self._default_work_dir = str(default_ws)

        # 初始化 Agent
        self._init_agent()

        # 初始化 MCP（如果有配置）
        await self._init_mcp()

        url = f"http://127.0.0.1:{self.port}"
        print(f"\n  Remote UI: {url}\n")

        # websockets 的 serve 支持 process_request 回调来处理普通 HTTP
        async with websockets.serve(
            self._ws_handler,
            self.addr,
            self.port,
            process_request=self._process_http_request,
            max_size=4 * 1024 * 1024,  # 4MB 消息上限
        ):
            if self._open_browser:
                asyncio.get_running_loop().run_in_executor(None, webbrowser.open, url)
            # 服务器启动后永久阻塞
            await asyncio.Future()

    # ------------------------------------------------------------------
    # HTTP 请求处理（为 / 路径提供前端 HTML）
    # ------------------------------------------------------------------

    def _process_http_request(
        self, connection: ServerConnection, request: Request
    ) -> Response | None:
        """拦截 HTTP 请求，对 / 返回前端页面，对 /download 提供工作区文件下载。
        返回 None 表示继续走 WebSocket 升级流程。
        """
        parsed = urlparse(request.path)
        if parsed.path == "/":
            return Response(
                200,
                "OK",
                websockets.Headers({"Content-Type": "text/html; charset=utf-8"}),
                INDEX_HTML.encode("utf-8"),
            )
        if parsed.path == "/download":
            params = parse_qs(parsed.query)
            rel_path = (params.get("path") or [""])[0]
            target = self._resolve_workspace_file(rel_path)
            if target is None:
                return Response(404, "Not Found", websockets.Headers(), b"File not found")
            mime, _ = mimetypes.guess_type(target.name)
            content_type = mime or "application/octet-stream"
            disposition = f"attachment; filename*=UTF-8''{quote(target.name)}"
            return Response(
                200,
                "OK",
                websockets.Headers({
                    "Content-Type": content_type,
                    "Content-Disposition": disposition,
                }),
                target.read_bytes(),
            )
        if parsed.path != "/ws":
            return Response(404, "Not Found", websockets.Headers(), b"404 Not Found")
        # /ws 路径 → 继续 WebSocket 升级
        return None

    # ------------------------------------------------------------------
    # WebSocket 连接处理
    # ------------------------------------------------------------------

    async def _ws_handler(self, websocket: ServerConnection) -> None:
        """处理单个 WebSocket 连接的全生命周期。"""
        self._connections.add(websocket)
        try:
            # 连接建立时推送会话信息
            await self._broadcast({
                "type": "connected",
                "data": {
                    "session": self.session_id,
                    "cwd": os.getcwd(),
                    "cwdName": Path(os.getcwd()).name or "workspace",
                },
            })

            # 推送命令列表与会话列表
            await self._broadcast({
                "type": "commands",
                "data": self._build_command_list(),
            })
            await self._broadcast({
                "type": "sessions",
                "data": self._build_session_list(),
            })
            await self._broadcast({
                "type": "providers",
                "data": self._build_providers_payload(),
            })
            await self._broadcast({
                "type": "workspace_files",
                "data": self._build_workspace_files(),
            })

            await self._send_model_state(websocket)
            await self._replay_current_conversation(websocket)

            # 消息循环
            async for raw in websocket:
                try:
                    msg = json.loads(raw)
                except json.JSONDecodeError:
                    continue

                if not isinstance(msg, dict):
                    continue
                msg_type = msg.get("type", "")
                data = msg.get("data", {})
                if not isinstance(data, dict):
                    continue

                if msg_type == "user_message":
                    content = data.get("content", "").strip()
                    if content:
                        # 在后台任务中处理，不阻塞 WebSocket 读循环
                        asyncio.create_task(self._handle_user_message(content))

                elif msg_type == "list_models":
                    await self._refresh_model_catalog()

                elif msg_type == "select_model":
                    await self._select_model(websocket, data.get("model"), data.get("provider"))

                elif msg_type == "set_reasoning_effort":
                    await self._select_reasoning_effort(websocket, data.get("effort"))

                elif msg_type == "set_context_window":
                    await self._select_context_window(websocket, data.get("contextWindow"))

                elif msg_type == "set_permission_mode":
                    await self._select_permission_mode(websocket, data.get("mode"))

                elif msg_type == "list_sessions":
                    await self._broadcast({
                        "type": "sessions",
                        "data": self._build_session_list(),
                    })

                elif msg_type == "new_session":
                    await self._new_session(websocket)

                elif msg_type == "resume_session":
                    await self._resume_session(websocket, data.get("sessionId"))

                elif msg_type == "list_providers":
                    await websocket.send(json.dumps({
                        "type": "providers",
                        "data": self._build_providers_payload(),
                    }, ensure_ascii=False))

                elif msg_type == "save_provider":
                    await self._save_provider(websocket, data)

                elif msg_type == "delete_provider":
                    await self._delete_provider(websocket, data.get("name"))

                elif msg_type == "activate_provider":
                    await self._activate_provider(websocket, data.get("name"))

                elif msg_type == "fetch_provider_models":
                    await self._handle_fetch_provider_models(websocket, data)

                elif msg_type == "list_workspace_files":
                    await websocket.send(json.dumps({
                        "type": "workspace_files",
                        "data": self._build_workspace_files(),
                    }, ensure_ascii=False))

                elif msg_type == "read_workspace_file":
                    await self._handle_read_workspace_file(websocket, data.get("path"))

                elif msg_type == "open_in_folder":
                    await self._handle_open_in_folder(websocket, data.get("path"))

                elif msg_type == "open_workspace_folder":
                    await self._handle_open_workspace_folder(websocket, data.get("path"))

                elif msg_type == "delete_session":
                    await self._handle_delete_session(websocket, data.get("sessionId"))

                elif msg_type == "rewind_to_user":
                    await self._handle_rewind_to_user(websocket, data.get("userIndex"), data.get("newContent"))

                elif msg_type == "browse_dirs":
                    await self._handle_browse_dirs(websocket, data.get("path"))

                elif msg_type == "pick_workspace_native":
                    await self._handle_pick_workspace_native(websocket)

                elif msg_type == "switch_workspace":
                    await self._handle_switch_workspace(websocket, data.get("path"))

                elif msg_type == "permission_response":
                    self._handle_permission_response(data)

                elif msg_type == "cancel":
                    if self._cancel_event is not None:
                        self._cancel_event.set()

                elif msg_type == "ping":
                    # 应用层保活
                    await self._broadcast({"type": "pong", "data": None})

        except websockets.ConnectionClosed:
            pass
        finally:
            self._connections.discard(websocket)

    async def _select_permission_mode(self, websocket, mode: object) -> None:
        valid = {m.value for m in PermissionMode}
        if mode not in valid:
            await self._send_model_state(websocket, "无效的权限模式")
            return
        if self.agent is None:
            await self._send_model_state(websocket, "Agent 尚未就绪。")
            return
        if self._streaming:
            await self._send_model_state(websocket, "请等当前回复结束后再切换权限模式。")
            return
        self.agent.set_permission_mode(PermissionMode(mode))
        await self._broadcast({"type": "permission_state", "data": {"mode": mode}})
        await self._broadcast(self._model_state())

    async def _select_reasoning_effort(self, websocket, effort: object) -> None:
        if effort not in ("off", "low", "high", "max"):
            await self._send_model_state(websocket, "推理程度只能是 off / low / high / max")
            return
        if self._streaming or self.agent is None:
            await self._send_model_state(websocket, "请等当前回复结束后再切换推理程度。")
            return
        self._active_provider.thinking = effort != "off"
        self._active_provider.reasoning_effort = effort
        if not self._is_placeholder_provider(self._active_provider):
            model = self._active_provider.model
            client = create_client(self._active_provider)
            self._model_clients[model] = client
            self.agent.client = client
        await self._broadcast({"type": "reasoning_state", "data": {"effort": effort}})
        self._persist_session_model_binding()
        await self._broadcast(self._model_state())

    async def _select_context_window(self, websocket, window: object) -> None:
        if self._streaming or self.agent is None:
            await self._send_model_state(websocket, "请等当前回复结束后再调整上下文窗口。")
            return
        if not isinstance(window, int) or window not in (0, 64000, 128000, 200000):
            await self._send_model_state(websocket, "无效的上下文窗口设置。")
            return
        self._context_window_override = window
        self.agent.context_window = window if window > 0 else self._active_provider.get_context_window()
        self._persist_session_model_binding()
        await self._broadcast(self._model_state())

    def _persist_session_model_binding(self) -> None:
        if self.session is None or self.session_manager is None:
            return
        if self._is_placeholder_provider(self._active_provider):
            return
        meta = self.session.meta
        meta.provider_name = self._active_provider.name
        meta.model = self._active_provider.model
        meta.reasoning_effort = getattr(self._active_provider, "reasoning_effort", "off")
        meta.context_window = self._context_window_override
        try:
            meta.save(self.session_manager._sessions_dir / f"{self.session.session_id}.meta")
        except Exception:
            pass

    def _build_all_model_options(self) -> list[dict[str, str]]:
        options: list[dict[str, str]] = []
        seen: set[tuple[str, str]] = set()
        for p in self.providers:
            if self._is_placeholder_provider(p):
                continue
            model_ids = self._model_ids if p.name == self._active_provider.name else [p.model]
            for mid in model_ids:
                key = (p.name, mid)
                if key in seen:
                    continue
                seen.add(key)
                options.append({"provider": p.name, "model": mid})
        return options

    def _model_state(self) -> dict[str, Any]:
        return {
            "type": "model_state",
            "data": {
                "active": self._active_provider.model,
                "activeProvider": "" if self._is_placeholder_provider(self._active_provider) else self._active_provider.name,
                "models": self._model_ids,
                "allOptions": self._build_all_model_options(),
                "busy": self._streaming,
                "loading": self._model_catalog_loading,
                "catalogError": self._model_catalog_error,
                "reasoningEffort": getattr(self._active_provider, "reasoning_effort", "off"),
                "contextWindow": self._context_window_override,
                "permissionMode": (
                    self.agent.permission_mode.value if self.agent else PermissionMode.DEFAULT.value
                ),
            },
        }

    async def _send_model_state(
        self, websocket: ServerConnection, error: str = "", *, selection: bool = False
    ) -> None:
        state = self._model_state()
        if selection or error:
            state["type"] = "model_selection"
            state["data"]["selectionError"] = error
        await websocket.send(json.dumps(state, ensure_ascii=False))

    async def _refresh_model_catalog(self) -> None:
        if self._model_catalog_loading or self._model_catalog_loaded:
            return
        if self._is_placeholder_provider(self._default_provider):
            return
        if self._default_provider.protocol not in ("openai", "openai-compat"):
            return

        self._model_catalog_loading = True
        self._model_catalog_error = ""
        try:
            await self._broadcast(self._model_state())
            ids = await list_provider_models(self._default_provider)
            self._model_ids = list(dict.fromkeys([self._default_provider.model, *ids]))
            self._model_catalog_loaded = True
        except Exception:
            log.warning("Could not read the configured provider's model catalog")
            self._model_catalog_error = "无法读取模型列表，仍可使用当前模型。"
        finally:
            self._model_catalog_loading = False
            await self._broadcast(self._model_state())

    async def _select_model(
        self, websocket: ServerConnection, model: object, provider_name: object = None
    ) -> None:
        if self._streaming or self.agent is None:
            await self._send_model_state(websocket, "请等当前回复结束后再切换模型。")
            return
        if isinstance(provider_name, str) and provider_name and provider_name != self._active_provider.name:
            target = next((p for p in self.providers if p.name == provider_name), None)
            if target is None:
                await self._send_model_state(websocket, "未找到该供应商。")
                return
            chosen = replace(target, model=model, _fetched_context_window=0) if isinstance(model, str) and model else target
            await self._switch_active_provider(chosen)
            self._persist_session_model_binding()
            await self._send_model_state(websocket, selection=True)
            return
        if not isinstance(model, str) or model not in self._model_ids:
            await self._send_model_state(websocket, "请选择列表中的模型。")
            return
        if model == self._active_provider.model:
            await self._send_model_state(websocket, selection=True)
            return

        provider = (
            self._default_provider if model == self._default_provider.model
            else replace(self._default_provider, model=model, _fetched_context_window=0)
        )
        client = self._model_clients.get(model)
        if client is None:
            try:
                client = create_client(provider)
            except Exception:
                log.warning("Could not initialize the selected web model")
                await self._send_model_state(websocket, "无法初始化所选模型。")
                return
            self._model_clients[model] = client

        self.agent.client = client
        self.agent.context_window = (
            self._context_window_override if self._context_window_override > 0 else provider.get_context_window()
        )
        self._active_provider = provider
        self._persist_session_model_binding()
        await self._broadcast(self._model_state())
        await self._send_model_state(websocket, selection=True)

    # ------------------------------------------------------------------
    # Agent 初始化（复刻 TUI 的 _select_provider 流程）
    # ------------------------------------------------------------------

    def _init_agent(self) -> None:
        """初始化 Agent 及相关子系统。"""
        provider = self._active_provider
        work_dir = os.getcwd()
        home = Path.home()

        # 权限系统
        checker = PermissionChecker(
            detector=DangerousCommandDetector(),
            sandbox=PathSandbox(work_dir),
            rule_engine=RuleEngine(
                user_rules_path=home / ".herocode" / "permissions.yaml",
                project_rules_path=Path(work_dir) / ".herocode" / "permissions.yaml",
                local_rules_path=Path(work_dir) / ".herocode" / "permissions.local.yaml",
            ),
            mode=PermissionMode.DEFAULT,
        )

        # 加载自定义指令和记忆
        instructions = load_instructions(work_dir)
        self.memory_manager = MemoryManager(work_dir)
        self.session_manager = SessionManager(work_dir)
        self.session = None
        self.session_id = ""

        # 创建 LLM 客户端（未配置占位状态延迟到保存供应商后初始化）
        client = None
        if not self._is_placeholder_provider(provider):
            client = create_client(provider)
            self._model_clients[provider.model] = client

        # 工具注册表
        self.registry = create_default_registry()
        self.registry.register(ToolSearchTool(self.registry, protocol=provider.protocol))
        self.registry.register(McpCallTool(self.registry))

        # Skill 加载
        self.skill_loader = SkillLoader(work_dir)
        self.skill_loader.load_all()
        load_skill_tool = LoadSkill()
        self.registry.register(load_skill_tool)

        # 创建 Agent
        self.agent = Agent(
            client=client,
            registry=self.registry,
            protocol=provider.protocol,
            work_dir=work_dir,
            permission_checker=checker,
            context_window=provider.get_context_window(),
            instructions_content=instructions,
            memory_manager=self.memory_manager,
            hook_engine=self.hook_engine,
        )
        self.agent.session_id = self.session_id

        # 团队工具在 remote 模式下同样可用，Lead 能在浏览器会话里组建团队把活派出去
        from herocode.agents.loader import AgentLoader
        from herocode.agents.task_manager import TaskManager
        from herocode.agents.trace import TraceManager
        from herocode.config import WorktreeConfig
        from herocode.teams.manager import TeamManager
        from herocode.tools.agent_tool import AgentTool
        from herocode.tools.synthetic_output import SyntheticOutputTool
        from herocode.tools.task_stop import TaskStopTool
        from herocode.tools.team_create import TeamCreateTool
        from herocode.tools.team_delete import TeamDeleteTool
        from herocode.worktree import WorktreeManager

        cfg = self._config
        enable_fork = getattr(cfg, "enable_fork", False)
        enable_verification = getattr(cfg, "enable_verification_agent", False)
        enable_coordinator = getattr(cfg, "enable_coordinator_mode", False)
        wt_cfg = getattr(cfg, "worktree", None) or WorktreeConfig()

        wt_manager = WorktreeManager(
            repo_root=work_dir,
            symlink_directories=wt_cfg.symlink_directories,
        )
        trace_manager = TraceManager()
        self.task_manager = TaskManager()
        agent_loader = AgentLoader(work_dir, enable_verification=enable_verification)
        agent_loader.load_all()
        self.team_manager = TeamManager(
            worktree_manager=wt_manager, trace_manager=trace_manager
        )

        self.registry.register(AgentTool(
            agent_loader=agent_loader,
            task_manager=self.task_manager,
            trace_manager=trace_manager,
            parent_agent=self.agent,
            enable_fork=enable_fork,
            provider_config=provider,
            worktree_manager=wt_manager,
            team_manager=self.team_manager,
        ))
        self.registry.register(TeamCreateTool(
            team_manager=self.team_manager,
            parent_agent=self.agent,
            teammate_mode="in-process",
            is_interactive=False,
            enable_coordinator_mode=enable_coordinator,
        ))
        self.registry.register(TeamDeleteTool(
            team_manager=self.team_manager, parent_agent=self.agent
        ))
        self.registry.register(TaskStopTool(team_manager=self.team_manager))
        self.registry.register(SyntheticOutputTool())

        # 队员干完活的回传落在 lead 信箱里，每轮排空成 system-reminder 交给 Lead
        self.agent.notification_fn = self.team_manager.drain_lead_mailbox

        # 连接 Skill 到 Agent
        load_skill_tool.set_loader(self.skill_loader)
        load_skill_tool.set_agent(self.agent)

        catalog = self.skill_loader.get_catalog()
        if catalog:
            lines = ["You can use the following Skills:", ""]
            for name, desc in catalog:
                lines.append(f"- {name}: {desc}")
            lines.append("")
            lines.append("If the user's request matches a Skill, call LoadSkill to activate it.")
            self.agent.set_skill_catalog("\n".join(lines))

        # 初始化对话管理器
        self.conversation = ConversationManager()

        log.info("Agent initialized: session=%s, model=%s", self.session_id, provider.model)

    # ------------------------------------------------------------------
    # MCP 初始化
    # ------------------------------------------------------------------

    async def _init_mcp(self) -> None:
        """连接所有配置的 MCP 服务器，注册工具。"""
        if not self._mcp_server_configs or self.registry is None:
            return

        manager = MCPManager()
        manager.load_configs(self._mcp_server_configs)
        connect_result = await manager.register_all_tools(self.registry)
        self.mcp_manager = manager

        for err in connect_result.errors:
            log.warning("MCP error: %s", err)

        # 工具都在位了才算得准 schema 总量跟上下文窗口的比例
        if self.providers:
            from herocode.mcp.loading_strategy import decide_and_apply

            provider = self.providers[0]
            decide_and_apply(
                self.registry,
                base_url=provider.base_url,
                context_window=provider.get_context_window(),
            )

        # 构建 MCP 指令（首次发送消息时注入 conversation）
        if connect_result.servers:
            parts = []
            for srv_info in connect_result.servers:
                section = f"## {srv_info.name}\n"
                if srv_info.instructions:
                    section += srv_info.instructions
                else:
                    prefix = mcp_tool_name_prefix(srv_info.name)
                    tool_names = [
                        t.name for t in self.registry.list_tools()
                        if t.name.startswith(prefix)
                    ]
                    if tool_names:
                        section += "Available tools: " + ", ".join(tool_names)
                parts.append(section)
            self._mcp_instructions = (
                "# MCP Server Instructions\n\n"
                "The following MCP servers have provided instructions "
                "for how to use their tools and resources:\n\n"
                + "\n\n".join(parts)
            )

    # ------------------------------------------------------------------
    # 用户消息处理
    # ------------------------------------------------------------------

    async def _handle_user_message(self, content: str) -> None:
        """处理来自 Web UI 的用户消息或斜杠命令。"""
        if self._streaming:
            return

        # 斜杠命令
        if content.startswith("/"):
            await self._handle_slash_command(content)
            return

        # 普通消息 → 发给 Agent
        if self._is_placeholder_provider(self._active_provider):
            await self._broadcast({
                "type": "error",
                "data": {"message": "尚未配置模型 API，请先点击左下角「设置」添加供应商与 API Key。"},
            })
            return

        self._streaming = True
        assert self.conversation is not None
        assert self.agent is not None

        self.conversation.add_user_message(content)
        if self.session is None and self.session_manager is not None:
            self.session = self.session_manager.create()
            self.session_id = self.session.session_id
            if self.agent is not None:
                self.agent.session_id = self.session_id
        self._persist_session_model_binding()
        if self.session is not None:
            self.session.append(Message(role="user", content=content))

        # 首次注入 MCP 指令
        if self._mcp_instructions:
            self.conversation.add_system_reminder(self._mcp_instructions)
            self._mcp_instructions = ""

        # 创建取消事件
        self._cancel_event = asyncio.Event()
        start_time = time.monotonic()
        stream_buf = ""

        try:
            await self._broadcast(self._model_state())
            async for event in self.agent.run(self.conversation):
                # 检查取消信号
                if self._cancel_event.is_set():
                    break

                if isinstance(event, StreamText):
                    stream_buf += event.text
                    await self._broadcast({
                        "type": "stream_text",
                        "data": {"text": event.text},
                    })

                elif isinstance(event, ThinkingText):
                    await self._broadcast({
                        "type": "thinking_text",
                        "data": {"text": event.text},
                    })

                elif isinstance(event, ToolUseEvent):
                    if isinstance(event.arguments, dict) and event.tool_name in ("WriteFile", "EditFile"):
                        raw_p = event.arguments.get("file_path") or event.arguments.get("path") or ""
                        if isinstance(raw_p, str) and raw_p:
                            self._record_recent_file(raw_p)
                    await self._broadcast({
                        "type": "tool_use",
                        "data": {
                            "toolId": event.tool_id,
                            "toolName": event.tool_name,
                            "args": event.arguments,
                        },
                    })

                elif isinstance(event, ToolResultEvent):
                    # 如果之前有累积的流式文本，先结束它
                    if stream_buf:
                        await self._broadcast({
                            "type": "stream_end",
                            "data": {"text": stream_buf},
                        })
                        stream_buf = ""
                    await self._broadcast({
                        "type": "tool_result",
                        "data": {
                            "toolId": event.tool_id,
                            "toolName": event.tool_name,
                            "output": event.output,
                            "isError": event.is_error,
                            "elapsed": event.elapsed,
                        },
                    })
                    if not event.is_error and event.tool_name in ("WriteFile", "EditFile", "Bash"):
                        await self._broadcast({
                            "type": "workspace_files",
                            "data": self._build_workspace_files(),
                        })

                elif isinstance(event, PermissionRequest):
                    # 生成唯一 ID，等待 Web 端回复
                    perm_id = f"perm_{time.time_ns()}"
                    self._pending_perms[perm_id] = event.future
                    await self._broadcast({
                        "type": "permission_request",
                        "data": {
                            "id": perm_id,
                            "toolName": event.tool_name,
                            "description": event.description,
                        },
                    })

                elif isinstance(event, TurnComplete):
                    if stream_buf:
                        await self._broadcast({
                            "type": "stream_end",
                            "data": {"text": stream_buf},
                        })
                        stream_buf = ""
                    await self._broadcast({
                        "type": "turn_complete",
                        "data": {"turn": event.turn},
                    })

                elif isinstance(event, LoopComplete):
                    if stream_buf:
                        if self.session is not None:
                            self.session.append(Message(role="assistant", content=stream_buf))
                        await self._broadcast({
                            "type": "stream_end",
                            "data": {"text": stream_buf},
                        })
                        stream_buf = ""
                    elapsed = time.monotonic() - start_time
                    await self._broadcast({
                        "type": "loop_complete",
                        "data": {
                            "totalTurns": event.total_turns,
                            "elapsed": elapsed,
                        },
                    })

                elif isinstance(event, UsageEvent):
                    await self._broadcast({
                        "type": "usage",
                        "data": {
                            "inputTokens": event.input_tokens,
                            "outputTokens": event.output_tokens,
                        },
                    })

                elif isinstance(event, ErrorEvent):
                    await self._broadcast({
                        "type": "error",
                        "data": {"message": event.message},
                    })

                elif isinstance(event, CompactNotification):
                    await self._broadcast({
                        "type": "compact",
                        "data": {"message": event.message},
                    })

                elif isinstance(event, RetryEvent):
                    await self._broadcast({
                        "type": "retry",
                        "data": {
                            "reason": event.reason,
                            "waitMs": int(event.wait * 1000),
                        },
                    })

                elif isinstance(event, HookEvent):
                    status = "ok" if event.success else "error"
                    await self._broadcast({
                        "type": "system",
                        "data": {
                            "message": f"Hook [{event.hook_id}] {status}: {event.output}"
                        },
                    })

        except asyncio.CancelledError:
            await self._broadcast({
                "type": "error",
                "data": {"message": "Operation cancelled"},
            })
        except Exception as exc:
            log.exception("Agent run error")
            await self._broadcast({
                "type": "error",
                "data": {"message": str(exc)},
            })
        finally:
            self._streaming = False
            self._cancel_event = None
            await self._broadcast(self._model_state())

    # ------------------------------------------------------------------
    # 斜杠命令处理
    # ------------------------------------------------------------------

    async def _handle_slash_command(self, input_text: str) -> None:
        """分发斜杠命令。"""
        name, args, is_command = parse_command(input_text)
        if not is_command or not name:
            return

        cmd = self.command_registry.find(name)
        if cmd is None:
            await self._broadcast({
                "type": "error",
                "data": {"message": f"Unknown command: /{name} — type /help to see available commands"},
            })
            await self._broadcast({"type": "command_done", "data": None})
            return

        # 需要参数但没给
        if not args and cmd.arg_prompt:
            await self._broadcast({
                "type": "system",
                "data": {"message": cmd.arg_prompt},
            })
            await self._broadcast({"type": "command_done", "data": None})
            return

        if cmd.type == CommandType.LOCAL:
            # 本地命令直接执行
            ctx = self._build_command_context(args)
            try:
                await cmd.handler(ctx)
            except Exception as exc:
                await self._broadcast({
                    "type": "error",
                    "data": {"message": f"Command error: {exc}"},
                })
            await self._broadcast({"type": "command_done", "data": None})

        elif cmd.type == CommandType.LOCAL_UI:
            # UI 命令需要特殊处理
            if name == "clear":
                self.conversation = ConversationManager()
                if self.agent is not None:
                    self.agent.clear_active_skills()
                await self._broadcast({"type": "clear", "data": None})

            elif name == "compact":
                await self._handle_compact()
                return

            else:
                await self._broadcast({
                    "type": "system",
                    "data": {"message": f"/{name} is not fully supported in remote mode."},
                })

            await self._broadcast({"type": "command_done", "data": None})

        elif cmd.type == CommandType.PROMPT:
            # Prompt 类命令：handler 返回 prompt 文本，注入给 agent
            ctx = self._build_command_context(args)
            try:
                await cmd.handler(ctx)
            except Exception as exc:
                await self._broadcast({
                    "type": "error",
                    "data": {"message": f"Command error: {exc}"},
                })
                await self._broadcast({"type": "command_done", "data": None})

    def _build_command_context(self, args: str) -> CommandContext:
        """构建命令上下文。"""
        return CommandContext(
            args=args,
            agent=self.agent,
            conversation=self.conversation,
            session=self.session,
            session_manager=self.session_manager,
            memory_manager=self.memory_manager,
            ui=self,  # type: ignore[arg-type]
            config={
                "registry": self.command_registry,
            },
        )

    async def _handle_compact(self) -> None:
        """处理 /compact 命令。"""
        if self.agent is None or self.conversation is None:
            await self._broadcast({
                "type": "error",
                "data": {"message": "Compact requires an active agent."},
            })
            await self._broadcast({"type": "command_done", "data": None})
            return

        self._streaming = True
        try:
            await self._broadcast(self._model_state())
            await self._broadcast({
                "type": "system",
                "data": {"message": "Compacting conversation..."},
            })
            result = await self.agent.manual_compact(self.conversation)
        finally:
            self._streaming = False
            await self._broadcast(self._model_state())
        if isinstance(result, CompactNotification):
            await self._broadcast({
                "type": "system",
                "data": {"message": result.message},
            })
        elif isinstance(result, ErrorEvent):
            await self._broadcast({
                "type": "error",
                "data": {"message": result.message},
            })

        await self._broadcast({"type": "command_done", "data": None})

    # ------------------------------------------------------------------
    # UIController 协议实现（供命令系统回调）
    # ------------------------------------------------------------------

    def add_system_message(self, text: str) -> None:
        """同步接口 — 在事件循环中调度广播。"""
        asyncio.ensure_future(self._broadcast({
            "type": "system",
            "data": {"message": text},
        }))

    def send_user_message(self, text: str) -> None:
        """同步接口 — 注入用户消息并触发 agent。"""
        asyncio.create_task(self._handle_user_message(text))

    def set_plan_mode(self, enabled: bool) -> None:
        if self.agent is None:
            return
        if enabled:
            self.agent.set_permission_mode(PermissionMode.PLAN)
        else:
            self.agent.set_permission_mode(PermissionMode.DEFAULT)

    def get_token_count(self) -> tuple[int, int]:
        if self.agent:
            return self.agent.total_input_tokens, self.agent.total_output_tokens
        return 0, 0

    def refresh_status(self) -> None:
        pass  # Remote 模式不需要刷新 TUI 状态栏

    # ------------------------------------------------------------------
    # 权限响应处理
    # ------------------------------------------------------------------

    def _handle_permission_response(self, data: dict[str, Any]) -> None:
        """处理来自 Web UI 的权限回复。"""
        perm_id = data.get("id", "")
        response_str = data.get("response", "deny")

        future = self._pending_perms.pop(perm_id, None)
        if future is None or future.done():
            return

        # 映射字符串到枚举
        mapping = {
            "allow": PermissionResponse.ALLOW,
            "deny": PermissionResponse.DENY,
            "allowAlways": PermissionResponse.ALLOW_ALWAYS,
        }
        response = mapping.get(response_str, PermissionResponse.DENY)
        # future 可能已经结束（本轮被取消时会被 cancel），此时不能再回填结果
        if not future.done():
            future.set_result(response)

    # ------------------------------------------------------------------
    # 辅助方法
    # ------------------------------------------------------------------

    def _build_session_list(self) -> list[dict[str, str]]:
        """构建精简会话列表（保持原有排序，不因点击切换而置顶）。"""
        if self.session_manager is None:
            return []
        items: list[dict[str, str]] = []
        seen: set[str] = set()
        for meta in self.session_manager.list():
            if meta.id in seen:
                continue
            if not meta.title and meta.message_count == 0:
                continue
            items.append({
                "id": meta.id,
                "title": meta.title or "未命名会话",
            })
            seen.add(meta.id)
        if (
            self.session is not None
            and self.session.session_id not in seen
            and (self.session.meta.title or self.session.meta.message_count > 0)
        ):
            items.insert(0, {
                "id": self.session.session_id,
                "title": self.session.meta.title or "未命名会话",
            })
        return items

    async def _new_session(self, websocket: ServerConnection) -> None:
        if self._streaming or self.session_manager is None:
            return
        if self.session is not None:
            self.session.close()
        self.session = None
        self.session_id = ""
        self.conversation = ConversationManager()
        if self.agent is not None:
            self.agent.session_id = ""
            self.agent.clear_active_skills()
        await self._broadcast({"type": "clear", "data": None})
        await self._broadcast({
            "type": "connected",
            "data": {
                "session": self.session_id,
                "cwd": os.getcwd(),
                "cwdName": Path(os.getcwd()).name or "workspace",
            },
        })
        await self._broadcast({
            "type": "sessions",
            "data": self._build_session_list(),
        })

    @staticmethod
    def _is_internal_user_msg(content: str) -> bool:
        s = content.lstrip()
        return (
            s.startswith("<system-reminder>")
            or s.startswith("Current working directory:")
            or "<environment_details>" in s
            or "<system-reminder>" in s and len(s) > 400
        )

    async def _replay_current_conversation(self, websocket: ServerConnection) -> None:
        if self.conversation is None or not self.conversation.history:
            return
        for msg in self.conversation.history:
            if msg.role == "user" and isinstance(msg.content, str) and msg.content:
                if self._is_internal_user_msg(msg.content):
                    continue
                await websocket.send(json.dumps({"type": "replay_user", "data": {"content": msg.content}}, ensure_ascii=False))
            elif msg.role == "assistant" and isinstance(msg.content, str) and msg.content:
                await websocket.send(json.dumps({"type": "replay_assistant", "data": {"content": msg.content}}, ensure_ascii=False))

    async def _resume_session(self, websocket: ServerConnection, session_id: object) -> None:
        if self._streaming or self.session_manager is None:
            return
        if not isinstance(session_id, str) or not session_id:
            return
        if session_id == self.session_id and self.conversation is not None and self.conversation.history:
            await websocket.send(json.dumps({"type": "clear", "data": None}))
            await self._replay_current_conversation(websocket)
            return
        result = self.session_manager.resume(session_id)
        if result is None:
            await self._broadcast({
                "type": "error",
                "data": {"message": "无法读取所选会话"},
            })
            return
        if self.session is not None:
            self.session.close()
        self.session = result.session
        self.session_id = result.session.session_id
        self.conversation = ConversationManager()
        if self.agent is not None:
            self.agent.session_id = self.session_id
            self.agent.clear_active_skills()
        # 恢复该会话绑定的供应商、模型、思考强度与上下文窗口
        meta = result.session.meta
        if meta.provider_name:
            bound = next((p for p in self.providers if p.name == meta.provider_name and not self._is_placeholder_provider(p)), None)
            if bound is not None:
                eff = meta.reasoning_effort or getattr(bound, "reasoning_effort", "off")
                restored = replace(
                    bound,
                    model=meta.model or bound.model,
                    reasoning_effort=eff,
                    thinking=eff != "off",
                    _fetched_context_window=0,
                )
                self._context_window_override = meta.context_window or 0
                await self._switch_active_provider(restored)
        await self._broadcast({"type": "clear", "data": None})
        await self._broadcast({
            "type": "connected",
            "data": {
                "session": self.session_id,
                "cwd": os.getcwd(),
                "cwdName": Path(os.getcwd()).name or "workspace",
            },
        })
        for msg in result.messages:
            self.conversation.history.append(msg)
            if msg.role == "user" and isinstance(msg.content, str) and msg.content:
                if self._is_internal_user_msg(msg.content):
                    continue
                await self._broadcast({"type": "replay_user", "data": {"content": msg.content}})
            elif msg.role == "assistant" and isinstance(msg.content, str) and msg.content:
                await self._broadcast({"type": "replay_assistant", "data": {"content": msg.content}})
        await self._broadcast({
            "type": "sessions",
            "data": self._build_session_list(),
        })

    # ------------------------------------------------------------------
    # 供应商配置管理（仅写本地 config.yaml，绝不向前端回传明文 api_key）
    # ------------------------------------------------------------------

    def _resolve_initial_config_path(self) -> Path:
        project_cfg = Path(os.getcwd()) / ".herocode" / "config.yaml"
        user_cfg = Path.home() / ".herocode" / "config.yaml"
        if project_cfg.exists():
            return project_cfg
        if user_cfg.exists():
            return user_cfg
        return project_cfg

    def _config_write_path(self) -> Path:
        return self._config_path

    def _is_placeholder_provider(self, provider: ProviderConfig) -> bool:
        return provider.name == "unconfigured" and not provider.api_key

    def _build_providers_payload(self) -> dict[str, Any]:
        visible = [p for p in self.providers if not self._is_placeholder_provider(p)]
        items = [
            {
                "name": p.name,
                "protocol": p.protocol,
                "base_url": p.base_url,
                "model": p.model,
                "thinking": bool(p.thinking),
                "hasKey": bool(p.api_key and p.api_key != "your-api-key-here"),
                "active": p.name == self._active_provider.name,
            }
            for p in visible
        ]
        return {
            "items": items,
            "activeName": self._active_provider.name if not self._is_placeholder_provider(self._active_provider) else "",
            "needsSetup": not items or all(not i["hasKey"] for i in items),
        }

    def _persist_providers(self) -> None:
        path = self._config_write_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        existing: dict[str, Any] = {}
        if path.exists():
            try:
                loaded = yaml.safe_load(path.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    existing = loaded
            except Exception:
                existing = {}
        ordered = [p for p in self.providers if not self._is_placeholder_provider(p)]
        active_name = self._active_provider.name
        ordered.sort(key=lambda p: 0 if p.name == active_name else 1)
        existing["providers"] = [
            {
                "name": p.name,
                "protocol": p.protocol,
                "base_url": p.base_url,
                "api_key": p.api_key,
                "model": p.model,
                "thinking": bool(p.thinking),
                "reasoning_effort": getattr(p, "reasoning_effort", "off"),
            }
            for p in ordered
        ]
        existing.setdefault("permission_mode", (
            self.agent.permission_mode.value if self.agent else PermissionMode.DEFAULT.value
        ))
        path.write_text(
            yaml.safe_dump(existing, allow_unicode=True, sort_keys=False),
            encoding="utf-8",
        )

    async def _send_provider_error(self, websocket: ServerConnection, message: str) -> None:
        await websocket.send(json.dumps({
            "type": "provider_error",
            "data": {"message": message},
        }, ensure_ascii=False))

    async def _save_provider(self, websocket: ServerConnection, data: dict[str, Any]) -> None:
        if self._streaming:
            await self._send_provider_error(websocket, "请等当前回复结束后再修改供应商配置。")
            return

        orig_name = str(data.get("originalName") or "").strip()
        name = str(data.get("name") or "").strip()
        protocol = str(data.get("protocol") or "openai-compat").strip()
        base_url = str(data.get("base_url") or "").strip()
        model = str(data.get("model") or "").strip()
        api_key = str(data.get("api_key") or "").strip()
        thinking = bool(data.get("thinking", False))
        activate = bool(data.get("activate", True))

        if not name:
            await self._send_provider_error(websocket, "请填写供应商名称。")
            return
        if protocol not in ("anthropic", "openai", "openai-compat"):
            await self._send_provider_error(websocket, "协议仅支持 anthropic / openai / openai-compat。")
            return
        if not base_url or not (base_url.startswith("http://") or base_url.startswith("https://")):
            await self._send_provider_error(websocket, "请填写有效的 Base URL（以 http:// 或 https:// 开头）。")
            return
        if not model:
            await self._send_provider_error(websocket, "请填写默认模型名称。")
            return

        existing_idx = next(
            (i for i, p in enumerate(self.providers) if p.name == (orig_name or name)),
            None,
        )
        if existing_idx is not None and not api_key:
            api_key = self.providers[existing_idx].api_key
        if not api_key:
            await self._send_provider_error(websocket, "请填写 API Key。")
            return

        conflict_idx = next(
            (i for i, p in enumerate(self.providers) if p.name == name and i != existing_idx),
            None,
        )
        if conflict_idx is not None:
            await self._send_provider_error(websocket, "已存在同名供应商，请更换名称。")
            return

        new_provider = ProviderConfig(
            name=name,
            protocol=protocol,
            base_url=base_url,
            api_key=api_key,
            model=model,
            thinking=thinking,
            reasoning_effort="high" if thinking else "off",
        )

        # 移除占位供应商
        self.providers = [p for p in self.providers if not self._is_placeholder_provider(p)]
        existing_idx = next(
            (i for i, p in enumerate(self.providers) if p.name == (orig_name or name)),
            None,
        )
        if existing_idx is not None:
            self.providers[existing_idx] = new_provider
        else:
            self.providers.append(new_provider)

        try:
            self._persist_providers()
        except Exception:
            log.exception("Failed to write provider config")
            await self._send_provider_error(websocket, "保存配置文件失败，请检查目录写入权限。")
            return

        if activate or self._is_placeholder_provider(self._active_provider) or self._active_provider.name in (orig_name, name):
            await self._switch_active_provider(new_provider)
            try:
                self._persist_providers()
            except Exception:
                log.warning("Could not persist active provider order")
        else:
            await self._broadcast({
                "type": "providers",
                "data": self._build_providers_payload(),
            })
            await self._broadcast({
                "type": "workspace_files",
                "data": self._build_workspace_files(),
            })

        await websocket.send(json.dumps({
            "type": "provider_saved",
            "data": {"name": name},
        }, ensure_ascii=False))

    async def _delete_provider(self, websocket: ServerConnection, name: object) -> None:
        if self._streaming:
            await self._send_provider_error(websocket, "请等当前回复结束后再删除供应商。")
            return
        if not isinstance(name, str) or not name:
            return
        real = [p for p in self.providers if not self._is_placeholder_provider(p)]
        remaining = [p for p in real if p.name != name]
        if len(remaining) == len(real):
            return
        if not remaining:
            placeholder = ProviderConfig(
                name="unconfigured",
                protocol="openai-compat",
                base_url="https://api.openai.com/v1",
                api_key="",
                model="gpt-4o",
            )
            self.providers = [placeholder]
            self._default_provider = placeholder
            self._active_provider = placeholder
            self._model_ids = [placeholder.model]
            self._model_clients = {}
            self._model_catalog_loaded = False
            self._model_catalog_error = ""
            if self.agent is not None:
                self.agent.client = None
            try:
                self._persist_providers()
            except Exception:
                log.exception("Failed to persist provider deletion")
                await self._send_provider_error(websocket, "写入配置文件失败。")
                return
            await self._broadcast({
                "type": "providers",
                "data": self._build_providers_payload(),
            })
            await self._broadcast(self._model_state())
            return
        self.providers = remaining
        try:
            self._persist_providers()
        except Exception:
            log.exception("Failed to persist provider deletion")
            await self._send_provider_error(websocket, "写入配置文件失败。")
            return
        if self._active_provider.name == name:
            await self._switch_active_provider(self.providers[0])
        else:
            await self._broadcast({
                "type": "providers",
                "data": self._build_providers_payload(),
            })
            await self._broadcast({
                "type": "workspace_files",
                "data": self._build_workspace_files(),
            })

    async def _handle_fetch_provider_models(
        self, websocket: ServerConnection, data: dict[str, Any]
    ) -> None:
        orig_name = str(data.get("originalName") or "").strip()
        protocol = str(data.get("protocol") or "openai-compat").strip()
        base_url = str(data.get("base_url") or "").strip()
        api_key = str(data.get("api_key") or "").strip()
        if not api_key and orig_name:
            existing = next((p for p in self.providers if p.name == orig_name), None)
            if existing is not None:
                api_key = existing.api_key
        if protocol == "anthropic":
            await websocket.send(json.dumps({
                "type": "provider_models",
                "data": {"models": [], "error": "Anthropic 协议不支持自动拉取列表，请直接输入模型名。"},
            }, ensure_ascii=False))
            return
        if not base_url or not api_key:
            await websocket.send(json.dumps({
                "type": "provider_models",
                "data": {"models": [], "error": "请先填写 Base URL 与 API Key。"},
            }, ensure_ascii=False))
            return
        tmp = ProviderConfig(
            name=orig_name or "probe",
            protocol=protocol,
            base_url=base_url,
            api_key=api_key,
            model="probe",
        )
        try:
            ids = await list_provider_models(tmp)
            await websocket.send(json.dumps({
                "type": "provider_models",
                "data": {"models": ids, "error": "" if ids else "未返回可用模型，可手动输入。"},
            }, ensure_ascii=False))
        except Exception:
            await websocket.send(json.dumps({
                "type": "provider_models",
                "data": {"models": [], "error": "拉取模型列表失败，请检查 Base URL 和 API Key。"},
            }, ensure_ascii=False))

    async def _activate_provider(self, websocket: ServerConnection, name: object) -> None:
        if self._streaming:
            await self._send_provider_error(websocket, "请等当前回复结束后再切换供应商。")
            return
        target = next((p for p in self.providers if p.name == name), None)
        if target is None:
            await self._send_provider_error(websocket, "未找到该供应商。")
            return
        await self._switch_active_provider(target)
        try:
            self._persist_providers()
        except Exception:
            log.warning("Could not persist active provider order")

    async def _switch_active_provider(self, provider: ProviderConfig) -> None:
        client = create_client(provider)
        self._default_provider = provider
        self._active_provider = provider
        self._model_ids = [provider.model]
        self._model_clients = {provider.model: client}
        self._model_catalog_loaded = False
        self._model_catalog_error = ""
        if self.agent is not None:
            self.agent.client = client
            self.agent.protocol = provider.protocol
            self.agent.context_window = provider.get_context_window()
        await self._broadcast({
            "type": "providers",
            "data": self._build_providers_payload(),
        })
        await self._broadcast(self._model_state())
        await self._refresh_model_catalog()

    # ------------------------------------------------------------------
    # 工作区文件浏览、预览、定位与工作区切换（严格限定在当前工作区内）
    # ------------------------------------------------------------------

    _IGNORED_DIRS = frozenset({
        ".git", ".venv", "venv", "node_modules", "__pycache__",
        ".pytest_cache", ".mypy_cache", ".ruff_cache", ".herocode",
    })

    def _resolve_workspace_file(self, rel_path: str) -> Path | None:
        if not isinstance(rel_path, str) or not rel_path.strip():
            return None
        root = Path(os.getcwd()).resolve()
        candidate = (root / rel_path.strip()).resolve()
        try:
            if not candidate.is_relative_to(root):
                return None
        except AttributeError:
            return None
        if not candidate.is_file():
            return None
        return candidate

    def _record_recent_file(self, raw_path: str) -> None:
        root = Path(os.getcwd()).resolve()
        try:
            candidate = Path(raw_path)
            if not candidate.is_absolute():
                candidate = root / candidate
            rel = candidate.resolve().relative_to(root).as_posix()
        except Exception:
            return
        self._recent_files = [rel] + [p for p in self._recent_files if p != rel][:19]

    def _build_workspace_files(self) -> list[dict[str, Any]]:
        root = Path(os.getcwd()).resolve()
        items: list[dict[str, Any]] = []
        recent_set = set(self._recent_files)
        found: list[tuple[bool, float, str, str]] = []
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = sorted(d for d in dirnames if d not in self._IGNORED_DIRS and not d.startswith("."))
            for fname in filenames:
                if fname == ".DS_Store":
                    continue
                full = Path(dirpath) / fname
                try:
                    rel = full.relative_to(root).as_posix()
                    mtime = full.stat().st_mtime
                except OSError:
                    continue
                found.append((rel in recent_set, mtime, rel, fname))
                if len(found) >= 300:
                    break
            if len(found) >= 300:
                break
        found.sort(key=lambda t: (not t[0], -t[1], t[2]))
        for is_recent, _, rel, fname in found[:120]:
            items.append({
                "path": rel,
                "name": fname,
                "recent": is_recent,
            })
        return items

    async def _handle_read_workspace_file(self, websocket: ServerConnection, rel_path: object) -> None:
        target = self._resolve_workspace_file(rel_path if isinstance(rel_path, str) else "")
        if target is None:
            await websocket.send(json.dumps({
                "type": "file_preview",
                "data": {"error": "文件不存在或不在当前工作区内。"},
            }, ensure_ascii=False))
            return
        try:
            content = target.read_text(encoding="utf-8", errors="replace")
        except OSError:
            await websocket.send(json.dumps({
                "type": "file_preview",
                "data": {"error": "无法读取该文件。"},
            }, ensure_ascii=False))
            return
        truncated = False
        if len(content) > 60000:
            content = content[:60000]
            truncated = True
        root = Path(os.getcwd()).resolve()
        await websocket.send(json.dumps({
            "type": "file_preview",
            "data": {
                "path": target.relative_to(root).as_posix(),
                "name": target.name,
                "content": content,
                "truncated": truncated,
            },
        }, ensure_ascii=False))

    async def _handle_open_in_folder(self, websocket: ServerConnection, rel_path: object) -> None:
        target = self._resolve_workspace_file(rel_path if isinstance(rel_path, str) else "")
        if target is None:
            await websocket.send(json.dumps({
                "type": "error",
                "data": {"message": "无法定位该文件。"},
            }, ensure_ascii=False))
            return
        try:
            if sys.platform == "darwin":
                subprocess.Popen(["open", "-R", str(target)])
            elif sys.platform == "win32":
                subprocess.Popen(["explorer", "/select,", str(target)])
            else:
                subprocess.Popen(["xdg-open", str(target.parent)])
        except Exception:
            await websocket.send(json.dumps({
                "type": "error",
                "data": {"message": "打开系统文件夹失败。"},
            }, ensure_ascii=False))

    async def _handle_open_workspace_folder(self, websocket: ServerConnection, raw_path: object) -> None:
        target = Path(os.getcwd()).resolve()
        if isinstance(raw_path, str) and raw_path.strip():
            candidate = Path(raw_path.strip()).expanduser().resolve()
            if candidate.is_dir():
                target = candidate
        try:
            if sys.platform == "darwin":
                subprocess.Popen(["open", str(target)])
            elif sys.platform == "win32":
                subprocess.Popen(["explorer", str(target)])
            else:
                subprocess.Popen(["xdg-open", str(target)])
        except Exception:
            await websocket.send(json.dumps({
                "type": "error",
                "data": {"message": "打开文件夹失败。"},
            }, ensure_ascii=False))

    async def _handle_rewind_to_user(
        self, websocket: ServerConnection, user_index: object, new_content: object = None
    ) -> None:
        """回退到第 user_index 条（0-based）用户消息之前；若提供 new_content 则从该处重新发送。"""
        if self._streaming or self.conversation is None:
            return
        if not isinstance(user_index, int) or user_index < 0:
            return

        # 定位 conversation.history 中第 user_index 条真实用户消息（排除 tool_results / system_reminder）
        seen_users = 0
        cut_idx: int | None = None
        for i, msg in enumerate(self.conversation.history):
            if msg.role == "user" and isinstance(msg.content, str) and not msg.tool_results:
                if seen_users == user_index:
                    cut_idx = i
                    break
                seen_users += 1

        if cut_idx is None:
            return

        kept = self.conversation.history[:cut_idx]
        self.conversation.history = kept
        self.conversation.baseline_tokens = 0
        self.conversation.anchor_count = 0
        self.conversation.last_input_tokens = 0

        # 同步重写当前会话落盘记录，避免刷新后又冒出旧消息
        if self.session is not None and self.session_manager is not None:
            sid = self.session.session_id
            self.session.close()
            jsonl_path = self.session_manager._sessions_dir / f"{sid}.jsonl"
            meta_path = self.session_manager._sessions_dir / f"{sid}.meta"
            from herocode.memory.session import SessionRecord

            lines: list[str] = []
            for m in kept:
                for rec in SessionRecord.from_message(m):
                    lines.append(rec.to_jsonl())
            jsonl_path.write_text(("\n".join(lines) + "\n") if lines else "", encoding="utf-8")
            meta = self.session.meta
            meta.message_count = len(kept)
            meta.title = next(
                (m.content[:50] for m in kept if m.role == "user" and isinstance(m.content, str) and m.content),
                "",
            )
            meta.save(meta_path)
            resumed = self.session_manager.resume(sid)
            if resumed is not None:
                self.session = resumed.session

        await self._broadcast({"type": "clear", "data": None})
        await self._broadcast({
            "type": "connected",
            "data": {
                "session": self.session_id,
                "cwd": os.getcwd(),
                "cwdName": Path(os.getcwd()).name or "workspace",
            },
        })
        for ws_conn in list(self._connections):
            try:
                await self._replay_current_conversation(ws_conn)
            except Exception:
                pass
        await self._broadcast({
            "type": "sessions",
            "data": self._build_session_list(),
        })

        if isinstance(new_content, str) and new_content.strip():
            await self._broadcast({"type": "replay_user", "data": {"content": new_content.strip()}})
            asyncio.create_task(self._handle_user_message(new_content.strip()))

    async def _handle_delete_session(self, websocket: ServerConnection, session_id: object) -> None:
        if self._streaming or self.session_manager is None or not isinstance(session_id, str) or not session_id:
            return
        self.session_manager.delete(session_id)
        if self.session_id == session_id:
            await self._new_session(websocket)
        else:
            await self._broadcast({
                "type": "sessions",
                "data": self._build_session_list(),
            })

    def _open_native_folder_dialog(self) -> tuple[bool, str]:
        """跨平台调用系统原生文件夹选择对话框。返回 (是否可用, 选中的路径)。"""
        try:
            if sys.platform == "darwin":
                proc = subprocess.run(
                    ["osascript", "-e", 'POSIX path of (choose folder with prompt "选择工作区")'],
                    capture_output=True,
                    text=True,
                    timeout=120,
                )
                if proc.returncode == 0:
                    return True, proc.stdout.strip()
                # 用户点取消也算对话框可用，只是没选路径
                return True, ""
            if sys.platform == "win32":
                ps_script = (
                    "Add-Type -AssemblyName System.Windows.Forms; "
                    "$f = New-Object System.Windows.Forms.FolderBrowserDialog; "
                    "$f.Description = '选择工作区'; "
                    "if ($f.ShowDialog() -eq [System.Windows.Forms.DialogResult]::OK) { $f.SelectedPath }"
                )
                proc = subprocess.run(
                    ["powershell", "-NoProfile", "-Command", ps_script],
                    capture_output=True,
                    text=True,
                    timeout=120,
                )
                if proc.returncode == 0:
                    return True, proc.stdout.strip()
                return True, ""
            # Linux 等平台回退到标准库 tkinter
            import tkinter as tk
            from tkinter import filedialog

            root = tk.Tk()
            root.withdraw()
            root.attributes("-topmost", True)
            chosen = filedialog.askdirectory(title="选择工作区")
            root.destroy()
            return True, chosen or ""
        except Exception:
            return False, ""

    async def _handle_pick_workspace_native(self, websocket: ServerConnection) -> None:
        if self._streaming:
            await websocket.send(json.dumps({
                "type": "workspace_error",
                "data": {"message": "请等当前回复结束后再切换工作区。"},
            }, ensure_ascii=False))
            return
        available, chosen = await asyncio.to_thread(self._open_native_folder_dialog)
        if not available:
            await websocket.send(json.dumps({
                "type": "native_picker_unavailable",
                "data": {},
            }, ensure_ascii=False))
            return
        if chosen:
            await self._handle_switch_workspace(websocket, chosen)

    async def _handle_browse_dirs(self, websocket: ServerConnection, raw_path: object) -> None:
        base = Path(os.getcwd()).resolve()
        if isinstance(raw_path, str) and raw_path.strip():
            candidate = Path(raw_path.strip()).expanduser().resolve()
            if candidate.is_dir():
                base = candidate
        dirs: list[dict[str, str]] = []
        try:
            for entry in sorted(base.iterdir(), key=lambda p: p.name.lower()):
                if entry.is_dir() and not entry.name.startswith("."):
                    dirs.append({"name": entry.name, "path": str(entry)})
        except OSError:
            pass
        parent = str(base.parent) if base.parent != base else ""
        await websocket.send(json.dumps({
            "type": "dir_listing",
            "data": {
                "current": str(base),
                "currentName": base.name or str(base),
                "parent": parent,
                "dirs": dirs[:80],
            },
        }, ensure_ascii=False))

    async def _handle_switch_workspace(self, websocket: ServerConnection, raw_path: object) -> None:
        if self._streaming:
            await websocket.send(json.dumps({
                "type": "workspace_error",
                "data": {"message": "请等当前回复结束后再切换工作区。"},
            }, ensure_ascii=False))
            return
        if not isinstance(raw_path, str) or not raw_path.strip():
            await websocket.send(json.dumps({
                "type": "workspace_error",
                "data": {"message": "请选择有效的文件夹路径。"},
            }, ensure_ascii=False))
            return
        target = Path(raw_path.strip()).expanduser().resolve()
        if not target.is_dir():
            await websocket.send(json.dumps({
                "type": "workspace_error",
                "data": {"message": "目标目录不存在。"},
            }, ensure_ascii=False))
            return
        os.chdir(target)
        work_dir = str(target)
        self._recent_files = []
        if self.session is not None:
            self.session.close()
        self.memory_manager = MemoryManager(work_dir)
        self.session_manager = SessionManager(work_dir)
        self.session = self.session_manager.create()
        self.session_id = self.session.session_id
        self.conversation = ConversationManager()
        if self.agent is not None:
            self.agent.work_dir = work_dir
            self.agent.session_id = self.session_id
            self.agent.memory_manager = self.memory_manager
            self.agent.clear_active_skills()
            if getattr(self.agent, "permission_checker", None) is not None:
                self.agent.permission_checker.sandbox = PathSandbox(work_dir)
                self.agent.permission_checker.rule_engine = RuleEngine(
                    user_rules_path=Path.home() / ".herocode" / "permissions.yaml",
                    project_rules_path=target / ".herocode" / "permissions.yaml",
                    local_rules_path=target / ".herocode" / "permissions.local.yaml",
                )
        await self._broadcast({"type": "clear", "data": None})
        await self._broadcast({
            "type": "connected",
            "data": {
                "session": self.session_id,
                "cwd": work_dir,
                "cwdName": target.name or work_dir,
            },
        })
        await self._broadcast({
            "type": "sessions",
            "data": self._build_session_list(),
        })
        await self._broadcast({
            "type": "workspace_files",
            "data": self._build_workspace_files(),
        })
        await websocket.send(json.dumps({
            "type": "workspace_switched",
            "data": {"cwdName": target.name or work_dir},
        }, ensure_ascii=False))

    def _build_command_list(self) -> list[dict[str, str]]:
        """构建命令列表，推送给前端用于斜杠命令菜单。"""
        result = []
        for cmd in self.command_registry.list_commands():
            result.append({
                "name": cmd.name,
                "description": cmd.description,
            })
        return result

    async def _broadcast(self, msg: dict[str, Any]) -> None:
        """向所有已连接的 WebSocket 客户端广播消息。"""
        if not self._connections:
            return
        data = json.dumps(msg, ensure_ascii=False)
        # 复制集合避免迭代中修改
        closed = []
        for ws in list(self._connections):
            try:
                await ws.send(data)
            except websockets.ConnectionClosed:
                closed.append(ws)
            except Exception:
                closed.append(ws)
        for ws in closed:
            self._connections.discard(ws)
