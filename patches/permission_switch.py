"""Add a live permission-mode switch to the bundled HeroCode remote UI.

Modes come from herocode.permissions.PermissionMode:
default / acceptEdits / plan / bypassPermissions
Idempotent: safe to run on every rebuild.
"""
from pathlib import Path
import sys

root = Path(sys.argv[1])
files = {
    "remote": root / "herocode/remote.py",
    "web": root / "herocode/web_content.py",
}


def edit(name, old, new, label):
    p = files[name]
    s = p.read_text(encoding="utf-8")
    if new in s:
        return
    count = s.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected 1 anchor in {name}, got {count}")
    p.write_text(s.replace(old, new, 1), encoding="utf-8")


if 'id="permission-select"' in files["web"].read_text(encoding="utf-8"):
    print("permission switch patch already applied")
    raise SystemExit(0)

# 1. Expose current permission mode in model_state
edit(
    "remote",
    '                "reasoningEffort": getattr(self._active_provider, "reasoning_effort", "off"),\n',
    '                "reasoningEffort": getattr(self._active_provider, "reasoning_effort", "off"),\n'
    '                "permissionMode": (\n'
    '                    self.agent.permission_mode.value if self.agent else PermissionMode.DEFAULT.value\n'
    '                ),\n',
    "model_state field",
)

# 2. Handle live mode switching
edit(
    "remote",
    """                elif msg_type == "set_reasoning_effort":
                    await self._select_reasoning_effort(websocket, data.get("effort"))
""",
    """                elif msg_type == "set_reasoning_effort":
                    await self._select_reasoning_effort(websocket, data.get("effort"))

                elif msg_type == "set_permission_mode":
                    await self._select_permission_mode(websocket, data.get("mode"))
""",
    "message handler",
)

edit(
    "remote",
    "    async def _select_reasoning_effort(self, websocket, effort: object) -> None:\n",
    """    async def _select_permission_mode(self, websocket, mode: object) -> None:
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
""",
    "remote method",
)

# 3. UI selector in bottom composer
edit(
    "web",
    """      <select id="reasoning-select">
        <option value="off">关闭</option>
        <option value="low">低</option>
        <option value="high">高</option>
        <option value="max">最大</option>
      </select>
""",
    """      <select id="reasoning-select">
        <option value="off">关闭</option>
        <option value="low">低</option>
        <option value="high">高</option>
        <option value="max">最大</option>
      </select>
      <label for="permission-select">权限</label>
      <select id="permission-select">
        <option value="default">默认</option>
        <option value="acceptEdits">接受编辑</option>
        <option value="plan">计划</option>
        <option value="bypassPermissions">完全访问</option>
      </select>
""",
    "ui selector",
)

edit(
    "web",
    "const reasoningSelect = document.getElementById('reasoning-select');\n",
    "const reasoningSelect = document.getElementById('reasoning-select');\n"
    "const permissionSelect = document.getElementById('permission-select');\n",
    "ui const",
)

edit(
    "web",
    "      reasoningSelect.value = modelState.reasoningEffort || 'off';\n",
    "      reasoningSelect.value = modelState.reasoningEffort || 'off';\n"
    "      permissionSelect.value = modelState.permissionMode || 'default';\n",
    "ui state sync",
)

edit(
    "web",
    "  reasoningSelect.disabled = !connected || busy;\n",
    "  reasoningSelect.disabled = !connected || busy;\n"
    "  permissionSelect.disabled = !connected || busy;\n",
    "ui disabled",
)

edit(
    "web",
    """reasoningSelect.addEventListener('change', () => {
  if (reasoningSelect.disabled) return;
  ws.send(JSON.stringify({ type: 'set_reasoning_effort', data: { effort: reasoningSelect.value } }));
});
""",
    """reasoningSelect.addEventListener('change', () => {
  if (reasoningSelect.disabled) return;
  ws.send(JSON.stringify({ type: 'set_reasoning_effort', data: { effort: reasoningSelect.value } }));
});
permissionSelect.addEventListener('change', () => {
  if (permissionSelect.disabled) return;
  const mode = permissionSelect.value;
  if (mode === 'bypassPermissions' && !window.confirm('完全访问会自动允许所有文件写入和命令执行，确定切换吗？')) {
    permissionSelect.value = modelState?.permissionMode || 'default';
    return;
  }
  ws.send(JSON.stringify({ type: 'set_permission_mode', data: { mode } }));
});
""",
    "ui change handler",
)

print("permission switch patch applied")
