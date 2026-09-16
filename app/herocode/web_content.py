
# Remote 模式的 Web 前端 HTML。
# Web UI 静态 HTML。

INDEX_HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>HeroCode</title>
<style>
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
</style>
</head>
<body>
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
</div>
<script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
<script>
const messagesEl = document.getElementById('messages');
const inputEl = document.getElementById('input');
const sendBtn = document.getElementById('send-btn');
const connStatus = document.getElementById('conn-status');
const tokenInfo = document.getElementById('token-info');
const slashMenu = document.getElementById('slash-menu');
const modelSelect = document.getElementById('model-select');
const modelRetry = document.getElementById('model-retry');
const modelStatus = document.getElementById('model-status');
const reasoningSelect = document.getElementById('reasoning-select');
const permissionSelect = document.getElementById('permission-select');

let ws = null;
let streaming = false;
let modelState = null;
let modelSelectionPending = false;
let allCommands = [];
let slashCursor = 0;
let slashFiltered = [];
let currentAssistantEl = null;
let currentStreamText = '';
let currentThinkingEl = null;
let currentThinkingText = '';
let autoScroll = true;
let pingTimer = null;
let connectedOnce = false;

// Markdown 渲染配置
if (typeof marked !== 'undefined') {
  marked.setOptions({ breaks: true, gfm: true });
}

function renderMarkdown(text) {
  if (typeof marked !== 'undefined') {
    try { return marked.parse(text); } catch(e) {}
  }
  return escapeHtml(text);
}

function escapeHtml(s) {
  return s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
}

// ── 主题与侧栏 ──
const themeToggle = document.getElementById('theme-toggle');
function applyTheme(theme) {
  document.documentElement.dataset.theme = theme;
  themeToggle.textContent = theme === 'dark' ? '浅色' : '深色';
  try { localStorage.setItem('herocode-theme-v2', theme); } catch (e) {}
}
applyTheme((() => { try { return localStorage.getItem('herocode-theme-v2') || 'dark'; } catch (e) { return 'dark'; } })());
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
document.getElementById('input-plus').addEventListener('click', () => {
  inputEl.value = '/';
  inputEl.focus();
  inputEl.dispatchEvent(new Event('input'));
});

function connect() {
  if (pingTimer) { clearInterval(pingTimer); pingTimer = null; }
  if (ws) { try { ws.onclose = null; ws.close(); } catch(e) {} ws = null; }
  const proto = location.protocol === 'https:' ? 'wss:' : 'ws:';
  ws = new WebSocket(proto + '//' + location.host + '/ws');

  ws.onopen = () => {
    connStatus.innerHTML = '<span class="dot connected"></span>Connected';
    ws.send(JSON.stringify({ type: 'list_models' }));
    updateUI(false);
    // 每 10 秒发一次应用层 ping，防止连接被中间件/浏览器回收
    pingTimer = setInterval(() => {
      if (ws && ws.readyState === WebSocket.OPEN) {
        ws.send(JSON.stringify({ type: 'ping', data: {} }));
      }
    }, 10000);
  };

  ws.onclose = () => {
    connStatus.innerHTML = '<span class="dot disconnected"></span>Reconnecting...';
    modelState = null;
    modelSelectionPending = false;
    streaming = false;
    updateUI(false);
    if (pingTimer) { clearInterval(pingTimer); pingTimer = null; }
    setTimeout(connect, 3000);
  };

  ws.onerror = () => {};

  ws.onmessage = (evt) => {
    const msg = JSON.parse(evt.data);
    handleMessage(msg);
  };
}

function handleMessage(msg) {
  switch (msg.type) {
    case 'connected':
      if (!connectedOnce) {
        addSystem('Session: ' + msg.data.session + ' | CWD: ' + msg.data.cwd);
        const info = document.getElementById('workspace-info');
        if (info) info.textContent = '会话 ' + msg.data.session + '\n' + msg.data.cwd;
        connectedOnce = true;
      }
      break;

    case 'model_selection':
      modelSelectionPending = false;
      if (msg.data.selectionError) addSystem(msg.data.selectionError);
      // Also render the confirmed server state below.
    case 'model_state':
      modelState = msg.data;
      modelSelect.replaceChildren(...modelState.models.map(id => new Option(id, id)));
      modelSelect.value = modelState.active;
      reasoningSelect.value = modelState.reasoningEffort || 'off';
      permissionSelect.value = modelState.permissionMode || 'default';
      modelRetry.hidden = !modelState.catalogError;
      modelStatus.textContent = modelState.loading ? '读取中…' : modelState.catalogError || '';
      updateUI(false);
      break;

    case 'commands':
      allCommands = msg.data || [];
      break;

    case 'system':
      addSystem(msg.data.message);
      break;

    case 'clear':
      messagesEl.innerHTML = '';
      const taskList = document.getElementById('task-list');
      if (taskList) taskList.innerHTML = '<div class="task-empty">还没有任务</div>';
      const taskCount = document.getElementById('task-count');
      if (taskCount) taskCount.textContent = '0';
      addSystem('Conversation cleared.');
      break;

    case 'command_done':
      streaming = false;
      updateUI();
      break;

    case 'replay_user':
      addUser(msg.data.content);
      break;

    case 'replay_assistant': {
      const el = addAssistant('');
      updateAssistant(el, msg.data.content, false);
      break;
    }

    case 'stream_text':
      if (currentThinkingEl) {
        currentThinkingEl.querySelector('.thinking-header span:last-child').textContent = '💭 Thought';
        currentThinkingEl = null;
        currentThinkingText = '';
      }
      if (!currentAssistantEl) {
        currentAssistantEl = addAssistant('');
        currentStreamText = '';
      }
      currentStreamText += msg.data.text;
      updateAssistant(currentAssistantEl, currentStreamText, true);
      break;

    case 'stream_end':
      if (currentAssistantEl) {
        updateAssistant(currentAssistantEl, currentStreamText, false);
      }
      currentAssistantEl = null;
      currentStreamText = '';
      break;

    case 'thinking_text':
      if (!currentThinkingEl) {
        currentThinkingEl = addThinking();
        currentThinkingText = '';
      }
      currentThinkingText += msg.data.text;
      currentThinkingEl.querySelector('.thinking-body').textContent = currentThinkingText;
      break;

    case 'tool_use':
      if (currentThinkingEl) {
        currentThinkingEl.querySelector('.thinking-header span:last-child').textContent = '💭 Thought';
        currentThinkingEl = null;
        currentThinkingText = '';
      }
      addToolUse(msg.data);
      break;

    case 'tool_result':
      updateToolResult(msg.data);
      break;

    case 'permission_request':
      addPermissionDialog(msg.data);
      break;

    case 'ask_user':
      addAskUserDialog(msg.data);
      break;

    case 'turn_complete':
      break;

    case 'loop_complete':
      if (currentAssistantEl) {
        updateAssistant(currentAssistantEl, currentStreamText, false);
        currentAssistantEl = null;
        currentStreamText = '';
      }
      currentThinkingEl = null;
      currentThinkingText = '';
      const el = document.createElement('div');
      el.className = 'done-indicator';
      el.textContent = '✻ Done in ' + msg.data.elapsed.toFixed(1) + 's';
      messagesEl.appendChild(el);
      streaming = false;
      updateUI();
      scrollToBottom();
      break;

    case 'usage':
      tokenInfo.textContent = 'In: ' + formatTokens(msg.data.inputTokens) + ' | Out: ' + formatTokens(msg.data.outputTokens);
      break;

    case 'error':
      addError(msg.data.message);
      streaming = false;
      updateUI();
      break;

    case 'compact':
      addSystem('⟳ ' + msg.data.message);
      break;

    case 'retry':
      addSystem('↻ Retrying: ' + msg.data.reason);
      break;
  }
}

function formatTokens(n) {
  if (n > 1000000) return (n/1000000).toFixed(1) + 'M';
  if (n > 1000) return (n/1000).toFixed(1) + 'K';
  return '' + n;
}

function addUser(text) {
  const div = document.createElement('div');
  div.className = 'msg msg-user';
  div.innerHTML = '<span class="label">❯ </span><span class="content">' + escapeHtml(text) + '</span>';
  messagesEl.appendChild(div);
  addTask(text, div);
  scrollToBottom();
}

function addAssistant(text) {
  const div = document.createElement('div');
  div.className = 'msg msg-assistant';
  div.innerHTML = '<div class="content"></div>';
  messagesEl.appendChild(div);
  scrollToBottom();
  return div;
}

function updateAssistant(el, text, isStreaming) {
  const contentEl = el.querySelector('.content');
  // 检测 <think>...</think> 标签，分离思考内容和正文
  const thinkMatch = text.match(/^<think>([\s\S]*?)<\/think>\s*([\s\S]*)$/);
  if (thinkMatch) {
    const thinkText = thinkMatch[1].trim();
    const bodyText = thinkMatch[2].trim();
    let html = '';
    if (thinkText) {
      html += '<div class="thinking-block">' +
        '<div class="thinking-header" onclick="toggleThinking(this)">' +
          '<span class="icon">▶</span>' +
          '<span>💭 Thought</span>' +
        '</div>' +
        '<div class="thinking-body">' + escapeHtml(thinkText) + '</div>' +
      '</div>';
    }
    if (bodyText) {
      html += renderMarkdown(bodyText);
    }
    if (isStreaming) html += '<span class="cursor">▎</span>';
    contentEl.innerHTML = html;
  } else if (text.startsWith('<think>') && isStreaming) {
    // 思考还没结束，显示为折叠的 thinking 块 + 光标
    const thinkBody = text.replace(/^<think>\s*/, '');
    let html = '<div class="thinking-block">' +
      '<div class="thinking-header" onclick="toggleThinking(this)">' +
        '<span class="icon">▶</span>' +
        '<span>💭 Thinking...</span>' +
      '</div>' +
      '<div class="thinking-body">' + escapeHtml(thinkBody) + '</div>' +
    '</div>';
    html += '<span class="cursor">▎</span>';
    contentEl.innerHTML = html;
  } else {
    let html = renderMarkdown(text);
    if (isStreaming) html += '<span class="cursor">▎</span>';
    contentEl.innerHTML = html;
  }
  scrollToBottom();
}

function addThinking() {
  const div = document.createElement('div');
  div.className = 'thinking-block';
  div.innerHTML =
    '<div class="thinking-header" onclick="toggleThinking(this)">' +
      '<span class="icon">▶</span>' +
      '<span>💭 Thinking...</span>' +
    '</div>' +
    '<div class="thinking-body"></div>';
  messagesEl.appendChild(div);
  scrollToBottom();
  return div;
}

function toggleThinking(header) {
  header.querySelector('.icon').classList.toggle('expanded');
  header.nextElementSibling.classList.toggle('show');
}

function addSystem(text) {
  const div = document.createElement('div');
  div.className = 'msg msg-system';
  div.textContent = text;
  messagesEl.appendChild(div);
  scrollToBottom();
}

function addError(text) {
  const div = document.createElement('div');
  div.className = 'msg msg-error';
  div.textContent = '✖ ' + text;
  messagesEl.appendChild(div);
  scrollToBottom();
}

// 工具调用
const toolElements = {};

function addToolUse(data) {
  const div = document.createElement('div');
  div.className = 'tool-block';

  const argsStr = data.args ? JSON.stringify(data.args, null, 2) : '';
  let argsPreview = '';
  if (data.args) {
    if (data.args.command) argsPreview = data.args.command;
    else if (data.args.file_path) argsPreview = data.args.file_path;
    else if (data.args.pattern) argsPreview = data.args.pattern;
    else if (data.args.path) argsPreview = data.args.path;
  }

  div.innerHTML =
    '<div class="tool-header" onclick="toggleTool(this)">' +
      '<span class="icon">▶</span>' +
      '<span class="name">' + escapeHtml(data.toolName) + '</span>' +
      (argsPreview ? '<span style="color:var(--text-dim);font-size:12px;margin-left:4px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:500px;">' + escapeHtml(argsPreview) + '</span>' : '') +
      '<span class="status loading">⏳ running...</span>' +
    '</div>' +
    '<div class="tool-body">' +
      (argsStr ? '<div style="color:var(--blue);margin-bottom:8px;">Args:\n' + escapeHtml(argsStr) + '</div>' : '') +
      '<div class="tool-output"></div>' +
    '</div>';

  messagesEl.appendChild(div);
  toolElements[data.toolName + '_' + (data.toolId || '')] = div;
  scrollToBottom();
}

function updateToolResult(data) {
  const key = data.toolName + '_' + (data.toolId || '');
  const div = toolElements[key];
  if (div) {
    const statusEl = div.querySelector('.status');
    if (data.isError) {
      statusEl.className = 'status err';
      statusEl.textContent = '✗ ' + data.elapsed.toFixed(1) + 's';
    } else {
      statusEl.className = 'status ok';
      statusEl.textContent = '✓ ' + data.elapsed.toFixed(1) + 's';
    }
    const outputEl = div.querySelector('.tool-output');
    if (data.output) {
      const truncated = data.output.length > 5000 ? data.output.substring(0, 5000) + '\n... (truncated)' : data.output;
      outputEl.textContent = truncated;
    }
    delete toolElements[key];
  } else {
    // 如果没有匹配到，直接创建一个完成的 tool block
    const block = document.createElement('div');
    block.className = 'tool-block';
    const status = data.isError ? '✗' : '✓';
    const statusClass = data.isError ? 'err' : 'ok';
    block.innerHTML =
      '<div class="tool-header" onclick="toggleTool(this)">' +
        '<span class="icon">▶</span>' +
        '<span class="name">' + escapeHtml(data.toolName) + '</span>' +
        '<span class="status ' + statusClass + '">' + status + ' ' + data.elapsed.toFixed(1) + 's</span>' +
      '</div>' +
      '<div class="tool-body">' + escapeHtml(data.output || '') + '</div>';
    messagesEl.appendChild(block);
  }
  scrollToBottom();
}

function toggleTool(header) {
  const icon = header.querySelector('.icon');
  const body = header.nextElementSibling;
  icon.classList.toggle('expanded');
  body.classList.toggle('show');
}

// 权限弹窗
function addPermissionDialog(data) {
  const div = document.createElement('div');
  div.className = 'perm-dialog';
  div.id = 'perm-' + data.id;
  div.innerHTML =
    '<div class="title">🔒 Permission Required: ' + escapeHtml(data.toolName) + '</div>' +
    '<div class="desc">' + escapeHtml(data.description) + '</div>' +
    '<div class="actions">' +
      '<button class="btn-allow" onclick="respondPerm(\'' + data.id + '\', \'allow\')">Allow</button>' +
      '<button class="btn-always" onclick="respondPerm(\'' + data.id + '\', \'allowAlways\')">Allow Always</button>' +
      '<button class="btn-deny" onclick="respondPerm(\'' + data.id + '\', \'deny\')">Deny</button>' +
    '</div>';
  messagesEl.appendChild(div);
  scrollToBottom();
}

function respondPerm(id, response) {
  ws.send(JSON.stringify({ type: 'permission_response', data: { id, response } }));
  const el = document.getElementById('perm-' + id);
  if (el) {
    el.innerHTML = '<div style="color:var(--text-dim)">🔒 Permission: ' + response + '</div>';
  }
}

// Ask User 弹窗
function addAskUserDialog(data) {
  const div = document.createElement('div');
  div.className = 'perm-dialog';
  div.id = 'ask-' + data.id;

  let html = '<div class="title">❓ Question</div>';
  const questions = data.questions || [];
  questions.forEach((q, qi) => {
    html += '<div style="margin-bottom:12px;">';
    html += '<div style="margin-bottom:6px;color:var(--text-bright);">' + escapeHtml(q.question || q.Text || '') + '</div>';
    const options = q.options || q.Options || [];
    options.forEach((opt, oi) => {
      const label = opt.label || opt.Label || '';
      const desc = opt.description || opt.Description || '';
      html += '<label style="display:block;margin:4px 0;cursor:pointer;">' +
        '<input type="radio" name="ask_' + data.id + '_' + qi + '" value="' + escapeHtml(label) + '"> ' +
        '<span style="color:var(--blue)">' + escapeHtml(label) + '</span>' +
        (desc ? ' <span style="color:var(--text-dim);font-size:12px;">— ' + escapeHtml(desc) + '</span>' : '') +
        '</label>';
    });
    // Other 选项
    html += '<label style="display:block;margin:4px 0;cursor:pointer;">' +
      '<input type="radio" name="ask_' + data.id + '_' + qi + '" value="__other__"> ' +
      '<span style="color:var(--text-dim)">Other: </span>' +
      '<input type="text" id="ask_other_' + data.id + '_' + qi + '" style="background:var(--bg-input);color:var(--text);border:1px solid var(--border);border-radius:4px;padding:4px 8px;font-family:inherit;font-size:13px;width:300px;">' +
      '</label>';
    html += '</div>';
  });
  html += '<div class="actions"><button class="btn-allow" onclick="respondAsk(\'' + data.id + '\',' + questions.length + ')">Submit</button></div>';

  div.innerHTML = html;
  messagesEl.appendChild(div);
  scrollToBottom();
}

function respondAsk(id, qCount) {
  const answers = {};
  for (let i = 0; i < qCount; i++) {
    const radios = document.querySelectorAll('input[name="ask_' + id + '_' + i + '"]');
    let val = '';
    radios.forEach(r => {
      if (r.checked) {
        if (r.value === '__other__') {
          val = document.getElementById('ask_other_' + id + '_' + i).value;
        } else {
          val = r.value;
        }
      }
    });
    answers['question_' + i] = val;
  }
  ws.send(JSON.stringify({ type: 'ask_user_response', data: { id, answers } }));
  const el = document.getElementById('ask-' + id);
  if (el) {
    el.innerHTML = '<div style="color:var(--text-dim)">✓ Answered</div>';
  }
}

// 滚动控制
messagesEl.addEventListener('scroll', () => {
  const { scrollTop, scrollHeight, clientHeight } = messagesEl;
  autoScroll = scrollHeight - scrollTop - clientHeight < 60;
});

function scrollToBottom() {
  if (autoScroll) {
    requestAnimationFrame(() => {
      messagesEl.scrollTop = messagesEl.scrollHeight;
    });
  }
}

// 输入处理
function sendMessage() {
  if (slashMenu.classList.contains('show')) { hideSlashMenu(); }
  const text = inputEl.value.trim();
  if (!text || sendBtn.disabled) return;
  addUser(text);
  ws.send(JSON.stringify({ type: 'user_message', data: { content: text } }));
  inputEl.value = '';
  inputEl.style.height = 'auto';
  streaming = true;
  updateUI();
}

function updateUI(focusInput = true) {
  const connected = ws?.readyState === WebSocket.OPEN && modelState !== null;
  const busy = streaming || modelSelectionPending || modelState?.busy;
  sendBtn.disabled = !connected || busy;
  inputEl.disabled = Boolean(busy);
  modelSelect.disabled = !connected || busy || modelState.models.length <= 1;
  modelRetry.disabled = !connected || modelState.loading;
  reasoningSelect.disabled = !connected || busy;
  permissionSelect.disabled = !connected || busy;
  if (focusInput && !busy) inputEl.focus();
}

modelSelect.addEventListener('change', () => {
  if (modelSelect.disabled) return;
  const model = modelSelect.value;
  modelSelectionPending = true;
  updateUI(false);
  ws.send(JSON.stringify({ type: 'select_model', data: { model } }));
});
modelRetry.addEventListener('click', () => {
  ws.send(JSON.stringify({ type: 'list_models' }));
});
reasoningSelect.addEventListener('change', () => {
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

// ── 斜杠命令菜单 ──

function showSlashMenu(filter) {
  const prefix = filter.toLowerCase();
  slashFiltered = allCommands.filter(c => c.name.startsWith(prefix));
  if (slashFiltered.length === 0) { hideSlashMenu(); return; }
  slashCursor = 0;
  renderSlashMenu();
  slashMenu.classList.add('show');
}

function hideSlashMenu() {
  slashMenu.classList.remove('show');
  slashFiltered = [];
  slashCursor = 0;
}

function renderSlashMenu() {
  slashMenu.innerHTML = slashFiltered.map((c, i) =>
    '<div class="slash-item' + (i === slashCursor ? ' active' : '') + '" data-idx="' + i + '">' +
      '<span class="cmd-name">/' + escapeHtml(c.name) + '</span>' +
      '<span class="cmd-desc">' + escapeHtml(c.description) + '</span>' +
    '</div>'
  ).join('');
  // 点击选中
  slashMenu.querySelectorAll('.slash-item').forEach(el => {
    el.addEventListener('mousedown', (e) => {
      e.preventDefault();
      const idx = parseInt(el.dataset.idx);
      selectSlashItem(idx);
    });
  });
  // 滚动到当前高亮项
  const activeEl = slashMenu.querySelector('.active');
  if (activeEl) activeEl.scrollIntoView({ block: 'nearest' });
}

function selectSlashItem(idx) {
  const cmd = slashFiltered[idx];
  if (!cmd) return;
  inputEl.value = '/' + cmd.name + ' ';
  hideSlashMenu();
  inputEl.focus();
}

inputEl.addEventListener('keydown', (e) => {
  // Let the input method finish composing Chinese before handling shortcuts.
  if (e.isComposing || e.keyCode === 229) return;
  if (slashMenu.classList.contains('show')) {
    if (e.key === 'ArrowDown') {
      e.preventDefault();
      slashCursor = Math.min(slashCursor + 1, slashFiltered.length - 1);
      renderSlashMenu();
      return;
    }
    if (e.key === 'ArrowUp') {
      e.preventDefault();
      slashCursor = Math.max(slashCursor - 1, 0);
      renderSlashMenu();
      return;
    }
    if (e.key === 'Tab' || (e.key === 'Enter' && !e.shiftKey)) {
      e.preventDefault();
      selectSlashItem(slashCursor);
      return;
    }
    if (e.key === 'Escape') {
      e.preventDefault();
      hideSlashMenu();
      return;
    }
  }
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
});

inputEl.addEventListener('input', () => {
  inputEl.style.height = 'auto';
  inputEl.style.height = Math.min(inputEl.scrollHeight, 200) + 'px';

  const val = inputEl.value;
  // 检测是否在输入斜杠命令
  if (val.startsWith('/') && !val.includes('\n')) {
    const prefix = val.substring(1).split(' ')[0];
    if (!val.includes(' ')) {
      showSlashMenu(prefix);
    } else {
      hideSlashMenu();
    }
  } else {
    hideSlashMenu();
  }
});

sendBtn.addEventListener('click', sendMessage);

// 启动
connect();
updateUI(false);
inputEl.focus();
</script>
</body>
</html>"""
