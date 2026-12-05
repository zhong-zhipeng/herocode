"""Restyle the bundled HeroCode UI to a clean dark harness layout.

Keeps all existing element IDs and JS protocol wiring.
Idempotent: safe to run on every rebuild.
"""
from pathlib import Path
import re
import sys

root = Path(sys.argv[1])
path = root / "herocode/web_content.py"
s = path.read_text(encoding="utf-8")

if "herocode-style-v2" in s:
    print("theme style patch already applied")
    raise SystemExit(0)

style = """<style>
/* herocode-style-v2 */
* { margin: 0; padding: 0; box-sizing: border-box; }
:root {
  --bg: #17181c;
  --sidebar: #121316;
  --surface: #202126;
  --surface-2: #27292f;
  --bubble: #2a2c33;
  --text: #e7e8eb;
  --text-dim: #8a8e98;
  --text-bright: #ffffff;
  --accent: #7b6cf6;
  --accent-soft: rgba(123,108,246,0.14);
  --green: #66c98a;
  --red: #f0717e;
  --yellow: #e0b069;
  --blue: #7aa7f5;
  --border: #2c2e35;
  --code-bg: #101116;
}
:root[data-theme="light"] {
  --bg: #f5f6f8;
  --sidebar: #eceef2;
  --surface: #ffffff;
  --surface-2: #f1f2f5;
  --bubble: #e9ebf0;
  --text: #252830;
  --text-dim: #6f7480;
  --text-bright: #111318;
  --accent: #5f4fd6;
  --accent-soft: rgba(95,79,214,0.10);
  --green: #238045;
  --red: #c33d55;
  --yellow: #a16a18;
  --blue: #2f6fd0;
  --border: #d9dce4;
  --code-bg: #eef0f4;
}
html, body {
  height: 100%; background: var(--bg); color: var(--text);
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', sans-serif;
  font-size: 13px;
}
button, textarea, select { font-family: inherit; }
button { cursor: pointer; }
button:disabled { cursor: not-allowed; opacity: 0.45; }

#app { display: flex; height: 100vh; overflow: hidden; }

/* 左侧导航 */
#sidebar {
  width: 196px; flex-shrink: 0; background: var(--sidebar);
  border-right: 1px solid var(--border); padding: 14px 10px 10px;
  display: flex; flex-direction: column; min-height: 0;
}
.side-brand {
  display: flex; align-items: center; gap: 8px;
  font-size: 14px; font-weight: 600; color: var(--text-bright);
  padding: 6px 10px 14px;
}
.brand-mark {
  width: 20px; height: 20px; border-radius: 7px;
  background: var(--accent); color: white;
  display: inline-flex; align-items: center; justify-content: center;
  font-size: 12px; font-weight: 700;
}
.nav-group { display: flex; flex-direction: column; gap: 2px; }
.nav-item {
  display: flex; align-items: center; gap: 10px; width: 100%;
  background: transparent; border: 1px solid transparent; color: var(--text);
  border-radius: 8px; padding: 8px 10px; text-align: left; font-size: 13px;
}
.nav-item:hover { background: var(--surface); }
.nav-item.active { background: var(--surface-2); color: var(--text-bright); }
.nav-item .nav-icon {
  width: 16px; text-align: center; color: var(--text-dim); font-size: 13px;
}
.side-label {
  color: var(--text-dim); font-size: 11px; padding: 16px 10px 6px;
}
.side-meta {
  color: var(--text-dim); font-size: 11px; line-height: 1.55;
  word-break: break-all; padding: 8px 10px; margin: 0 4px 8px;
  border-radius: 8px; background: var(--surface); border: 1px solid var(--border);
}
.side-section { margin-top: 10px; min-height: 0; }
.side-title {
  display: flex; justify-content: space-between; align-items: center;
  color: var(--text-dim); font-size: 11px; padding: 8px 10px 6px;
}
.side-title span { color: var(--accent); }
#task-list {
  display: flex; flex-direction: column; gap: 2px;
  max-height: 260px; overflow-y: auto;
}
.task-item {
  display: flex; align-items: center; gap: 8px; width: 100%;
  background: transparent; color: var(--text); border: 1px solid transparent;
  border-radius: 7px; padding: 7px 10px; text-align: left;
  font-size: 12px; line-height: 1.4;
}
.task-item:hover { background: var(--surface); border-color: var(--border); }
.task-item .task-dot {
  width: 5px; height: 5px; border-radius: 50%; background: var(--accent);
  flex-shrink: 0;
}
.task-empty { color: var(--text-dim); font-size: 11px; padding: 6px 10px; }
.side-footer {
  margin-top: auto; padding: 10px; color: var(--text-dim);
  font-size: 11px; border-top: 1px solid var(--border);
}

/* 主区域 */
#main { flex: 1; display: flex; flex-direction: column; min-width: 0; }
#topbar {
  height: 44px; flex-shrink: 0; display: flex; align-items: center;
  justify-content: space-between; padding: 0 18px;
  border-bottom: 1px solid var(--border); color: var(--text-dim); font-size: 12px;
}
#topbar .title { color: var(--text-bright); font-weight: 500; }
#topbar .info { display: flex; align-items: center; gap: 14px; }
.dot { display: inline-block; width: 7px; height: 7px; border-radius: 50%; margin-right: 6px; }
.dot.connected { background: var(--green); }
.dot.disconnected { background: var(--red); }
#theme-toggle {
  background: var(--surface); color: var(--text); border: 1px solid var(--border);
  border-radius: 6px; padding: 4px 9px; font-size: 11px;
}
#theme-toggle:hover { color: var(--accent); border-color: var(--accent); }

#messages {
  flex: 1; overflow-y: auto; padding: 30px 24px 160px;
  scroll-behavior: smooth;
}
#messages::-webkit-scrollbar { width: 6px; }
#messages::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }
#messages > * { max-width: 760px; margin-left: auto; margin-right: auto; }

.msg { margin-bottom: 18px; line-height: 1.65; }
.msg-user { display: flex; justify-content: flex-end; }
.msg-user .label { display: none; }
.msg-user .content {
  background: var(--bubble); color: var(--text-bright);
  border-radius: 12px 12px 4px 12px; padding: 10px 14px;
  max-width: 78%; white-space: pre-wrap;
}
.msg-assistant { display: flex; gap: 10px; }
.msg-assistant::before {
  content: 'H'; flex-shrink: 0; width: 22px; height: 22px; border-radius: 7px;
  background: var(--accent); color: white; font-size: 11px; font-weight: 700;
  display: flex; align-items: center; justify-content: center; margin-top: 2px;
}
.msg-assistant .content { flex: 1; min-width: 0; }
.msg-assistant .content p { margin-bottom: 8px; }
.msg-assistant .content code {
  background: var(--code-bg); padding: 2px 5px; border-radius: 4px; font-size: 12px;
}
.msg-assistant .content pre {
  background: var(--code-bg); border: 1px solid var(--border);
  padding: 12px; border-radius: 8px; margin: 8px 0; overflow-x: auto;
}
.msg-assistant .content pre code { background: none; padding: 0; }
.msg-assistant .content ul, .msg-assistant .content ol { padding-left: 20px; margin: 8px 0; }
.msg-assistant .content li { margin: 3px 0; }
.msg-assistant .content h1, .msg-assistant .content h2, .msg-assistant .content h3 {
  color: var(--text-bright); margin: 12px 0 6px;
}
.msg-assistant .content blockquote {
  border-left: 3px solid var(--accent); padding-left: 12px; color: var(--text-dim); margin: 8px 0;
}
.msg-assistant .content table { border-collapse: collapse; margin: 8px 0; }
.msg-assistant .content th, .msg-assistant .content td {
  border: 1px solid var(--border); padding: 6px 10px; text-align: left;
}
.msg-assistant .content th { background: var(--surface); }
.msg-system { color: var(--text-dim); font-size: 12px; white-space: pre-wrap; }
.msg-error { color: var(--red); }

.tool-block, .thinking-block {
  background: var(--surface); border: 1px solid var(--border);
  border-radius: 8px; margin: 8px 0; overflow: hidden;
}
.tool-header, .thinking-header {
  display: flex; align-items: center; gap: 8px; padding: 8px 12px;
  color: var(--text-dim); font-size: 12px; cursor: pointer; user-select: none;
}
.tool-header:hover, .thinking-header:hover { background: var(--surface-2); }
.tool-header .icon, .thinking-header .icon { transition: transform 0.2s; }
.tool-header .icon.expanded, .thinking-header .icon.expanded { transform: rotate(90deg); }
.tool-header .name { color: var(--blue); }
.tool-header .status { margin-left: auto; font-size: 11px; }
.tool-header .status.ok { color: var(--green); }
.tool-header .status.err { color: var(--red); }
.tool-header .status.loading { color: var(--yellow); }
.tool-body, .thinking-body {
  display: none; padding: 8px 12px; border-top: 1px solid var(--border);
  font-size: 11px; max-height: 260px; overflow-y: auto;
  white-space: pre-wrap; color: var(--text-dim);
}
.tool-body.show, .thinking-body.show { display: block; }
.perm-dialog {
  background: var(--surface); border: 1px solid var(--yellow);
  border-radius: 10px; padding: 14px; margin: 10px 0;
}
.perm-dialog .title { color: var(--yellow); font-weight: 600; margin-bottom: 8px; }
.perm-dialog .desc { color: var(--text); margin-bottom: 12px; font-size: 12px; white-space: pre-wrap; }
.perm-dialog .actions { display: flex; gap: 8px; }
.perm-dialog button {
  padding: 6px 12px; border-radius: 6px; border: 1px solid var(--border);
  background: var(--surface-2); color: var(--text); font-size: 12px;
}
.done-indicator { color: var(--text-dim); font-size: 11px; margin-top: 4px; }

/* 底部输入区 */
#composer { flex-shrink: 0; padding: 0 24px 18px; }
#composer-inner {
  max-width: 760px; margin: 0 auto; background: var(--surface);
  border: 1px solid var(--border); border-radius: 16px; padding: 12px 14px 10px;
}
#input-area { display: flex; align-items: flex-end; gap: 10px; }
#input-area textarea {
  flex: 1; background: transparent; color: var(--text-bright); border: none;
  outline: none; resize: none; min-height: 24px; max-height: 180px;
  line-height: 1.5; font-size: 13px; padding: 2px 0;
}
#input-area textarea::placeholder { color: var(--text-dim); }
#input-plus {
  background: var(--surface-2); color: var(--text-dim); border: 1px solid var(--border);
  border-radius: 8px; width: 28px; height: 28px; flex-shrink: 0;
}
#send-btn {
  background: var(--accent); color: white; border: none;
  border-radius: 50%; width: 30px; height: 30px; flex-shrink: 0;
  font-size: 15px; line-height: 1;
}
#send-btn:hover { opacity: 0.9; }
#composer-tools {
  display: flex; align-items: center; flex-wrap: wrap; gap: 10px;
  border-top: 1px solid var(--border); margin-top: 10px; padding-top: 9px;
  font-size: 11px; color: var(--text-dim);
}
#model-controls { display: flex; align-items: center; gap: 6px; }
#model-select, #model-retry, #reasoning-select, #permission-select {
  background: transparent; color: var(--text); border: 1px solid var(--border);
  border-radius: 6px; padding: 3px 6px; font-size: 11px;
}
#model-select:disabled, #reasoning-select:disabled, #permission-select:disabled { color: var(--text-dim); }
#model-status { color: var(--yellow); }
#composer-hint { margin-left: auto; white-space: nowrap; }

#slash-menu {
  display: none; position: absolute; bottom: 100%; left: 40px; right: 40px;
  background: var(--surface-2); border: 1px solid var(--border);
  border-radius: 10px; max-height: 240px; overflow-y: auto; z-index: 20;
}
#slash-menu.show { display: block; }
.slash-item {
  display: flex; flex-direction: column; gap: 2px; padding: 8px 12px;
}
.slash-item:hover, .slash-item.active { background: var(--accent-soft); }
.slash-item .cmd-name { color: var(--accent); }
.slash-item .cmd-desc { color: var(--text-dim); font-size: 11px; }
.cursor { animation: blink 1s step-end infinite; }
@keyframes blink { 50% { opacity: 0; } }
</style>"""

body = """<body>
<div id="app">
  <aside id="sidebar">
    <div class="side-brand"><span class="brand-mark">H</span> HeroCode</div>
    <div class="side-label">快捷命令</div>
    <div class="nav-group">
      <button class="nav-item quick-cmd" data-cmd="/help"><span class="nav-icon">›</span> /help 帮助</button>
      <button class="nav-item quick-cmd" data-cmd="/tasks"><span class="nav-icon">›</span> /tasks 任务</button>
      <button class="nav-item quick-cmd" data-cmd="/session"><span class="nav-icon">›</span> /session 会话</button>
      <button class="nav-item quick-cmd" data-cmd="/plan"><span class="nav-icon">›</span> /plan 计划</button>
      <button class="nav-item quick-cmd" data-cmd="/clear"><span class="nav-icon">›</span> /clear 清空</button>
    </div>
    <div class="side-label">工作区</div>
    <div id="workspace-info" class="side-meta">连接中…</div>
    <div class="side-section">
      <div class="side-title">最近任务 <span id="task-count">0</span></div>
      <div id="task-list"><div class="task-empty">还没有任务</div></div>
    </div>
    <div class="side-footer">本机运行 · 数据不上传</div>
  </aside>

  <div id="main">
    <div id="topbar">
      <span class="title">新任务</span>
      <div class="info">
        <span id="conn-status"><span class="dot disconnected"></span>Connecting...</span>
        <span id="token-info"></span>
        <button id="theme-toggle" type="button" title="切换深浅主题">浅色</button>
      </div>
    </div>

    <div id="messages"></div>

    <div id="composer">
      <div id="composer-inner">
        <div id="input-area" style="position:relative;">
          <button id="input-plus" type="button" title="快捷命令">+</button>
          <div id="slash-menu"></div>
          <textarea id="input" placeholder="给 HeroCode 一个任务…" rows="1"></textarea>
          <button id="send-btn" type="button" title="发送">↑</button>
        </div>
        <div id="composer-tools">
          <div id="model-controls">
            <select id="model-select" disabled><option>连接中…</option></select>
            <button id="model-retry" type="button" title="重新读取模型列表" hidden>重试</button>
            <span id="model-status" role="status"></span>
          </div>
          <label for="reasoning-select">推理</label>
          <select id="reasoning-select">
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
          <span id="composer-hint">Enter 发送 · Shift+Enter 换行</span>
        </div>
      </div>
    </div>
  </div>
</div>"""

s, n = re.subn(r"<style>[\s\S]*?</style>", style, s, count=1)
if n != 1:
    raise SystemExit("style block not found")
s, n = re.subn(r"<body>[\s\S]*?(?=<script src=)", body + "\n", s, count=1)
if n != 1:
    raise SystemExit("body block not found")

# 使用新的主题存储键，避免旧版浅色选择覆盖新的默认深色样式。
s = s.replace("'herocode-theme'", "'herocode-theme-v2'")
s = s.replace("<title>HeroCode Remote</title>", "<title>HeroCode</title>")

plus_anchor = """document.querySelectorAll('.quick-cmd').forEach((btn) => {
  btn.addEventListener('click', () => {
    inputEl.value = btn.dataset.cmd + ' ';
    inputEl.focus();
  });
});
"""
plus_new = plus_anchor + """document.getElementById('input-plus').addEventListener('click', () => {
  inputEl.value = '/';
  inputEl.focus();
  inputEl.dispatchEvent(new Event('input'));
});
"""
if plus_anchor not in s:
    raise SystemExit("quick command anchor not found")
s = s.replace(plus_anchor, plus_new, 1)

path.write_text(s, encoding="utf-8")
print("theme style patch applied")
