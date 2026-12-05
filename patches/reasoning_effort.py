"""Add a live reasoning-effort switch to the bundled HeroCode app.

Values: off / low / high / max. Works for OpenAI-compatible DeepSeek providers.
Idempotent: safe to run on every rebuild.
"""
from pathlib import Path
import sys

root = Path(sys.argv[1])
files = {
    "config": root / "herocode/config.py",
    "validator": root / "herocode/validator.py",
    "client": root / "herocode/client.py",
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


web = files["web"].read_text(encoding="utf-8")
if 'id="reasoning-select"' in web and "reasoningEffort" in files["remote"].read_text(encoding="utf-8"):
    print("reasoning effort patch already applied")
    raise SystemExit(0)

# 1. ProviderConfig field
edit(
    "config",
    "    thinking: bool = False\n",
    '    thinking: bool = False\n    reasoning_effort: str = "off"\n',
    "config field",
)
edit(
    "config",
    "            thinking=p[\"thinking\"],\n",
    "            thinking=p[\"thinking\"],\n            reasoning_effort=p[\"reasoning_effort\"],\n",
    "config construction",
)

# 2. Validator: accept and normalize reasoning_effort
edit(
    "validator",
    """        max_output_tokens = entry.get("max_output_tokens", 0)
""",
    """        reasoning_effort = entry.get("reasoning_effort", "high" if thinking else "off")
        if not isinstance(reasoning_effort, str) or reasoning_effort not in {
            "off", "low", "high", "max"
        }:
            raise ConfigError(
                f"Provider #{i + 1}: reasoning_effort must be off/low/high/max"
            )

        max_output_tokens = entry.get("max_output_tokens", 0)
""",
    "validator field",
)
edit(
    "validator",
    '                "thinking": thinking,\n',
    '                "thinking": thinking,\n                "reasoning_effort": reasoning_effort,\n',
    "validator output",
)

# 3. Client: store and send reasoning_effort
edit(
    "client",
    """    \"\"\"

    def __init__(self, config: ProviderConfig) -> None:
        self.model = config.model
        self.thinking = config.thinking
        self.max_output_tokens = config.get_max_output_tokens()
""",
    """    \"\"\"

    def __init__(self, config: ProviderConfig) -> None:
        self.model = config.model
        self.thinking = config.thinking
        self.reasoning_effort = getattr(config, "reasoning_effort", "off")
        self.max_output_tokens = config.get_max_output_tokens()
""",
    "client init",
)
edit(
    "client",
    """            extra_body["thinking"] = {"type": "enabled" if self.thinking else "disabled"}
            kwargs["extra_body"] = extra_body
""",
    """            effort = getattr(self, "reasoning_effort", "off") or "off"
            if effort == "off":
                extra_body["thinking"] = {"type": "disabled"}
            else:
                extra_body["thinking"] = {"type": "enabled"}
                extra_body["reasoning_effort"] = effort
            kwargs["extra_body"] = extra_body
""",
    "client request",
)

# 4. Remote protocol: expose state and allow live switching
edit(
    "remote",
    '                "catalogError": self._model_catalog_error,\n',
    '                "catalogError": self._model_catalog_error,\n'
    '                "reasoningEffort": getattr(self._active_provider, "reasoning_effort", "off"),\n',
    "remote model_state",
)
edit(
    "remote",
    """                elif msg_type == "select_model":
                    await self._select_model(websocket, data.get("model"))
""",
    """                elif msg_type == "select_model":
                    await self._select_model(websocket, data.get("model"))

                elif msg_type == "set_reasoning_effort":
                    await self._select_reasoning_effort(websocket, data.get("effort"))
""",
    "remote handler",
)
edit(
    "remote",
    "    def _model_state(self) -> dict[str, Any]:\n",
    """    async def _select_reasoning_effort(self, websocket, effort: object) -> None:
        if effort not in ("off", "low", "high", "max"):
            await self._send_model_state(websocket, "推理程度只能是 off / low / high / max")
            return
        if self._streaming or self.agent is None:
            await self._send_model_state(websocket, "请等当前回复结束后再切换推理程度。")
            return
        self._active_provider.thinking = effort != "off"
        self._active_provider.reasoning_effort = effort
        model = self._active_provider.model
        client = create_client(self._active_provider)
        self._model_clients[model] = client
        self.agent.client = client
        await self._broadcast({"type": "reasoning_state", "data": {"effort": effort}})
        await self._broadcast(self._model_state())

    def _model_state(self) -> dict[str, Any]:
""",
    "remote method",
)

# 5. UI: selector in bottom composer + JS wiring
edit(
    "web",
    """        <span id="model-status" role="status"></span>
      </div>
""",
    """        <span id="model-status" role="status"></span>
      </div>
      <label for="reasoning-select">推理</label>
      <select id="reasoning-select">
        <option value="off">关闭</option>
        <option value="low">低</option>
        <option value="high">高</option>
        <option value="max">最大</option>
      </select>
""",
    "ui selector",
)
edit(
    "web",
    "const modelStatus = document.getElementById('model-status');\n",
    "const modelStatus = document.getElementById('model-status');\n"
    "const reasoningSelect = document.getElementById('reasoning-select');\n",
    "ui const",
)
edit(
    "web",
    "      modelSelect.value = modelState.active;\n",
    "      modelSelect.value = modelState.active;\n"
    "      reasoningSelect.value = modelState.reasoningEffort || 'off';\n",
    "ui state sync",
)
edit(
    "web",
    "  modelRetry.disabled = !connected || modelState.loading;\n",
    "  modelRetry.disabled = !connected || modelState.loading;\n"
    "  reasoningSelect.disabled = !connected || busy;\n",
    "ui disabled",
)
edit(
    "web",
    """modelRetry.addEventListener('click', () => {
  ws.send(JSON.stringify({ type: 'list_models' }));
});
""",
    """modelRetry.addEventListener('click', () => {
  ws.send(JSON.stringify({ type: 'list_models' }));
});
reasoningSelect.addEventListener('change', () => {
  if (reasoningSelect.disabled) return;
  ws.send(JSON.stringify({ type: 'set_reasoning_effort', data: { effort: reasoningSelect.value } }));
});
""",
    "ui change handler",
)

print("reasoning effort patch applied")
