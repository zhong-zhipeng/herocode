"""Make HeroCode's OpenAI-compatible client honor config.thinking for DeepSeek.

DeepSeek V4.1 Flash enables thinking by default. The upstream client never
passed `thinking` for openai-compat providers, so a config value of false
silently left thinking enabled and could produce an endless reasoning stream.
Idempotent: safe to apply on every rebuild.
"""
from pathlib import Path
import sys

root = Path(sys.argv[1])
path = root / "herocode/client.py"
s = path.read_text(encoding="utf-8")

if "extra_body[\"thinking\"]" in s:
    print("openai thinking patch already applied")
    raise SystemExit(0)

old_init = """    \"\"\"

    def __init__(self, config: ProviderConfig) -> None:
        self.model = config.model
        self.max_output_tokens = config.get_max_output_tokens()
"""
new_init = """    \"\"\"

    def __init__(self, config: ProviderConfig) -> None:
        self.model = config.model
        self.thinking = config.thinking
        self.max_output_tokens = config.get_max_output_tokens()
"""
count = s.count(old_init)
if count != 1:
    raise SystemExit(f"client.py init: expected 1 anchor, got {count}")
s = s.replace(old_init, new_init, 1)

old_kwargs = """        kwargs: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "max_tokens": self.max_output_tokens,
            "stream": True,
            "stream_options": {"include_usage": True},
        }
        if tools:
"""
new_kwargs = """        kwargs: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "max_tokens": self.max_output_tokens,
            "stream": True,
            "stream_options": {"include_usage": True},
        }
        # DeepSeek V4.1 Flash 默认开启思考；必须显式按配置传，否则
        # thinking:false 形同虚设，复杂任务会一直流 reasoning_content。
        if "deepseek" in self.model.lower():
            extra_body = dict(kwargs.get("extra_body") or {})
            extra_body["thinking"] = {"type": "enabled" if self.thinking else "disabled"}
            kwargs["extra_body"] = extra_body
        if tools:
"""
count = s.count(old_kwargs)
if count != 1:
    raise SystemExit(f"client.py kwargs: expected 1 anchor, got {count}")
s = s.replace(old_kwargs, new_kwargs, 1)

path.write_text(s, encoding="utf-8")
print("openai thinking patch applied")
