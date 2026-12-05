"""Enhance the bundled HeroCode remote UI without touching the upstream project.

Adds: light/dark theme toggle, workspace/task sidebar, bottom model selector.
Idempotent: safe to run on every rebuild.
"""
from pathlib import Path
import sys

root = Path(sys.argv[1])
path = root / "herocode/web_content.py"
s = path.read_text(encoding="utf-8")

if "data-theme" in s and "task-list" in s:
    print("ui patch already applied")
    raise SystemExit(0)


def replace_once(old: str, new: str, label: str) -> None:
    global s
    count = s.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected 1 anchor, got {count}")
    s = s.replace(old, new, 1)


old_root = """:root {
  --bg: #1a1b26;
  --bg-surface: #24283b;
  --bg-input: #1f2335;
  --text: #c0caf5;
  --text-dim: #565f89;
  --text-bright: #e0e6ff;
  --accent: #bb9af7;
  --accent-dim: #7c6da4;
  --green: #9ece6a;
  --red: #f7768e;
  --yellow: #e0af68;
  --blue: #7aa2f7;
  --border: #3b4261;
  --tool-bg: #1f2335;
  --code-bg: #16161e;
}"""
new_root = """:root {
  --bg: #12131c;
  --bg-surface: #1c1e2b;
  --bg-elevated: #242737;
  --bg-input: #191b27;
  --text: #c8d0f0;
  --text-dim: #7881a8;
  --text-bright: #eef2ff;
  --accent: #9d8cf0;
  --accent-dim: #6d5db8;
  --accent-soft: rgba(157,140,240,0.14);
  --green: #7ed291;
  --red: #f2778e;
  --yellow: #e6b86a;
  --blue: #79a9f7;
  --border: #2e3247;
  --tool-bg: #191b27;
  --code-bg: #0f1017;
}
:root[data-theme="light"] {
  --bg: #f6f7fb;
  --bg-surface: #ffffff;
  --bg-elevated: #eef1f8;
  --bg-input: #ffffff;
  --text: #2b3048;
  --text-dim: #6b7392;
  --text-bright: #141728;
  --accent: #5b4bc4;
  --accent-dim: #8c82d4;
  --accent-soft: rgba(91,75,196,0.10);
  --green: #238045;
  --red: #c33d55;
  --yellow: #a16a18;
  --blue: #2f6fd0;
  --border: #dcdff0;
  --tool-bg: #f2f4fa;
  --code-bg: #eef0f7;
}"""
replace_once(old_root, new_root, "theme variables")

old_app = "#app { display: flex; flex-direction: column; height: 100vh; max-width: 960px; margin: 0 auto; }"
new_app = """#app { display: flex; flex-direction: column; height: 100vh; }

/* 工作区：侧栏 + 对话 */
#workspace { flex: 1; display: flex; min-height: 0; }
#sidebar {
  width: 264px; flex-shrink: 0; background: var(--bg-surface);
  border-right: 1px solid var(--border); padding: 18px 14px;
  overflow-y: auto;
}
#sidebar::-webkit-scrollbar { width: 6px; }
#sidebar::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }
.side-brand { color: var(--text-dim); font-size: 11px; letter-spacing: 1.5px; margin-bottom: 8px; }
.side-meta {
  color: var(--text); font-size: 12px; line-height: 1.6;
  word-break: break-all; padding: 10px; border-radius: 8px;
  background: var(--bg-elevated); border: 1px solid var(--border);
}
.side-section { margin-top: 22px; }
.side-title {
  display: flex; justify-content: space-between; align-items: center;
  color: var(--text-dim); font-size: 11px; letter-spacing: 1px;
  text-transform: uppercase; margin-bottom: 10px;
}
.side-title span {
  background: var(--accent-soft); color: var(--accent);
  border-radius: 10px; padding: 1px 7px; font-size: 11px;
}
#task-list { display: flex; flex-direction: column; gap: 4px; }
.task-item {
  display: flex; align-items: flex-start; gap: 8px; width: 100%;
  background: transparent; color: var(--text); border: 1px solid transparent;
  border-radius: 6px; padding: 7px 8px; text-align: left;
  font: inherit; font-size: 12px; line-height: 1.45; cursor: pointer;
}
.task-item:hover { background: var(--bg-elevated); border-color: var(--border); }
.task-item .task-dot {
  width: 6px; height: 6px; border-radius: 50%; background: var(--accent);
  margin-top: 6px; flex-shrink: 0;
}
.task-empty { color: var(--text-dim); font-size: 12px; padding: 6px 8px; }
.quick-cmd {
  display: block; width: 100%; text-align: left; margin-bottom: 4px;
  background: transparent; color: var(--text); border: 1px solid transparent;
  border-radius: 6px; padding: 6px 8px; font: inherit; font-size: 12px;
  cursor: pointer;
}
.quick-cmd:hover { background: var(--bg-elevated); border-color: var(--border); color: var(--accent); }

/* 底部输入与模型控制 */
#composer { flex-shrink: 0; border-top: 1px solid var(--border); background: var(--bg); }
#composer-tools {
  display: flex; align-items: center; justify-content: space-between;
  gap: 12px; padding: 8px 16px 0; font-size: 12px; color: var(--text-dim);
}
#composer-hint { white-space: nowrap; }
#theme-toggle {
  background: var(--bg-elevated); color: var(--text); border: 1px solid var(--border);
  border-radius: 6px; padding: 4px 10px; font: inherit; font-size: 12px; cursor: pointer;
}
#theme-toggle:hover { border-color: var(--accent); color: var(--accent); }"""
replace_once(old_app, new_app, "layout css")

old_body = """<body>
<div id="app">
  <div id="status-bar">
    <span class="brand">⚡ HeroCode Remote</span>
    <div class="info">
      <span id="conn-status"><span class="dot disconnected"></span>Connecting...</span>
      <div id="model-controls">
        <label for="model-select">模型</label>
        <select id="model-select" disabled><option>连接中…</option></select>
        <button id="model-retry" type="button" title="重新读取模型列表" hidden>重试</button>
        <span id="model-status" role="status"></span>
      </div>
      <span id="token-info"></span>
    </div>
  </div>
  <div id="messages"></div>
  <div id="input-area" style="position:relative;">
    <div id="slash-menu"></div>
    <textarea id="input" placeholder="Send a message... (Enter to send, Shift+Enter for newline)" rows="1"></textarea>
    <button id="send-btn">Send</button>
  </div>
</div>"""
new_body = """<body>
<div id="app">
  <div id="status-bar">
    <span class="brand">◆ HeroCode</span>
    <div class="info">
      <span id="conn-status"><span class="dot disconnected"></span>Connecting...</span>
      <span id="token-info"></span>
      <button id="theme-toggle" type="button" title="切换深浅主题">浅色</button>
    </div>
  </div>
  <div id="workspace">
    <aside id="sidebar">
      <div class="side-brand">WORKSPACE</div>
      <div id="workspace-info" class="side-meta">连接中…</div>
      <div class="side-section">
        <div class="side-title">任务 <span id="task-count">0</span></div>
        <div id="task-list"><div class="task-empty">还没有任务</div></div>
      </div>
      <div class="side-section">
        <div class="side-title">快捷命令</div>
        <button class="quick-cmd" data-cmd="/help">/help&nbsp; 帮助</button>
        <button class="quick-cmd" data-cmd="/tasks">/tasks&nbsp; 任务</button>
        <button class="quick-cmd" data-cmd="/session">/session&nbsp; 会话</button>
        <button class="quick-cmd" data-cmd="/plan">/plan&nbsp; 计划</button>
        <button class="quick-cmd" data-cmd="/clear">/clear&nbsp; 清空</button>
      </div>
    </aside>
    <div id="messages"></div>
  </div>
  <div id="composer">
    <div id="composer-tools">
      <div id="model-controls">
        <label for="model-select">模型</label>
        <select id="model-select" disabled><option>连接中…</option></select>
        <button id="model-retry" type="button" title="重新读取模型列表" hidden>重试</button>
        <span id="model-status" role="status"></span>
      </div>
      <div id="composer-hint">Enter 发送 · Shift+Enter 换行</div>
    </div>
    <div id="input-area" style="position:relative;">
      <div id="slash-menu"></div>
      <textarea id="input" placeholder="给 HeroCode 一个任务…" rows="1"></textarea>
      <button id="send-btn">发送</button>
    </div>
  </div>
</div>"""
replace_once(old_body, new_body, "dom structure")

js_anchor = "function connect() {"
js_new = """// ── 主题与侧栏 ──
const themeToggle = document.getElementById('theme-toggle');
function applyTheme(theme) {
  document.documentElement.dataset.theme = theme;
  themeToggle.textContent = theme === 'dark' ? '浅色' : '深色';
  try { localStorage.setItem('herocode-theme', theme); } catch (e) {}
}
applyTheme((() => { try { return localStorage.getItem('herocode-theme') || 'dark'; } catch (e) { return 'dark'; } })());
themeToggle.addEventListener('click', () => {
  applyTheme(document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark');
});

function addTask(text, target) {
  const list = document.getElementById('task-list');
  const empty = list.querySelector('.task-empty');
  if (empty) empty.remove();
  const item = document.createElement('button');
  item.type = 'button';
  item.className = 'task-item';
  item.title = text;
  item.innerHTML = '<span class="task-dot"></span><span>' + escapeHtml(text.slice(0, 90)) + '</span>';
  item.addEventListener('click', () => {
    if (target && target.scrollIntoView) target.scrollIntoView({ behavior: 'smooth', block: 'center' });
  });
  list.appendChild(item);
  document.getElementById('task-count').textContent = String(list.querySelectorAll('.task-item').length);
}

document.querySelectorAll('.quick-cmd').forEach((btn) => {
  btn.addEventListener('click', () => {
    inputEl.value = btn.dataset.cmd + ' ';
    inputEl.focus();
  });
});

function connect() {"""
replace_once(js_anchor, js_new, "theme js")

old_connected = """      if (!connectedOnce) {
        addSystem('Session: ' + msg.data.session + ' | CWD: ' + msg.data.cwd);
        connectedOnce = true;
      }"""
new_connected = """      if (!connectedOnce) {
        addSystem('Session: ' + msg.data.session + ' | CWD: ' + msg.data.cwd);
        const info = document.getElementById('workspace-info');
        if (info) info.textContent = '会话 ' + msg.data.session + '\\n' + msg.data.cwd;
        connectedOnce = true;
      }"""
replace_once(old_connected, new_connected, "workspace info")

old_clear = """      messagesEl.innerHTML = '';
      addSystem('Conversation cleared.');"""
new_clear = """      messagesEl.innerHTML = '';
      const taskList = document.getElementById('task-list');
      if (taskList) taskList.innerHTML = '<div class="task-empty">还没有任务</div>';
      const taskCount = document.getElementById('task-count');
      if (taskCount) taskCount.textContent = '0';
      addSystem('Conversation cleared.');"""
replace_once(old_clear, new_clear, "clear tasks")

old_adduser = """  div.innerHTML = '<span class="label">❯ </span><span class="content">' + escapeHtml(text) + '</span>';
  messagesEl.appendChild(div);
  scrollToBottom();"""
new_adduser = """  div.innerHTML = '<span class="label">❯ </span><span class="content">' + escapeHtml(text) + '</span>';
  messagesEl.appendChild(div);
  addTask(text, div);
  scrollToBottom();"""
replace_once(old_adduser, new_adduser, "addUser task hook")

path.write_text(s, encoding="utf-8")
print("ui enhancement patch applied")
