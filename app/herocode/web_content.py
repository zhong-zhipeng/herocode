# Remote 模式的单文件离线 Web 前端（零外部依赖、默认浅色）。

INDEX_HTML = r"""<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>HeroCode</title>
<style>
*, *::before, *::after { margin: 0; padding: 0; box-sizing: border-box; }
[hidden] { display: none !important; }

/* ── Design Tokens ── */
:root,
:root[data-theme="light"] {
  --bg: #fcfcfd;
  --sidebar: #f4f4f6;
  --surface: #ffffff;
  --surface-2: rgba(15, 23, 42, 0.045);
  --surface-hover: rgba(15, 23, 42, 0.065);
  --bubble: #f1f2f5;
  --text: #141518;
  --text-2: #4b5563;
  --text-3: #868e96;
  --line: rgba(15, 23, 42, 0.08);
  --line-2: rgba(15, 23, 42, 0.14);
  --code-bg: #f6f7f9;
  --code-head: #eff1f4;
  --primary: #141518;
  --primary-fg: #ffffff;
  --primary-hover: #27272a;
  --accent: #2563eb;
  --accent-bg: rgba(37, 99, 235, 0.08);
  --accent-line: rgba(37, 99, 235, 0.22);
  --green: #16a34a;
  --green-bg: rgba(22, 163, 74, 0.10);
  --red: #dc2626;
  --red-bg: rgba(220, 38, 38, 0.09);
  --amber: #b45309;
  --amber-bg: rgba(217, 119, 6, 0.09);
  --amber-line: rgba(217, 119, 6, 0.30);
  --shadow-card: 0 1px 2px rgba(15, 23, 42, 0.04), 0 8px 24px rgba(15, 23, 42, 0.045);
  --shadow-card-focus: 0 2px 4px rgba(15, 23, 42, 0.05), 0 12px 32px rgba(15, 23, 42, 0.075);
  --shadow-pop: 0 4px 12px rgba(15, 23, 42, 0.06), 0 16px 36px rgba(15, 23, 42, 0.10);
}

:root[data-theme="dark"] {
  --bg: #0e0f11;
  --sidebar: #131417;
  --surface: #181a1e;
  --surface-2: rgba(255, 255, 255, 0.055);
  --surface-hover: rgba(255, 255, 255, 0.08);
  --bubble: #202328;
  --text: #eceef2;
  --text-2: #a1a7b3;
  --text-3: #6e7582;
  --line: rgba(255, 255, 255, 0.08);
  --line-2: rgba(255, 255, 255, 0.15);
  --code-bg: #111216;
  --code-head: #191b20;
  --primary: #eceef2;
  --primary-fg: #0e0f11;
  --primary-hover: #ffffff;
  --accent: #6ea8fe;
  --accent-bg: rgba(110, 168, 254, 0.14);
  --accent-line: rgba(110, 168, 254, 0.28);
  --green: #4ade80;
  --green-bg: rgba(74, 222, 128, 0.12);
  --red: #f87171;
  --red-bg: rgba(248, 113, 113, 0.12);
  --amber: #fbbf24;
  --amber-bg: rgba(251, 191, 36, 0.12);
  --amber-line: rgba(251, 191, 36, 0.30);
  --shadow-card: 0 1px 2px rgba(0, 0, 0, 0.30), 0 10px 28px rgba(0, 0, 0, 0.28);
  --shadow-card-focus: 0 2px 6px rgba(0, 0, 0, 0.38), 0 14px 36px rgba(0, 0, 0, 0.42);
  --shadow-pop: 0 8px 24px rgba(0, 0, 0, 0.42), 0 20px 48px rgba(0, 0, 0, 0.50);
}

/* ── Base ── */
html, body {
  height: 100%;
  background: var(--bg);
  color: var(--text);
  font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
  font-size: 14.5px;
  line-height: 1.55;
  font-feature-settings: "cv02", "cv03", "cv04", "cv11";
  -webkit-font-smoothing: antialiased;
  text-rendering: optimizeLegibility;
}
button, textarea, select, input { font: inherit; color: inherit; }
button { cursor: pointer; background: none; border: none; }
button:disabled, select:disabled, textarea:disabled { cursor: not-allowed; opacity: 0.42; }
::-webkit-scrollbar { width: 5px; height: 5px; }
::-webkit-scrollbar-thumb { background: var(--line-2); border-radius: 99px; }
::-webkit-scrollbar-track { background: transparent; }

.ico { display: inline-flex; align-items: center; justify-content: center; flex-shrink: 0; line-height: 0; }
.ico svg { display: block; width: 15px; height: 15px; stroke: currentColor; fill: none; stroke-width: 1.6; stroke-linecap: round; stroke-linejoin: round; }
.ico.sm svg { width: 14.5px; height: 14.5px; stroke-width: 1.55; }
.ico.brand-ico svg { width: 15px; height: 15px; fill: currentColor; stroke: none; }
.ico.brand-ico.sm svg { width: 14.5px; height: 14.5px; }

/* ── App Shell ── */
#app { display: flex; height: 100vh; overflow: hidden; position: relative; }

/* ── Sidebar ── */
#sidebar {
  width: 260px; flex-shrink: 0; background: var(--sidebar);
  border-right: 1px solid var(--line);
  display: flex; flex-direction: column; min-height: 0;
  padding: 12px 10px 10px; z-index: 30;
  transition: transform 0.2s ease;
}
.brand {
  display: flex; align-items: center; gap: 9px;
  padding: 4px 8px 14px;
  font-size: 14px; font-weight: 600; letter-spacing: -0.02em;
}
.brand svg { width: 24px; height: 24px; flex-shrink: 0; }
.welcome-mark svg, .ai-mark svg { width: 100%; height: 100%; display: block; }
.new-chat-btn {
  display: flex; align-items: center; gap: 8px; width: 100%;
  height: 36px; padding: 0 12px; border-radius: 8px;
  background: var(--surface); border: 1px solid var(--line);
  font-size: 13.5px; font-weight: 500; color: var(--text);
  box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03);
  transition: background 0.14s, border-color 0.14s;
}
.new-chat-btn:hover:not(:disabled) { background: var(--surface-hover); border-color: var(--line-2); }

.side-head {
  display: flex; align-items: center; justify-content: space-between;
  padding: 18px 6px 6px 10px;
}
.side-label { font-size: 11px; font-weight: 500; color: var(--text-3); letter-spacing: 0.02em; }
.side-ico-btn {
  width: 22px; height: 22px; border-radius: 6px;
  display: inline-flex; align-items: center; justify-content: center;
  color: var(--text-3); transition: background 0.12s, color 0.12s;
}
.side-ico-btn:hover { background: var(--surface-hover); color: var(--text); }

#session-list { flex: 1; min-height: 0; overflow-y: auto; display: flex; flex-direction: column; gap: 2px; }
.ws-group { display: flex; flex-direction: column; gap: 1px; margin-bottom: 4px; }
.ws-row {
  display: flex; align-items: center; gap: 6px;
  height: 32px; padding: 0 6px 0 8px; border-radius: 7px;
  color: var(--text-2); font-size: 13.5px; font-weight: 500;
  cursor: pointer; transition: background 0.12s, color 0.12s;
}
.ws-row:hover { background: var(--surface-hover); color: var(--text); }
.ws-row.active { color: var(--text); }
.ws-row-name { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.ws-row-actions { display: flex; align-items: center; gap: 2px; opacity: 0; flex-shrink: 0; transition: opacity 0.12s; }
.ws-row:hover .ws-row-actions { opacity: 1; }
.ws-children { display: flex; flex-direction: column; gap: 1px; padding-left: 14px; }

.session-item {
  display: flex; align-items: center; gap: 6px; width: 100%;
  height: 33px; padding: 0 6px 0 10px; border-radius: 7px;
  text-align: left; font-size: 13.5px; color: var(--text-2);
  transition: background 0.12s, color 0.12s;
}
.session-item:hover { background: var(--surface-hover); color: var(--text); }
.session-item.active { background: var(--surface-2); color: var(--text); font-weight: 500; }
.session-title { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.session-del {
  width: 20px; height: 20px; border-radius: 5px; opacity: 0; flex-shrink: 0;
  display: inline-flex; align-items: center; justify-content: center; color: var(--text-3);
  transition: opacity 0.12s, background 0.12s, color 0.12s;
}
.session-item:hover .session-del { opacity: 1; }
.session-del:hover { background: var(--red-bg); color: var(--red); }
.empty-hint { padding: 6px 10px; font-size: 12px; color: var(--text-3); }

.side-footer { margin-top: auto; padding-top: 8px; border-top: 1px solid var(--line); }
.footer-btn {
  display: flex; align-items: center; gap: 8px; width: 100%;
  height: 32px; padding: 0 10px; border-radius: 7px;
  font-size: 13.5px; color: var(--text-2); transition: background 0.12s, color 0.12s;
}
.footer-btn:hover { background: var(--surface-hover); color: var(--text); }

/* ── Main Area ── */
#main { flex: 1; min-width: 0; display: flex; flex-direction: column; background: var(--bg); }
#topbar {
  height: 48px; flex-shrink: 0; display: flex; align-items: center; justify-content: space-between;
  padding: 0 16px 0 20px; border-bottom: 1px solid var(--line); gap: 12px;
  transition: border-color 0.2s;
}
#main.is-empty #topbar { border-bottom-color: transparent; }
#main.is-empty #chat-title { opacity: 0; pointer-events: none; }
.topbar-left, .topbar-right { display: flex; align-items: center; gap: 6px; min-width: 0; }
.topbar-right { flex-shrink: 0; }
#menu-toggle { display: none; width: 30px; height: 30px; border-radius: 7px; align-items: center; justify-content: center; color: var(--text-2); }
#menu-toggle:hover { background: var(--surface-2); }
#chat-title { font-size: 13px; font-weight: 500; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; transition: opacity 0.15s; }
.status-pill { display: inline-flex; align-items: center; gap: 6px; font-size: 11.5px; color: var(--text-3); margin-right: 4px; }
#main.is-empty .status-pill.ok .status-text { display: none; }
.dot { width: 6px; height: 6px; border-radius: 50%; background: var(--line-2); }
.dot.ok { background: var(--green); }
.dot.err { background: var(--red); }
#token-info { font-size: 11px; color: var(--text-3); padding: 2px 7px; border-radius: 99px; background: var(--surface-2); }
#token-info:empty { display: none; }
.ghost-btn {
  display: inline-flex; align-items: center; justify-content: center; gap: 5px;
  height: 28px; padding: 0 8px; border-radius: 7px;
  font-size: 12px; color: var(--text-3); transition: background 0.12s, color 0.12s;
}
.ghost-btn:hover { background: var(--surface-2); color: var(--text); }

/* ── Message Stream ── */
#messages { flex: 1; overflow-y: auto; padding: 24px 24px 36px; }
#main.is-empty #messages { display: flex; flex-direction: column; justify-content: flex-end; padding: 20px 24px 22px; }
#messages-inner { max-width: 820px; width: 100%; margin: 0 auto; display: flex; flex-direction: column; gap: 18px; }

.welcome { text-align: center; display: flex; flex-direction: column; align-items: center; gap: 10px; }
.welcome-mark { width: 48px; height: 48px; margin-bottom: 6px; }
.welcome h1 { font-size: 28px; font-weight: 600; letter-spacing: -0.03em; line-height: 1.25; }
.welcome p { font-size: 14px; color: var(--text-3); }

.msg { line-height: 1.65; }
.msg-user { display: flex; flex-direction: column; align-items: flex-end; gap: 4px; }
.msg-user .content {
  background: var(--bubble); color: var(--text);
  border-radius: 14px 14px 4px 14px; padding: 9px 14px;
  max-width: 78%; white-space: pre-wrap; word-break: break-word;
}
.msg-user-actions {
  display: flex; align-items: center; gap: 2px;
  opacity: 0; transition: opacity 0.14s;
}
.msg-user:hover .msg-user-actions { opacity: 1; }
.msg-act-btn {
  width: 24px; height: 24px; border-radius: 6px;
  display: inline-flex; align-items: center; justify-content: center;
  color: var(--text-3); transition: background 0.12s, color 0.12s;
}
.msg-act-btn:hover { background: var(--surface-2); color: var(--text); }
.msg-edit-card {
  width: min(100%, 620px);
  background: var(--surface); border: 1px solid var(--line-2);
  border-radius: 14px; padding: 12px 14px 10px;
  box-shadow: var(--shadow-card);
  display: flex; flex-direction: column; gap: 10px;
}
.msg-edit-card textarea {
  width: 100%; min-height: 52px; max-height: 220px; resize: none;
  background: transparent; border: none; outline: none;
  font-size: 14.5px; line-height: 1.55; color: var(--text);
}
.msg-edit-foot {
  display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
}
.msg-edit-note {
  display: inline-flex; align-items: center; gap: 5px;
  font-size: 12px; color: var(--text-3);
}
.msg-edit-btns { display: flex; align-items: center; gap: 8px; margin-left: auto; }
.msg-assistant { display: flex; align-items: flex-start; gap: 12px; }
.ai-mark { width: 24px; height: 24px; margin-top: 2px; flex-shrink: 0; }
.msg-assistant .content { flex: 1; min-width: 0; }
.msg-assistant .content > :first-child { margin-top: 0; }
.msg-assistant .content > :last-child { margin-bottom: 0; }
.msg-assistant .content p { margin: 8px 0; }
.msg-assistant .content h1, .msg-assistant .content h2, .msg-assistant .content h3 { font-weight: 600; letter-spacing: -0.015em; margin: 14px 0 6px; line-height: 1.35; }
.msg-assistant .content ul, .msg-assistant .content ol { padding-left: 20px; margin: 8px 0; }
.msg-assistant .content li { margin: 3px 0; }
.msg-assistant .content blockquote { border-left: 2px solid var(--line-2); padding-left: 12px; color: var(--text-2); margin: 10px 0; }
.msg-assistant .content hr { border: none; border-top: 1px solid var(--line); margin: 14px 0; }
.msg-assistant .content a { color: var(--accent); text-decoration: none; }
.msg-assistant .content a:hover { text-decoration: underline; }
.msg-assistant .content code {
  background: var(--code-bg); border: 1px solid var(--line);
  padding: 1px 5px; border-radius: 5px;
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 12.2px;
}
.msg-assistant .content table { border-collapse: collapse; width: 100%; margin: 10px 0; font-size: 12.5px; }
.msg-assistant .content th, .msg-assistant .content td { border: 1px solid var(--line); padding: 6px 10px; text-align: left; }
.msg-assistant .content th { background: var(--surface-2); font-weight: 500; }

.code-block { margin: 10px 0; border: 1px solid var(--line); border-radius: 10px; overflow: hidden; background: var(--code-bg); }
.code-head { display: flex; align-items: center; justify-content: space-between; padding: 5px 10px; background: var(--code-head); border-bottom: 1px solid var(--line); font-size: 11px; color: var(--text-3); }
.copy-btn { display: inline-flex; align-items: center; gap: 4px; padding: 2px 6px; border-radius: 5px; font-size: 11px; color: var(--text-2); }
.copy-btn:hover { background: var(--surface-hover); color: var(--text); }
.code-block pre { padding: 12px 14px; overflow-x: auto; }
.code-block pre code,
.msg-assistant .content pre code,
.turn-final .content pre code { background: none; border: none; padding: 0; font-size: 12.8px; line-height: 1.6; }

.file-pill {
  display: inline-flex; align-items: center; gap: 4px;
  padding: 1px 7px; margin: 0 1px; border-radius: 6px;
  background: var(--accent-bg); border: 1px solid var(--accent-line); color: var(--accent);
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  font-size: 12px; font-weight: 500; vertical-align: baseline;
  transition: background 0.12s;
}
.file-pill:hover { filter: brightness(0.96); }

.msg-system { font-size: 12px; color: var(--text-3); white-space: pre-wrap; }
.msg-error { display: flex; gap: 8px; align-items: flex-start; font-size: 13px; color: var(--red); background: var(--red-bg); border: 1px solid rgba(220,38,38,0.2); border-radius: 10px; padding: 10px 12px; white-space: pre-wrap; }

/* ── Single-Turn Grouping, Thinking & Lightweight Tool Rows ── */
.turn-wrap { display: flex; align-items: flex-start; gap: 12px; }
.turn-content { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 8px; }
.turn-steps-toggle {
  display: inline-flex; align-items: center; gap: 6px; width: fit-content;
  padding: 2px 4px 2px 0; border-radius: 6px;
  font-size: 12.5px; color: var(--text-3); cursor: pointer; user-select: none;
  transition: color 0.12s;
}
.turn-steps-toggle:hover { color: var(--text-2); }
.turn-steps-toggle .chevron { transition: transform 0.16s ease; }
.turn-steps-toggle.expanded .chevron { transform: rotate(90deg); }
.turn-steps-body {
  display: flex; flex-direction: column; gap: 4px;
  padding-left: 12px; border-left: 1.5px solid var(--line);
}
.turn-steps-body.collapsed { display: none; }
.step-note { font-size: 13.5px; line-height: 1.6; color: var(--text-2); }
.step-note p { margin: 2px 0; }
.turn-final { line-height: 1.68; color: var(--text); }
.turn-final > :first-child { margin-top: 0; }
.turn-final > :last-child { margin-bottom: 0; }

.thinking-block { border: 1px solid var(--line); border-radius: 9px; background: var(--surface); overflow: hidden; margin: 2px 0; }
.thinking-header { display: flex; align-items: center; gap: 7px; padding: 6px 10px; font-size: 12.5px; color: var(--text-3); cursor: pointer; user-select: none; }
.thinking-header:hover { background: var(--surface-2); color: var(--text-2); }
.tool-block { border-radius: 7px; overflow: hidden; }
.tool-header { display: flex; align-items: center; gap: 7px; padding: 4px 6px; border-radius: 7px; font-size: 12.5px; color: var(--text-2); cursor: pointer; user-select: none; transition: background 0.12s; }
.tool-header:hover { background: var(--surface-2); }
.chevron { color: var(--text-3); transition: transform 0.16s ease; }
.expanded .chevron { transform: rotate(90deg); }
.thinking-body, .tool-body { display: none; padding: 9px 12px; border-top: 1px solid var(--line); background: var(--code-bg); font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 11.5px; line-height: 1.55; color: var(--text-2); white-space: pre-wrap; word-break: break-word; max-height: 240px; overflow-y: auto; }
.tool-body { border: 1px solid var(--line); border-radius: 8px; margin: 4px 0 6px 18px; }
.thinking-body.show, .tool-body.show { display: block; }
.tool-name { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-weight: 500; color: var(--text); flex-shrink: 0; }
.tool-preview { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; color: var(--text-3); font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 12px; }
.tool-status { display: inline-flex; align-items: center; font-size: 11.5px; flex-shrink: 0; }
.tool-status.loading { color: var(--amber); }
.tool-status.ok { color: var(--green); }
.tool-status.err { color: var(--red); }
.tool-section-label { font-size: 10.5px; font-weight: 600; color: var(--text-3); margin-bottom: 4px; }

.action-card { margin-left: 34px; border: 1px solid var(--amber-line); background: var(--surface); border-radius: 11px; padding: 13px 14px; }
.action-card.resolved { border-color: var(--line); padding: 8px 12px; color: var(--text-3); font-size: 12px; display: flex; align-items: center; gap: 6px; }
.action-title { display: flex; align-items: center; gap: 7px; font-size: 12.5px; font-weight: 600; color: var(--amber); margin-bottom: 8px; }
.action-desc { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 12px; color: var(--text-2); background: var(--code-bg); border: 1px solid var(--line); border-radius: 7px; padding: 8px 10px; margin-bottom: 10px; white-space: pre-wrap; }
.action-buttons { display: flex; flex-wrap: wrap; gap: 8px; }
.done-indicator { padding-left: 34px; display: inline-flex; align-items: center; gap: 5px; font-size: 11.5px; color: var(--text-3); }

/* ── Buttons ── */
.btn-secondary, .btn-primary, .btn-danger {
  padding: 6px 12px; border-radius: 8px; font-size: 13.5px; font-weight: 500;
  border: 1px solid var(--line); background: var(--surface); color: var(--text);
  transition: background 0.12s, border-color 0.12s; white-space: nowrap;
}
.btn-secondary:hover { background: var(--surface-2); border-color: var(--line-2); }
.btn-primary { background: var(--primary); color: var(--primary-fg); border-color: var(--primary); }
.btn-primary:hover { background: var(--primary-hover); }
.btn-danger { color: var(--red); border-color: rgba(220,38,38,0.28); }
.btn-danger:hover { background: var(--red-bg); }

/* ── Composer ── */
#composer { flex-shrink: 0; padding: 8px 24px 16px; }
#main.is-empty #composer { flex: 1.25; display: flex; flex-direction: column; justify-content: flex-start; padding: 0 24px 24px; }
.setup-banner {
  max-width: 820px; width: 100%; margin: 0 auto 10px;
  display: flex; align-items: center; justify-content: space-between; gap: 10px;
  padding: 9px 12px; border-radius: 10px;
  border: 1px solid var(--amber-line); background: var(--amber-bg); color: var(--amber); font-size: 12px;
}
#composer-inner {
  max-width: 820px; width: 100%; margin: 0 auto;
  background: var(--surface); border: 1px solid var(--line);
  border-radius: 22px; padding: 20px 18px 14px 22px;
  box-shadow: var(--shadow-card); position: relative;
  transition: border-color 0.15s, box-shadow 0.15s;
}
#composer-inner:focus-within { border-color: var(--line-2); box-shadow: var(--shadow-card-focus); }
#composer-inner.drag-over { border-color: var(--accent); box-shadow: 0 0 0 3px var(--accent-bg); }
.attach-strip { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 8px; }
.attach-strip:empty { display: none; }
.attach-chip {
  display: inline-flex; align-items: center; gap: 5px;
  padding: 3px 6px 3px 8px; border-radius: 7px;
  background: var(--surface-2); border: 1px solid var(--line);
  font-size: 12px; color: var(--text-2); max-width: 240px;
}
.attach-chip span.name { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.attach-chip button { width: 16px; height: 16px; border-radius: 4px; display: inline-flex; align-items: center; justify-content: center; color: var(--text-3); }
.attach-chip button:hover { background: var(--surface-hover); color: var(--text); }
.qa-badge {
  display: inline-flex; align-items: center; gap: 4px;
  height: 26px; padding: 0 8px; border-radius: 7px;
  background: var(--accent-bg); border: 1px solid var(--accent-line);
  color: var(--accent); font-size: 12px; font-weight: 500;
}
#input {
  width: 100%; display: block; background: transparent; border: none; outline: none; resize: none;
  min-height: 96px; max-height: 220px; font-size: 15px; line-height: 1.6;
}
#main:not(.is-empty) #input { min-height: 36px; }
#input::placeholder { color: var(--text-3); }
#composer-bar { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-top: 12px; flex-wrap: wrap; }
.bar-group { display: flex; align-items: center; gap: 4px; flex-wrap: wrap; }
.bar-group.bar-right { margin-left: auto; }
.chip-btn {
  width: 28px; height: 28px; border-radius: 8px;
  display: inline-flex; align-items: center; justify-content: center;
  color: var(--text-2); transition: background 0.12s, color 0.12s;
}
.chip-btn:hover:not(:disabled) { background: var(--surface-2); color: var(--text); }
.pill-btn {
  display: inline-flex; align-items: center; gap: 6px;
  height: 30px; padding: 0 10px; border-radius: 9px;
  font-size: 13px; font-weight: 500; color: var(--text-2); line-height: 1;
  white-space: nowrap; transition: background 0.12s, color 0.12s;
}
.pill-btn:hover:not(:disabled), .pill-btn[aria-expanded="true"] { background: var(--surface-2); color: var(--text); }
.pill-label { max-width: 180px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; line-height: 1; display: inline-flex; align-items: center; }
.pill-dim { color: var(--text-3); font-weight: 400; line-height: 1; }
.pill-dim:empty { display: none; }
.pill-chev { color: var(--text-3); transition: transform 0.14s; margin-left: -1px; }
.ico.brand-ico svg { transform: translateY(-0.5px); }
.pill-btn[aria-expanded="true"] .pill-chev { transform: rotate(180deg); }

#send-btn {
  width: 34px; height: 34px; border-radius: 50%;
  background: var(--primary); color: var(--primary-fg);
  display: inline-flex; align-items: center; justify-content: center;
  margin-left: 4px; transition: background 0.12s, opacity 0.12s;
}
#send-btn:hover:not(:disabled) { background: var(--primary-hover); }
#send-btn:disabled { opacity: 0.35; }
:root[data-theme="dark"] #send-btn:disabled {
  background: var(--surface-hover);
  color: var(--text-2);
  opacity: 0.78;
}
#send-btn.stop { background: var(--primary); color: var(--primary-fg); }
.composer-hint { max-width: 820px; margin: 8px auto 0; text-align: center; font-size: 11px; color: var(--text-3); }

/* ── Popovers & Menus ── */
.picker { position: relative; display: inline-flex; }
.popover, .ctx-menu, #slash-menu {
  position: absolute; background: var(--surface); border: 1px solid var(--line);
  border-radius: 12px; box-shadow: var(--shadow-pop); padding: 5px; z-index: 60;
}
.popover { bottom: calc(100% + 8px); min-width: 244px; }
.popover.left { left: 0; }
.popover.right { right: 0; }
.ctx-menu { position: fixed; min-width: 164px; z-index: 90; }
.pop-label { font-size: 11px; font-weight: 500; color: var(--text-3); padding: 5px 9px 4px; }
.pop-div { height: 1px; background: var(--line); margin: 5px 4px; }
.pop-item {
  display: flex; align-items: center; justify-content: space-between; gap: 10px; width: 100%;
  padding: 8px 10px; border-radius: 8px; text-align: left; font-size: 13.5px; color: var(--text);
  transition: background 0.1s;
}
.pop-item:hover, .pop-item.active { background: var(--surface-2); }
.pop-item-main { display: flex; flex-direction: column; gap: 1px; min-width: 0; }
.pop-item-row { display: flex; align-items: center; gap: 7px; min-width: 0; }
.pop-item-title { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.pop-item-desc { font-size: 11px; color: var(--text-3); }
.danger-text { color: var(--red); }

.effort-seg { display: grid; grid-template-columns: repeat(4, 1fr); gap: 2px; padding: 2px; margin: 2px 4px 4px; background: var(--surface-2); border-radius: 8px; }
.effort-btn { padding: 5px 4px; border-radius: 6px; font-size: 11.5px; color: var(--text-2); text-align: center; transition: background 0.12s, color 0.12s; }
.effort-btn.active { background: var(--surface); color: var(--text); font-weight: 500; box-shadow: 0 1px 2px rgba(15, 23, 42, 0.08); }
.pop-notice { display: flex; align-items: center; justify-content: space-between; gap: 8px; padding: 4px 9px 2px; font-size: 11px; color: var(--amber); }

/* WorkBuddy 风格二级悬停详情卡与三级子菜单 */
.model-flyout, .flyout-sub {
  position: fixed; background: var(--surface); border: 1px solid var(--line);
  border-radius: 12px; box-shadow: var(--shadow-pop); padding: 6px; z-index: 65;
}
.model-flyout { width: 236px; }
.flyout-head { display: flex; align-items: center; gap: 8px; padding: 7px 9px 8px; }
.flyout-title { font-size: 13px; font-weight: 600; color: var(--text); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.flyout-badge { font-size: 11px; color: var(--text-3); margin-left: auto; flex-shrink: 0; }
.flyout-row { position: relative; }
.flyout-val { display: inline-flex; align-items: center; gap: 4px; font-size: 12px; color: var(--text-3); flex-shrink: 0; }
.flyout-sub { min-width: 132px; z-index: 70; }

#slash-menu { display: none; bottom: calc(100% + 8px); left: 0; width: min(400px, 100%); max-height: 240px; overflow-y: auto; }
#slash-menu.show { display: block; }
.slash-item { display: flex; justify-content: space-between; gap: 12px; padding: 7px 10px; border-radius: 7px; cursor: pointer; font-size: 12px; }
.slash-item:hover, .slash-item.active { background: var(--surface-2); }
.slash-item .cmd-name { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-weight: 500; }
.slash-item .cmd-desc { color: var(--text-3); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }

/* ── Right Split Preview Pane ── */
#preview-pane {
  width: 44%; max-width: 680px; min-width: 340px; flex-shrink: 0;
  background: var(--surface); border-left: 1px solid var(--line);
  display: flex; flex-direction: column; min-height: 0;
}
.pane-head { height: 48px; flex-shrink: 0; display: flex; align-items: center; justify-content: space-between; gap: 8px; padding: 0 12px 0 16px; border-bottom: 1px solid var(--line); background: var(--sidebar); }
.pane-title { display: flex; align-items: center; gap: 7px; font-size: 13px; font-weight: 500; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.pane-sub { font-size: 11px; color: var(--text-3); padding: 6px 16px; border-bottom: 1px solid var(--line); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.pane-body { flex: 1; min-height: 0; overflow: auto; padding: 14px 16px; background: var(--code-bg); }
.pane-body pre { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 12.2px; line-height: 1.6; white-space: pre; }

/* ── Modals ── */
.modal { display: none; position: fixed; top: 0; right: 0; bottom: 0; left: 0; z-index: 70; align-items: center; justify-content: center; padding: 24px; }
.modal.open { display: flex; }
.modal-bg { position: absolute; inset: 0; background: rgba(10, 12, 16, 0.42); }
.modal-card {
  position: relative; z-index: 1; isolation: isolate; width: 100%; max-width: 720px; max-height: 84vh;
  background: var(--surface); border: 1px solid var(--line); border-radius: 14px;
  box-shadow: var(--shadow-pop); display: flex; flex-direction: column; overflow: hidden;
}
.modal-head { display: flex; align-items: center; justify-content: space-between; padding: 14px 18px; border-bottom: 1px solid var(--line); }
.modal-head h2 { font-size: 14.5px; font-weight: 600; letter-spacing: -0.015em; }
.modal-sub { font-size: 12px; color: var(--text-3); margin-top: 2px; }
.modal-split { display: flex; min-height: 360px; max-height: calc(84vh - 68px); overflow: hidden; }
.prov-side { width: 210px; flex-shrink: 0; border-right: 1px solid var(--line); background: var(--sidebar); padding: 12px; display: flex; flex-direction: column; gap: 8px; overflow-y: auto; }
.prov-list { display: flex; flex-direction: column; gap: 3px; }
.prov-item { display: flex; align-items: center; gap: 8px; width: 100%; padding: 8px 9px; border-radius: 8px; border: 1px solid transparent; text-align: left; font-size: 13.5px; color: var(--text-2); }
.prov-item:hover { background: var(--surface-hover); color: var(--text); }
.prov-item.selected { background: var(--surface); border-color: var(--line); color: var(--text); font-weight: 500; }
.prov-main { flex: 1; min-width: 0; padding: 16px 20px; overflow-y: auto; }
.preset-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; margin-top: 10px; }
.preset-card { display: flex; align-items: center; justify-content: space-between; padding: 10px 12px; border-radius: 9px; border: 1px solid var(--line); text-align: left; transition: background 0.12s, border-color 0.12s; }
.preset-card:hover { background: var(--surface-2); border-color: var(--line-2); }
.form-stack { display: flex; flex-direction: column; gap: 12px; }
.form-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.field { display: flex; flex-direction: column; gap: 5px; }
.field label { font-size: 12px; font-weight: 500; color: var(--text-2); }
.field input, .field select { width: 100%; padding: 8px 10px; border-radius: 8px; border: 1px solid var(--line); background: var(--bg); font-size: 13px; outline: none; }
.field input:focus, .field select:focus { border-color: var(--line-2); }
.masked-key { -webkit-text-security: disc; }
.field-select-btn {
  width: 100%; padding: 8px 10px; border-radius: 8px;
  border: 1px solid var(--line); background: var(--bg);
  font-size: 13px; display: flex; align-items: center; justify-content: space-between; gap: 6px;
  text-align: left; color: var(--text); transition: border-color 0.12s;
}
.field-select-btn:hover, .field-select-btn[aria-expanded="true"] { border-color: var(--line-2); }
.field-hint { font-size: 11px; color: var(--text-3); }
.feedback { font-size: 12px; min-height: 18px; }
.feedback.err { color: var(--red); }
.feedback.ok { color: var(--green); }
.dir-list { max-height: 250px; overflow-y: auto; border: 1px solid var(--line); border-radius: 9px; padding: 4px; background: var(--bg); display: flex; flex-direction: column; gap: 1px; }

.cursor { display: inline-block; width: 6px; height: 14px; background: var(--text-3); vertical-align: -2px; margin-left: 2px; border-radius: 1px; animation: blink 1s step-end infinite; }
@keyframes blink { 50% { opacity: 0; } }
#backdrop { display: none; position: fixed; inset: 0; background: rgba(0, 0, 0, 0.25); z-index: 25; }

@media (max-width: 960px) {
  #preview-pane { position: fixed; top: 0; right: 0; bottom: 0; width: min(92vw, 520px); min-width: 0; z-index: 50; box-shadow: var(--shadow-pop); }
}
@media (max-width: 820px) {
  #sidebar { position: fixed; top: 0; left: 0; bottom: 0; transform: translateX(-100%); }
  #app.sidebar-open #sidebar { transform: translateX(0); }
  #app.sidebar-open #backdrop { display: block; }
  #menu-toggle { display: inline-flex; }
  .modal-split { flex-direction: column; overflow-y: auto; }
  .prov-side { width: 100%; border-right: none; border-bottom: 1px solid var(--line); max-height: 150px; }
  .preset-grid, .form-2 { grid-template-columns: 1fr; }
}
</style>
</head>
<body>
<div id="app">
  <div id="backdrop"></div>

  <aside id="sidebar">
    <div class="brand">
      <svg viewBox="0 0 28 28" aria-hidden="true"><defs><linearGradient id="hc-bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#27272a"/><stop offset="1" stop-color="#09090b"/></linearGradient></defs><rect width="28" height="28" rx="8" fill="url(#hc-bg)"/><rect x="0.75" y="0.75" width="26.5" height="26.5" rx="7.25" fill="none" stroke="rgba(255,255,255,0.12)" stroke-width="1"/><path d="M9.5 10.5L13.5 14L9.5 17.5" fill="none" stroke="#ffffff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><path d="M15 17.5H19" fill="none" stroke="rgba(255,255,255,0.65)" stroke-width="2" stroke-linecap="round"/></svg>
      <span>HeroCode</span>
    </div>
    <button id="new-chat-btn" class="new-chat-btn" type="button">
      <span class="ico sm" data-icon="plus"></span>
      <span>新建对话</span>
    </button>
    <div class="side-head">
      <span class="side-label">工作区</span>
    </div>
    <div id="session-list"></div>
    <div class="side-footer">
      <button id="settings-btn" class="footer-btn" type="button">
        <span class="ico sm" data-icon="settings"></span>
        <span>设置</span>
      </button>
    </div>
  </aside>

  <div id="main" class="is-empty">
    <header id="topbar">
      <div class="topbar-left">
        <button id="menu-toggle" type="button" title="展开侧栏"><span class="ico" data-icon="menu"></span></button>
        <span id="chat-title">新对话</span>
      </div>
      <div class="topbar-right">
        <span id="conn-status" class="status-pill"><span class="dot"></span><span class="status-text">连接中</span></span>
        <span id="token-info"></span>
        <button id="fullscreen-toggle" class="ghost-btn" type="button" title="切换全屏">
          <span class="ico sm" id="fs-icon" data-icon="maximize"></span>
          <span id="fs-label">全屏</span>
        </button>
        <button id="theme-toggle" class="ghost-btn" type="button" title="切换主题">
          <span class="ico sm" id="theme-icon" data-icon="moon"></span>
          <span id="theme-label">深色</span>
        </button>
      </div>
    </header>

    <main id="messages"><div id="messages-inner"></div></main>

    <div id="composer">
      <div id="setup-banner" class="setup-banner" hidden>
        <span>尚未配置模型 API，填写后即可开始对话。</span>
        <button id="setup-open-btn" class="btn-secondary" type="button">配置模型</button>
      </div>
      <div id="composer-inner">
        <div id="slash-menu" role="listbox"></div>
        <div id="attach-strip" class="attach-strip"></div>
        <input id="file-input" type="file" multiple hidden>
        <textarea id="input" placeholder="描述任务，拖入或粘贴文件，输入 / 调用命令…" rows="1"></textarea>
        <div id="composer-bar">
          <div class="bar-group">
            <div class="picker">
              <button id="input-plus" class="chip-btn" type="button" aria-expanded="false" title="更多操作"><span class="ico" data-icon="plus"></span></button>
              <div id="plus-popover" class="popover left" style="min-width:176px;" role="menu" hidden>
                <button id="plus-upload" class="pop-item" type="button">
                  <span class="pop-item-row"><span class="ico sm" data-icon="paperclip"></span><span>上传文件</span></span>
                </button>
                <button id="plus-qa" class="pop-item" type="button">
                  <span class="pop-item-row"><span class="ico sm" data-icon="message"></span><span>仅问答模式</span></span>
                  <span id="plus-qa-check" hidden><span class="ico sm" data-icon="check"></span></span>
                </button>
              </div>
            </div>
            <span id="qa-badge" class="qa-badge" hidden>仅问答<button id="qa-clear" type="button" style="display:inline-flex;margin-left:2px;color:inherit;" title="退出仅问答"><span class="ico sm" data-icon="x"></span></button></span>
            <div class="picker">
              <button id="ws-picker-btn" class="pill-btn" type="button" aria-expanded="false" title="选择工作区分组">
                <span class="ico sm" data-icon="folder"></span>
                <span class="pill-label" id="ws-picker-label">选择分组</span>
                <span class="ico sm pill-chev" data-icon="chevronDown"></span>
              </button>
              <div id="ws-popover" class="popover left" role="menu" hidden>
                <div class="pop-label">工作区</div>
                <div id="ws-recent-options"></div>
                <div class="pop-div"></div>
                <button id="ws-open-browser" class="pop-item" type="button">
                  <span class="pop-item-row"><span class="ico sm" data-icon="folder"></span><span>选择其他文件夹…</span></span>
                </button>
              </div>
            </div>
            <div class="picker">
              <button id="perm-picker-btn" class="pill-btn" type="button" aria-expanded="false" title="权限模式">
                <span class="ico sm" data-icon="shield"></span>
                <span class="pill-label" id="perm-picker-label">默认权限</span>
                <span class="ico sm pill-chev" data-icon="chevronDown"></span>
              </button>
              <div id="perm-popover" class="popover left" role="menu" hidden>
                <div class="pop-label">权限模式</div>
                <div id="perm-options"></div>
              </div>
            </div>
          </div>
          <div class="bar-group bar-right">
            <div class="picker">
              <button id="model-picker-btn" class="pill-btn" type="button" aria-expanded="false" title="模型与思考强度" disabled>
                <span id="model-picker-ico" class="ico sm" data-icon="sparkle"></span>
                <span class="pill-label" id="model-picker-label">连接中…</span>
                <span class="pill-dim" id="model-effort-badge"></span>
                <span class="ico sm pill-chev" data-icon="chevronDown"></span>
              </button>
              <div id="model-popover" class="popover right" role="menu" hidden>
                <div id="model-options"></div>
                <div id="model-notice" class="pop-notice" hidden>
                  <span id="model-status"></span>
                  <button id="model-retry" class="btn-secondary" type="button" style="padding:2px 7px;font-size:11px;" hidden>重试</button>
                </div>
                <div class="pop-div"></div>
                <button id="open-model-settings" class="pop-item" type="button">
                  <span class="pop-item-row"><span class="ico sm" data-icon="settings"></span><span>配置自定义模型</span></span>
                </button>
              </div>
            </div>
            <button id="send-btn" type="button" title="发送"><span class="ico" id="send-icon" data-icon="arrowUp"></span></button>
          </div>
        </div>
      </div>
      <div class="composer-hint">Enter 发送 · Shift+Enter 换行 · 输入 / 调用命令</div>
    </div>
  </div>

  <aside id="preview-pane" hidden>
    <div class="pane-head">
      <span class="pane-title"><span class="ico sm" data-icon="file"></span><span id="preview-title">文件预览</span></span>
      <div class="bar-group">
        <button id="preview-attach" class="ghost-btn" type="button">引用</button>
        <button id="preview-download" class="ghost-btn" type="button" title="另存为"><span class="ico sm" data-icon="download"></span></button>
        <button id="preview-copy" class="ghost-btn" type="button">复制</button>
        <button id="preview-close" class="side-ico-btn" type="button" title="关闭"><span class="ico" data-icon="x"></span></button>
      </div>
    </div>
    <div id="preview-path" class="pane-sub"></div>
    <div class="pane-body"><pre id="preview-content"></pre></div>
  </aside>
</div>

<!-- 模型二级详情浮层与三级参数菜单 -->
<div id="model-flyout" class="model-flyout" hidden>
  <div class="flyout-head">
    <span id="flyout-ico"></span>
    <span id="flyout-title" class="flyout-title"></span>
    <span id="flyout-badge" class="flyout-badge"></span>
  </div>
  <div class="pop-div"></div>
  <button id="flyout-effort-btn" class="pop-item" type="button">
    <span>思考强度</span>
    <span class="flyout-val"><span id="flyout-effort-val">关闭</span><span class="ico sm" data-icon="chevronRight"></span></span>
  </button>
  <button id="flyout-ctx-btn" class="pop-item" type="button">
    <span>上下文窗口</span>
    <span class="flyout-val"><span id="flyout-ctx-val">默认</span><span class="ico sm" data-icon="chevronRight"></span></span>
  </button>
</div>
<div id="effort-sub" class="flyout-sub" hidden></div>
<div id="ctx-sub" class="flyout-sub" hidden></div>

<!-- 右键菜单 -->
<div id="context-menu" class="ctx-menu" hidden>
  <button class="pop-item" type="button" data-action="open"><span class="pop-item-row"><span class="ico sm" data-icon="file"></span><span>打开</span></span></button>
  <button class="pop-item" type="button" data-action="reveal"><span class="pop-item-row"><span class="ico sm" data-icon="folder"></span><span>打开文件夹</span></span></button>
  <button class="pop-item" type="button" data-action="download"><span class="pop-item-row"><span class="ico sm" data-icon="download"></span><span>另存为</span></span></button>
  <div class="pop-div"></div>
  <button class="pop-item" type="button" data-action="attach"><span class="pop-item-row"><span class="ico sm" data-icon="plus"></span><span>添加到对话框</span></span></button>
</div>
<div id="ws-group-menu" class="ctx-menu" hidden>
  <button class="pop-item" type="button" data-ws-action="pin" id="ws-menu-pin"><span class="pop-item-row"><span class="ico sm" data-icon="pin"></span><span id="ws-menu-pin-label">置顶</span></span></button>
  <button class="pop-item" type="button" data-ws-action="reveal"><span class="pop-item-row"><span class="ico sm" data-icon="folder"></span><span>打开文件夹</span></span></button>
  <button class="pop-item" type="button" data-ws-action="rename"><span class="pop-item-row"><span class="ico sm" data-icon="edit"></span><span>重命名</span></span></button>
  <div class="pop-div" id="ws-menu-divider"></div>
  <button class="pop-item" type="button" data-ws-action="remove" id="ws-menu-remove"><span class="pop-item-row danger-text"><span class="ico sm" data-icon="x"></span><span>移除分组</span></span></button>
</div>

<!-- 模型设置弹窗 -->
<div id="settings-modal" class="modal" role="dialog" aria-modal="true">
  <div class="modal-bg" data-close="settings"></div>
  <div class="modal-card">
    <div class="modal-head">
      <div><h2>模型设置</h2><div class="modal-sub">保存至本地 .herocode/config.yaml，密钥不回传显示。</div></div>
      <button class="side-ico-btn" type="button" data-close="settings"><span class="ico" data-icon="x"></span></button>
    </div>
    <div class="modal-split">
      <div class="prov-side">
        <button id="add-provider-btn" class="new-chat-btn" type="button"><span class="ico sm" data-icon="plus"></span><span>添加供应商</span></button>
        <div id="provider-list" class="prov-list"></div>
      </div>
      <div class="prov-main">
        <div id="preset-view">
          <strong style="font-size:13px;">选择供应商模板</strong>
          <div id="preset-grid" class="preset-grid"></div>
        </div>
        <form id="provider-form" class="form-stack" hidden>
          <div style="display:flex;justify-content:space-between;align-items:center;">
            <strong id="provider-form-title" style="font-size:13px;">编辑供应商</strong>
            <button id="back-to-presets" class="btn-secondary" type="button">返回模板</button>
          </div>
          <div class="form-2">
            <div class="field"><label for="pf-name">名称</label><input id="pf-name" spellcheck="false" required></div>
            <div class="field"><label>协议</label>
              <div class="picker" style="width:100%;">
                <button id="pf-proto-btn" type="button" class="field-select-btn" aria-expanded="false">
                  <span id="pf-proto-label">OpenAI 兼容</span>
                  <span class="ico sm pill-chev" data-icon="chevronDown"></span>
                </button>
                <div id="pf-proto-pop" class="popover left" style="top:calc(100% + 4px);bottom:auto;width:100%;min-width:180px;" hidden></div>
              </div>
              <input id="pf-protocol" type="hidden" value="openai-compat">
            </div>
          </div>
          <div class="field"><label for="pf-base-url">Base URL</label><input id="pf-base-url" type="url" spellcheck="false" required></div>
          <div class="form-2">
            <div class="field" style="position:relative;">
              <label for="pf-model">默认模型</label>
              <div style="display:flex;gap:6px;">
                <input id="pf-model" spellcheck="false" style="flex:1;min-width:0;" required>
                <button id="pf-fetch-models" class="btn-secondary" type="button" style="padding:0 9px;font-size:12px;">获取</button>
              </div>
              <div id="pf-model-pop" class="popover left" style="top:calc(100% + 4px);bottom:auto;width:100%;max-height:200px;overflow-y:auto;" hidden></div>
            </div>
            <div class="field"><label for="pf-api-key">API Key</label><input id="pf-api-key" class="masked-key" type="text" autocomplete="off" spellcheck="false" placeholder="粘贴 API Key"><span id="pf-key-hint" class="field-hint"></span></div>
          </div>
          <label style="display:flex;align-items:center;gap:8px;font-size:12.5px;color:var(--text-2);cursor:pointer;"><input id="pf-thinking" type="checkbox"><span>默认开启思考模式</span></label>
          <div id="pf-feedback" class="feedback"></div>
          <div style="display:flex;justify-content:space-between;align-items:center;">
            <button id="pf-delete" class="btn-danger" type="button" hidden>删除</button>
            <div style="display:flex;gap:8px;margin-left:auto;">
              <button id="pf-activate" class="btn-secondary" type="button" hidden>设为默认</button>
              <button class="btn-primary" type="submit">保存并使用</button>
            </div>
          </div>
        </form>
      </div>
    </div>
  </div>
</div>

<!-- 应用内确认弹窗（替代浏览器原生 confirm） -->
<div id="confirm-modal" class="modal" role="dialog" aria-modal="true" style="z-index:85;">
  <div class="modal-bg" id="confirm-bg"></div>
  <div class="modal-card" style="max-width:400px;">
    <div style="padding:18px 20px 14px;">
      <h2 id="confirm-title" style="font-size:15px;font-weight:600;margin-bottom:6px;">确认操作</h2>
      <p id="confirm-msg" style="font-size:13.5px;color:var(--text-2);line-height:1.55;"></p>
    </div>
    <div style="display:flex;justify-content:flex-end;gap:8px;padding:0 20px 16px;">
      <button id="confirm-cancel" class="btn-secondary" type="button">取消</button>
      <button id="confirm-ok" class="btn-primary" type="button">确定</button>
    </div>
  </div>
</div>

<!-- 切换工作区弹窗 -->
<div id="workspace-modal" class="modal" role="dialog" aria-modal="true">
  <div class="modal-bg" data-close="ws"></div>
  <div class="modal-card" style="max-width:540px;">
    <div class="modal-head">
      <div><h2>切换工作区</h2><div class="modal-sub">选择 Agent 读写的本地目录。</div></div>
      <button class="side-ico-btn" type="button" data-close="ws"><span class="ico" data-icon="x"></span></button>
    </div>
    <div style="padding:16px 18px;display:flex;flex-direction:column;gap:12px;">
      <div class="field">
        <label for="ws-path-input">当前路径</label>
        <div style="display:flex;gap:8px;">
          <input id="ws-path-input" type="text" placeholder="输入文件夹路径">
          <button id="ws-go-btn" class="btn-secondary" type="button">前往</button>
        </div>
      </div>
      <div id="ws-dir-list" class="dir-list"></div>
      <div id="ws-feedback" class="feedback"></div>
      <div style="display:flex;justify-content:flex-end;gap:8px;">
        <button class="btn-secondary" type="button" data-close="ws">取消</button>
        <button id="ws-confirm" class="btn-primary" type="button">切换到此目录</button>
      </div>
    </div>
  </div>
</div>

<script>
// Lucide-style uniform 1.5px stroke icons
const ICONS = {
  plus: '<svg viewBox="0 0 24 24"><path d="M12 5v14M5 12h14"/></svg>',
  folder: '<svg viewBox="0 0 24 24"><path d="M4 20h16a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.93a2 2 0 0 1-1.66-.9l-.82-1.2A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13c0 1.1.9 2 2 2z"/></svg>',
  file: '<svg viewBox="0 0 24 24"><path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/></svg>',
  download: '<svg viewBox="0 0 24 24"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4M7 10l5 5 5-5M12 15V3"/></svg>',
  menu: '<svg viewBox="0 0 24 24"><path d="M4 6h16M4 12h16M4 18h16"/></svg>',
  moon: '<svg viewBox="0 0 24 24"><path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9z"/></svg>',
  sun: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/></svg>',
  maximize: '<svg viewBox="0 0 24 24"><path d="M8 3H5a2 2 0 0 0-2 2v3M21 8V5a2 2 0 0 0-2-2h-3M3 16v3a2 2 0 0 0 2 2h3M16 21h3a2 2 0 0 0 2-2v-3"/></svg>',
  minimize: '<svg viewBox="0 0 24 24"><path d="M8 3v3a2 2 0 0 1-2 2H3M21 8h-3a2 2 0 0 1-2-2V3M3 16h3a2 2 0 0 1 2 2v3M16 21v-3a2 2 0 0 1 2-2h3"/></svg>',
  shield: '<svg viewBox="0 0 24 24"><path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/></svg>',
  sparkle: '<svg viewBox="0 0 24 24"><path d="M9.94 15.5A2 2 0 0 0 8.5 14.06l-6.13-1.58a.5.5 0 0 1 0-.96L8.5 9.94A2 2 0 0 0 9.94 8.5l1.58-6.13a.5.5 0 0 1 .96 0L14.06 8.5A2 2 0 0 0 15.5 9.94l6.13 1.58a.5.5 0 0 1 0 .96L15.5 14.06a2 2 0 0 0-1.44 1.44l-1.58 6.13a.5.5 0 0 1-.96 0z"/></svg>',
  arrowUp: '<svg viewBox="0 0 24 24"><path d="m5 12 7-7 7 7M12 19V5"/></svg>',
  arrowLeft: '<svg viewBox="0 0 24 24"><path d="m12 19-7-7 7-7M19 12H5"/></svg>',
  stop: '<svg viewBox="0 0 24 24"><rect x="7" y="7" width="10" height="10" rx="2" fill="currentColor" stroke="none"/></svg>',
  chevronRight: '<svg viewBox="0 0 24 24"><path d="m9 18 6-6-6-6"/></svg>',
  chevronDown: '<svg viewBox="0 0 24 24"><path d="m6 9 6 6 6-6"/></svg>',
  check: '<svg viewBox="0 0 24 24"><path d="M20 6 9 17l-5-5"/></svg>',
  x: '<svg viewBox="0 0 24 24"><path d="M18 6 6 18M6 6l12 12"/></svg>',
  copy: '<svg viewBox="0 0 24 24"><rect width="14" height="14" x="8" y="8" rx="2"/><path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"/></svg>',
  undo: '<svg viewBox="0 0 24 24"><path d="M9 14 4 9l5-5"/><path d="M4 9h10.5a5.5 5.5 0 0 1 5.5 5.5a5.5 5.5 0 0 1-5.5 5.5H11"/></svg>',
  edit: '<svg viewBox="0 0 24 24"><path d="M12 20h9"/><path d="M16.5 3.5a2.12 2.12 0 1 1 3 3L7 19l-4 1 1-4Z"/></svg>',
  terminal: '<svg viewBox="0 0 24 24"><path d="m4 17 6-6-6-6M12 19h8"/></svg>',
  alert: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><path d="M12 8v4M12 16h.01"/></svg>',
  settings: '<svg viewBox="0 0 24 24"><path d="M12.22 2h-.44a2 2 0 0 0-2 2v.18a2 2 0 0 1-1 1.73l-.43.25a2 2 0 0 1-2 0l-.15-.08a2 2 0 0 0-2.73.73l-.22.38a2 2 0 0 0 .73 2.73l.15.1a2 2 0 0 1 1 1.72v.51a2 2 0 0 1-1 1.74l-.15.09a2 2 0 0 0-.73 2.73l.22.38a2 2 0 0 0 2.73.73l.15-.08a2 2 0 0 1 2 0l.43.25a2 2 0 0 1 1 1.73V20a2 2 0 0 0 2 2h.44a2 2 0 0 0 2-2v-.18a2 2 0 0 1 1-1.73l.43-.25a2 2 0 0 1 2 0l.15.08a2 2 0 0 0 2.73-.73l.22-.39a2 2 0 0 0-.73-2.73l-.15-.08a2 2 0 0 1-1-1.74v-.5a2 2 0 0 1 1-1.74l.15-.09a2 2 0 0 0 .73-2.73l-.22-.38a2 2 0 0 0-2.73-.73l-.15.08a2 2 0 0 1-2 0l-.43-.25a2 2 0 0 1-1-1.73V4a2 2 0 0 0-2-2z"/><circle cx="12" cy="12" r="3"/></svg>',
  more: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="1" fill="currentColor"/><circle cx="19" cy="12" r="1" fill="currentColor"/><circle cx="5" cy="12" r="1" fill="currentColor"/></svg>',
  paperclip: '<svg viewBox="0 0 24 24"><path d="m21.44 11.05-9.19 9.19a6 6 0 0 1-8.49-8.49l8.57-8.57A4 4 0 1 1 18 8.84l-8.59 8.57a2 2 0 0 1-2.83-2.83l8.49-8.48"/></svg>',
  message: '<svg viewBox="0 0 24 24"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>',
  pin: '<svg viewBox="0 0 24 24"><path d="M12 17v5"/><path d="M9 10.76a2 2 0 0 1-1.11 1.79l-1.78.9A2 2 0 0 0 5 15.24V16a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1v-.76a2 2 0 0 0-1.11-1.79l-1.78-.9A2 2 0 0 1 15 10.76V7a1 1 0 0 1 1-1 2 2 0 0 0 0-4H8a2 2 0 0 0 0 4 1 1 0 0 1 1 1z"/></svg>',
  help: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3M12 17h.01"/></svg>'
};
const BRAND_SVG = '<svg viewBox="0 0 28 28" aria-hidden="true"><defs><linearGradient id="hc-bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#27272a"/><stop offset="1" stop-color="#09090b"/></linearGradient></defs><rect width="28" height="28" rx="8" fill="url(#hc-bg)"/><rect x="0.75" y="0.75" width="26.5" height="26.5" rx="7.25" fill="none" stroke="rgba(255,255,255,0.12)" stroke-width="1"/><path d="M9.5 10.5L13.5 14L9.5 17.5" fill="none" stroke="#ffffff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><path d="M15 17.5H19" fill="none" stroke="rgba(255,255,255,0.65)" stroke-width="2" stroke-linecap="round"/></svg>';
const BRAND_ICONS = {"deepseek": "<svg fill=\"currentColor\" fill-rule=\"evenodd\"   viewBox=\"0 0 24 24\"  xmlns=\"http://www.w3.org/2000/svg\"><title>DeepSeek</title><path d=\"M23.748 4.482c-.254-.124-.364.113-.512.234-.051.039-.094.09-.137.136-.372.397-.806.657-1.373.626-.829-.046-1.537.214-2.163.848-.133-.782-.575-1.248-1.247-1.548-.352-.156-.708-.311-.955-.65-.172-.241-.219-.51-.305-.774-.055-.16-.11-.323-.293-.35-.2-.031-.278.136-.356.276-.313.572-.434 1.202-.422 1.84.027 1.436.633 2.58 1.838 3.393.137.093.172.187.129.323-.082.28-.18.552-.266.833-.055.179-.137.217-.329.14a5.526 5.526 0 01-1.736-1.18c-.857-.828-1.631-1.742-2.597-2.458a11.365 11.365 0 00-.689-.471c-.985-.957.13-1.743.388-1.836.27-.098.093-.432-.779-.428-.872.004-1.67.295-2.687.684a3.055 3.055 0 01-.465.137 9.597 9.597 0 00-2.883-.102c-1.885.21-3.39 1.102-4.497 2.623C.082 8.606-.231 10.684.152 12.85c.403 2.284 1.569 4.175 3.36 5.653 1.858 1.533 3.997 2.284 6.438 2.14 1.482-.085 3.133-.284 4.994-1.86.47.234.962.327 1.78.397.63.059 1.236-.03 1.705-.128.735-.156.684-.837.419-.961-2.155-1.004-1.682-.595-2.113-.926 1.096-1.296 2.746-2.642 3.392-7.003.05-.347.007-.565 0-.845-.004-.17.035-.237.23-.256a4.173 4.173 0 001.545-.475c1.396-.763 1.96-2.015 2.093-3.517.02-.23-.004-.467-.247-.588zM11.581 18c-2.089-1.642-3.102-2.183-3.52-2.16-.392.024-.321.471-.235.763.09.288.207.486.371.739.114.167.192.416-.113.603-.673.416-1.842-.14-1.897-.167-1.361-.802-2.5-1.86-3.301-3.307-.774-1.393-1.224-2.887-1.298-4.482-.02-.386.093-.522.477-.592a4.696 4.696 0 011.529-.039c2.132.312 3.946 1.265 5.468 2.774.868.86 1.525 1.887 2.202 2.891.72 1.066 1.494 2.082 2.48 2.914.348.292.625.514.891.677-.802.09-2.14.11-3.054-.614zm1-6.44a.306.306 0 01.415-.287.302.302 0 01.2.288.306.306 0 01-.31.307.303.303 0 01-.304-.308zm3.11 1.596c-.2.081-.399.151-.59.16a1.245 1.245 0 01-.798-.254c-.274-.23-.47-.358-.552-.758a1.73 1.73 0 01.016-.588c.07-.327-.008-.537-.239-.727-.187-.156-.426-.199-.688-.199a.559.559 0 01-.254-.078c-.11-.054-.2-.19-.114-.358.028-.054.16-.186.192-.21.356-.202.767-.136 1.146.016.352.144.618.408 1.001.782.391.451.462.576.685.914.176.265.336.537.445.848.067.195-.019.354-.25.452z\"></path></svg>", "claude": "<svg fill=\"currentColor\" fill-rule=\"evenodd\"   viewBox=\"0 0 24 24\"  xmlns=\"http://www.w3.org/2000/svg\"><title>Claude</title><path d=\"M4.709 15.955l4.72-2.647.08-.23-.08-.128H9.2l-.79-.048-2.698-.073-2.339-.097-2.266-.122-.571-.121L0 11.784l.055-.352.48-.321.686.06 1.52.103 2.278.158 1.652.097 2.449.255h.389l.055-.157-.134-.098-.103-.097-2.358-1.596-2.552-1.688-1.336-.972-.724-.491-.364-.462-.158-1.008.656-.722.881.06.225.061.893.686 1.908 1.476 2.491 1.833.365.304.145-.103.019-.073-.164-.274-1.355-2.446-1.446-2.49-.644-1.032-.17-.619a2.97 2.97 0 01-.104-.729L6.283.134 6.696 0l.996.134.42.364.62 1.414 1.002 2.229 1.555 3.03.456.898.243.832.091.255h.158V9.01l.128-1.706.237-2.095.23-2.695.08-.76.376-.91.747-.492.584.28.48.685-.067.444-.286 1.851-.559 2.903-.364 1.942h.212l.243-.242.985-1.306 1.652-2.064.73-.82.85-.904.547-.431h1.033l.76 1.129-.34 1.166-1.064 1.347-.881 1.142-1.264 1.7-.79 1.36.073.11.188-.02 2.856-.606 1.543-.28 1.841-.315.833.388.091.395-.328.807-1.969.486-2.309.462-3.439.813-.042.03.049.061 1.549.146.662.036h1.622l3.02.225.79.522.474.638-.079.485-1.215.62-1.64-.389-3.829-.91-1.312-.329h-.182v.11l1.093 1.068 2.006 1.81 2.509 2.33.127.578-.322.455-.34-.049-2.205-1.657-.851-.747-1.926-1.62h-.128v.17l.444.649 2.345 3.521.122 1.08-.17.353-.608.213-.668-.122-1.374-1.925-1.415-2.167-1.143-1.943-.14.08-.674 7.254-.316.37-.729.28-.607-.461-.322-.747.322-1.476.389-1.924.315-1.53.286-1.9.17-.632-.012-.042-.14.018-1.434 1.967-2.18 2.945-1.726 1.845-.414.164-.717-.37.067-.662.401-.589 2.388-3.036 1.44-1.882.93-1.086-.006-.158h-.055L4.132 18.56l-1.13.146-.487-.456.061-.746.231-.243 1.908-1.312-.006.006z\"></path></svg>", "openai": "<svg fill=\"currentColor\" fill-rule=\"evenodd\"   viewBox=\"0 0 24 24\"  xmlns=\"http://www.w3.org/2000/svg\"><title>OpenAI</title><path d=\"M9.205 8.658v-2.26c0-.19.072-.333.238-.428l4.543-2.616c.619-.357 1.356-.523 2.117-.523 2.854 0 4.662 2.212 4.662 4.566 0 .167 0 .357-.024.547l-4.71-2.759a.797.797 0 00-.856 0l-5.97 3.473zm10.609 8.8V12.06c0-.333-.143-.57-.429-.737l-5.97-3.473 1.95-1.118a.433.433 0 01.476 0l4.543 2.617c1.309.76 2.189 2.378 2.189 3.948 0 1.808-1.07 3.473-2.76 4.163zM7.802 12.703l-1.95-1.142c-.167-.095-.239-.238-.239-.428V5.899c0-2.545 1.95-4.472 4.591-4.472 1 0 1.927.333 2.712.928L8.23 5.067c-.285.166-.428.404-.428.737v6.898zM12 15.128l-2.795-1.57v-3.33L12 8.658l2.795 1.57v3.33L12 15.128zm1.796 7.23c-1 0-1.927-.332-2.712-.927l4.686-2.712c.285-.166.428-.404.428-.737v-6.898l1.974 1.142c.167.095.238.238.238.428v5.233c0 2.545-1.974 4.472-4.614 4.472zm-5.637-5.303l-4.544-2.617c-1.308-.761-2.188-2.378-2.188-3.948A4.482 4.482 0 014.21 6.327v5.423c0 .333.143.571.428.738l5.947 3.449-1.95 1.118a.432.432 0 01-.476 0zm-.262 3.9c-2.688 0-4.662-2.021-4.662-4.519 0-.19.024-.38.047-.57l4.686 2.71c.286.167.571.167.856 0l5.97-3.448v2.26c0 .19-.07.333-.237.428l-4.543 2.616c-.619.357-1.356.523-2.117.523zm5.899 2.83a5.947 5.947 0 005.827-4.756C22.287 18.339 24 15.84 24 13.296c0-1.665-.713-3.282-1.998-4.448.119-.5.19-.999.19-1.498 0-3.401-2.759-5.947-5.946-5.947-.642 0-1.26.095-1.88.31A5.962 5.962 0 0010.205 0a5.947 5.947 0 00-5.827 4.757C1.713 5.447 0 7.945 0 10.49c0 1.666.713 3.283 1.998 4.448-.119.5-.19 1-.19 1.499 0 3.401 2.759 5.946 5.946 5.946.642 0 1.26-.095 1.88-.309a5.96 5.96 0 004.162 1.713z\"></path></svg>", "qwen": "<svg fill=\"currentColor\" fill-rule=\"evenodd\"   viewBox=\"0 0 24 24\"  xmlns=\"http://www.w3.org/2000/svg\"><title>Qwen</title><path d=\"M19.713 2.825h-5.907c0-.251-.066-.503-.196-.728L12.819.728A1.46 1.46 0 0 0 11.559 0h-1.58c-.52 0-1 .275-1.26.728l-2.42 4.19a1.45 1.45 0 0 0 0 1.453l.791 1.37c.26.448.74.727 1.26.727h11.36c.52 0 1-.275 1.26-.728l.79-1.37a1.45 1.45 0 0 0 0-1.451l-.79-1.37a1.46 1.46 0 0 0-1.26-.728zM.195 9.905l2.951 5.115a1.46 1.46 0 0 0-.531.531l-.791 1.37a1.45 1.45 0 0 0 0 1.452l.79 1.37c.26.448.74.727 1.26.727h4.84c.52 0 1-.275 1.26-.728l.79-1.37a1.45 1.45 0 0 0 0-1.451L5.086 7.083a1.46 1.46 0 0 0-1.26-.728h-1.58c-.52 0-1 .276-1.26.728l-.79 1.37a1.45 1.45 0 0 0 0 1.452m15.888 13.367 2.951-5.115c.217.125.469.196.728.196h1.582c.52 0 1-.275 1.26-.728l.79-1.37a1.45 1.45 0 0 0 0-1.451l-2.42-4.191a1.46 1.46 0 0 0-1.259-.728h-1.582c-.52 0-1 .276-1.259.728l-5.678 9.838a1.45 1.45 0 0 0 0 1.452l.79 1.37c.26.448.74.727 1.26.727h1.582c.52 0 1-.275 1.26-.728z\"></path></svg>", "moonshot": "<svg fill=\"currentColor\" fill-rule=\"evenodd\"   viewBox=\"0 0 24 24\"  xmlns=\"http://www.w3.org/2000/svg\"><title>MoonshotAI</title><path d=\"M1.052 16.916l9.539 2.552a21.007 21.007 0 00.06 2.033l5.956 1.593a11.997 11.997 0 01-5.586.865l-.18-.016-.044-.004-.084-.009-.094-.01a11.605 11.605 0 01-.157-.02l-.107-.014-.11-.016a11.962 11.962 0 01-.32-.051l-.042-.008-.075-.013-.107-.02-.07-.015-.093-.019-.075-.016-.095-.02-.097-.023-.094-.022-.068-.017-.088-.022-.09-.024-.095-.025-.082-.023-.109-.03-.062-.02-.084-.025-.093-.028-.105-.034-.058-.019-.08-.026-.09-.031-.066-.024a6.293 6.293 0 01-.044-.015l-.068-.025-.101-.037-.057-.022-.08-.03-.087-.035-.088-.035-.079-.032-.095-.04-.063-.028-.063-.027a5.655 5.655 0 01-.041-.018l-.066-.03-.103-.047-.052-.024-.096-.046-.062-.03-.084-.04-.086-.044-.093-.047-.052-.027-.103-.055-.057-.03-.058-.032a6.49 6.49 0 01-.046-.026l-.094-.053-.06-.034-.051-.03-.072-.041-.082-.05-.093-.056-.052-.032-.084-.053-.061-.039-.079-.05-.07-.047-.053-.035a7.785 7.785 0 01-.054-.036l-.044-.03-.044-.03a6.066 6.066 0 01-.04-.028l-.057-.04-.076-.054-.069-.05-.074-.054-.056-.042-.076-.057-.076-.059-.086-.067-.045-.035-.064-.052-.074-.06-.089-.073-.046-.039-.046-.039a7.516 7.516 0 01-.043-.037l-.045-.04-.061-.053-.07-.062-.068-.06-.062-.058-.067-.062-.053-.05-.088-.084a13.28 13.28 0 01-.099-.097l-.029-.028-.041-.042-.069-.07-.05-.051-.05-.053a6.457 6.457 0 01-.168-.179l-.08-.088-.062-.07-.071-.08-.042-.049-.053-.062-.058-.068-.046-.056a7.175 7.175 0 01-.027-.033l-.045-.055-.066-.082-.041-.052-.05-.064-.02-.025a11.99 11.99 0 01-1.44-2.402zm-1.02-5.794l11.353 3.037a20.468 20.468 0 00-.469 2.011l10.817 2.894a12.076 12.076 0 01-1.845 2.005L.657 15.923l-.016-.046-.035-.104a11.965 11.965 0 01-.05-.153l-.007-.023a11.896 11.896 0 01-.207-.741l-.03-.126-.018-.08-.021-.097-.018-.081-.018-.09-.017-.084-.018-.094c-.026-.141-.05-.283-.071-.426l-.017-.118-.011-.083-.013-.102a12.01 12.01 0 01-.019-.161l-.005-.047a12.12 12.12 0 01-.034-2.145zm1.593-5.15l11.948 3.196c-.368.605-.705 1.231-1.01 1.875l11.295 3.022c-.142.82-.368 1.612-.668 2.365l-11.55-3.09L.124 10.26l.015-.1.008-.049.01-.067.015-.087.018-.098c.026-.148.056-.295.088-.442l.028-.124.02-.085.024-.097c.022-.09.045-.18.07-.268l.028-.102.023-.083.03-.1.025-.082.03-.096.026-.082.031-.095a11.896 11.896 0 011.01-2.232zm4.442-4.4L17.352 4.59a20.77 20.77 0 00-1.688 1.721l7.823 2.093c.267.852.442 1.744.513 2.665L2.106 5.213l.045-.065.027-.04.04-.055.046-.065.055-.076.054-.072.064-.086.05-.065.057-.073.055-.07.06-.074.055-.069.065-.077.054-.066.066-.077.053-.06.072-.082.053-.06.067-.074.054-.058.073-.078.058-.06.063-.067.168-.17.1-.098.059-.056.076-.071a12.084 12.084 0 012.272-1.677zM12.017 0h.097l.082.001.069.001.054.002.068.002.046.001.076.003.047.002.06.003.054.002.087.005.105.007.144.011.088.007.044.004.077.008.082.008.047.005.102.012.05.006.108.014.081.01.042.006.065.01.207.032.07.012.065.011.14.026.092.018.11.022.046.01.075.016.041.01L14.7.3l.042.01.065.015.049.012.071.017.096.024.112.03.113.03.113.032.05.015.07.02.078.024.073.023.05.016.05.016.076.025.099.033.102.036.048.017.064.023.093.034.11.041.116.045.1.04.047.02.06.024.041.018.063.026.04.018.057.025.11.048.1.046.074.035.075.036.06.028.092.046.091.045.102.052.053.028.049.026.046.024.06.033.041.022.052.029.088.05.106.06.087.051.057.034.053.032.096.059.088.055.098.062.036.024.064.041.084.056.04.027.062.042.062.043.023.017c.054.037.108.075.161.114l.083.06.065.048.056.043.086.065.082.064.04.03.05.041.086.069.079.065.085.071c.712.6 1.353 1.283 1.909 2.031L7.222.994l.062-.027.065-.028.081-.034.086-.035c.113-.045.227-.09.341-.131l.096-.035.093-.033.084-.03.096-.031c.087-.03.176-.058.264-.085l.091-.027.086-.025.102-.03.085-.023.1-.026L9.04.37l.09-.023.091-.022.095-.022.09-.02.098-.021.091-.02.095-.018.092-.018.1-.018.091-.016.098-.017.092-.014.097-.015.092-.013.102-.013.091-.012.105-.012.09-.01.105-.01c.093-.01.186-.018.28-.024l.106-.008.09-.005.11-.006.093-.004.1-.004.097-.002.099-.002.197-.002z\"></path></svg>", "zhipu": "<svg fill=\"currentColor\" fill-rule=\"evenodd\"   viewBox=\"0 0 24 24\"  xmlns=\"http://www.w3.org/2000/svg\"><title>Zhipu</title><path d=\"M11.991 23.503a.24.24 0 00-.244.248.24.24 0 00.244.249.24.24 0 00.245-.249.24.24 0 00-.22-.247l-.025-.001zM9.671 5.365a1.697 1.697 0 011.099 2.132l-.071.172-.016.04-.018.054c-.07.16-.104.32-.104.498-.035.71.47 1.279 1.186 1.314h.366c1.309.053 2.338 1.173 2.286 2.523-.052 1.332-1.152 2.38-2.478 2.327h-.174c-.715.018-1.274.64-1.239 1.368 0 .124.018.23.053.337.209.373.54.658.96.8.75.23 1.517-.125 1.9-.782l.018-.035c.402-.64 1.17-.96 1.92-.711.854.284 1.378 1.226 1.099 2.167a1.661 1.661 0 01-2.077 1.102 1.711 1.711 0 01-.907-.711l-.017-.035c-.2-.323-.463-.58-.851-.711l-.056-.018a1.646 1.646 0 00-1.954.746 1.66 1.66 0 01-1.065.764 1.677 1.677 0 01-1.989-1.279c-.209-.906.332-1.83 1.257-2.043a1.51 1.51 0 01.296-.035h.018c.68-.071 1.151-.622 1.116-1.333a1.307 1.307 0 00-.227-.693 2.515 2.515 0 01-.366-1.403 2.39 2.39 0 01.366-1.208c.14-.195.21-.444.227-.693.018-.71-.506-1.261-1.186-1.332l-.07-.018a1.43 1.43 0 01-.299-.07l-.05-.019a1.7 1.7 0 01-1.047-2.114 1.68 1.68 0 012.094-1.101zm-5.575 10.11c.26-.264.639-.367.994-.27.355.096.633.379.728.74.095.362-.007.748-.267 1.013-.402.41-1.053.41-1.455 0a1.062 1.062 0 010-1.482zm14.845-.294c.359-.09.738.024.992.297.254.274.344.665.237 1.025-.107.36-.396.634-.756.718-.551.128-1.1-.22-1.23-.781a1.05 1.05 0 01.757-1.26zm-.064-4.39c.314.32.49.753.49 1.206 0 .452-.176.886-.49 1.206-.315.32-.74.5-1.185.5-.444 0-.87-.18-1.184-.5a1.727 1.727 0 010-2.412 1.654 1.654 0 012.369 0zm-11.243.163c.364.484.447 1.128.218 1.691a1.665 1.665 0 01-2.188.923c-.855-.36-1.26-1.358-.907-2.228a1.68 1.68 0 011.33-1.038c.593-.08 1.183.169 1.547.652zm11.545-4.221c.368 0 .708.2.892.524.184.324.184.724 0 1.048a1.026 1.026 0 01-.892.524c-.568 0-1.03-.47-1.03-1.048 0-.579.462-1.048 1.03-1.048zm-14.358 0c.368 0 .707.2.891.524.184.324.184.724 0 1.048a1.026 1.026 0 01-.891.524c-.569 0-1.03-.47-1.03-1.048 0-.579.461-1.048 1.03-1.048zm10.031-1.475c.925 0 1.675.764 1.675 1.706s-.75 1.705-1.675 1.705-1.674-.763-1.674-1.705c0-.942.75-1.706 1.674-1.706zm-2.626-.684c.362-.082.653-.356.761-.718a1.062 1.062 0 00-.238-1.028 1.017 1.017 0 00-.996-.294c-.547.14-.881.7-.752 1.257.13.558.675.907 1.225.783zm0 16.876c.359-.087.644-.36.75-.72a1.062 1.062 0 00-.237-1.019 1.018 1.018 0 00-.985-.301 1.037 1.037 0 00-.762.717c-.108.361-.017.754.239 1.028.245.263.606.377.953.305l.043-.01zM17.19 3.5a.631.631 0 00.628-.64c0-.355-.279-.64-.628-.64a.631.631 0 00-.628.64c0 .355.28.64.628.64zm-10.38 0a.631.631 0 00.628-.64c0-.355-.28-.64-.628-.64a.631.631 0 00-.628.64c0 .355.279.64.628.64zm-5.182 7.852a.631.631 0 00-.628.64c0 .354.28.639.628.639a.63.63 0 00.627-.606l.001-.034a.62.62 0 00-.628-.64zm5.182 9.13a.631.631 0 00-.628.64c0 .355.279.64.628.64a.631.631 0 00.628-.64c0-.355-.28-.64-.628-.64zm10.38.018a.631.631 0 00-.628.64c0 .355.28.64.628.64a.631.631 0 00.628-.64c0-.355-.279-.64-.628-.64zm5.182-9.148a.631.631 0 00-.628.64c0 .354.279.639.628.639a.631.631 0 00.628-.64c0-.355-.28-.64-.628-.64zm-.384-4.992a.24.24 0 00.244-.249.24.24 0 00-.244-.249.24.24 0 00-.244.249c0 .142.122.249.244.249zM11.991.497a.24.24 0 00.245-.248A.24.24 0 0011.99 0a.24.24 0 00-.244.249c0 .133.108.236.223.247l.021.001zM2.011 6.36a.24.24 0 00.245-.249.24.24 0 00-.244-.249.24.24 0 00-.244.249.24.24 0 00.244.249zm0 11.263a.24.24 0 00-.243.248.24.24 0 00.244.249.24.24 0 00.244-.249.252.252 0 00-.244-.248zm19.995-.018a.24.24 0 00-.245.248.24.24 0 00.245.25.24.24 0 00.244-.25.252.252 0 00-.244-.248z\"></path></svg>", "minimax": "<svg fill=\"currentColor\" fill-rule=\"evenodd\"   viewBox=\"0 0 24 24\"  xmlns=\"http://www.w3.org/2000/svg\"><title>Minimax</title><path d=\"M16.278 2c1.156 0 2.093.927 2.093 2.07v12.501a.74.74 0 00.744.709.74.74 0 00.743-.709V9.099a2.06 2.06 0 012.071-2.049A2.06 2.06 0 0124 9.1v6.561a.649.649 0 01-.652.645.649.649 0 01-.653-.645V9.1a.762.762 0 00-.766-.758.762.762 0 00-.766.758v7.472a2.037 2.037 0 01-2.048 2.026 2.037 2.037 0 01-2.048-2.026v-12.5a.785.785 0 00-.788-.753.785.785 0 00-.789.752l-.001 15.904A2.037 2.037 0 0113.441 22a2.037 2.037 0 01-2.048-2.026V18.04c0-.356.292-.645.652-.645.36 0 .652.289.652.645v1.934c0 .263.142.506.372.638.23.131.514.131.744 0a.734.734 0 00.372-.638V4.07c0-1.143.937-2.07 2.093-2.07zm-5.674 0c1.156 0 2.093.927 2.093 2.07v11.523a.648.648 0 01-.652.645.648.648 0 01-.652-.645V4.07a.785.785 0 00-.789-.78.785.785 0 00-.789.78v14.013a2.06 2.06 0 01-2.07 2.048 2.06 2.06 0 01-2.071-2.048V9.1a.762.762 0 00-.766-.758.762.762 0 00-.766.758v3.8a2.06 2.06 0 01-2.071 2.049A2.06 2.06 0 010 12.9v-1.378c0-.357.292-.646.652-.646.36 0 .653.29.653.646V12.9c0 .418.343.757.766.757s.766-.339.766-.757V9.099a2.06 2.06 0 012.07-2.048 2.06 2.06 0 012.071 2.048v8.984c0 .419.343.758.767.758.423 0 .766-.339.766-.758V4.07c0-1.143.937-2.07 2.093-2.07z\"></path></svg>"};
function brandIcon(name, cls) {
  const s = String(name || '').toLowerCase();
  let key = '';
  if (s.includes('deepseek')) key = 'deepseek';
  else if (s.includes('claude') || s.includes('anthropic')) key = 'claude';
  else if (s.includes('openai') || s.includes('gpt') || s.startsWith('o1') || s.startsWith('o3') || s.startsWith('o4')) key = 'openai';
  else if (s.includes('qwen') || s.includes('dashscope')) key = 'qwen';
  else if (s.includes('kimi') || s.includes('moonshot')) key = 'moonshot';
  else if (s.includes('glm') || s.includes('zhipu') || s.includes('bigmodel')) key = 'zhipu';
  else if (s.includes('minimax')) key = 'minimax';
  if (!key || !BRAND_ICONS[key]) return ico('sparkle', cls);
  return '<span class="ico brand-ico' + (cls ? ' ' + cls : '') + '">' + BRAND_ICONS[key] + '</span>';
}
const ico = (name, cls) => '<span class="ico' + (cls ? ' ' + cls : '') + '">' + (ICONS[name] || '') + '</span>';
document.querySelectorAll('[data-icon]').forEach((el) => { el.innerHTML = ICONS[el.dataset.icon] || ''; });

const $ = (id) => document.getElementById(id);
const esc = (s) => String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
const escA = (s) => esc(s).replace(/'/g, '&#39;');

const EFFORTS = [{ value:'off', label:'关闭' }, { value:'low', label:'低' }, { value:'high', label:'高' }, { value:'max', label:'最大' }];
const CTX_WINDOWS = [{ value:0, label:'默认' }, { value:64000, label:'64K' }, { value:128000, label:'128K' }, { value:200000, label:'200K' }];
const PERMS = [
  { value:'default', label:'默认权限', desc:'写入与命令执行前询问' },
  { value:'acceptEdits', label:'接受编辑', desc:'自动允许文件修改' },
  { value:'plan', label:'计划模式', desc:'仅分析规划，不直接改动' },
  { value:'bypassPermissions', label:'完全访问', desc:'自动允许所有操作', danger:true }
];
const PRESETS = [
  { label:'自定义供应商', name:'custom', protocol:'openai-compat', base_url:'https://api.example.com/v1', model:'', thinking:false },
  { label:'DeepSeek', name:'deepseek', protocol:'openai-compat', base_url:'https://api.deepseek.com/v1', model:'deepseek-chat', thinking:false },
  { label:'Anthropic', name:'anthropic', protocol:'anthropic', base_url:'https://api.anthropic.com', model:'claude-sonnet-4-20250514', thinking:true },
  { label:'OpenAI', name:'openai', protocol:'openai', base_url:'https://api.openai.com/v1', model:'gpt-4o', thinking:false },
  { label:'Kimi', name:'kimi', protocol:'openai-compat', base_url:'https://api.moonshot.cn/v1', model:'moonshot-v1-8k', thinking:false },
  { label:'智谱 BigModel', name:'bigmodel', protocol:'openai-compat', base_url:'https://open.bigmodel.cn/api/paas/v4', model:'glm-4-plus', thinking:false },
  { label:'阿里云百炼', name:'dashscope', protocol:'openai-compat', base_url:'https://dashscope.aliyuncs.com/compatible-mode/v1', model:'qwen-max', thinking:false },
  { label:'MiniMax', name:'minimax', protocol:'openai-compat', base_url:'https://api.minimax.chat/v1', model:'MiniMax-Text-01', thinking:false },
  { label:'火山方舟', name:'ark', protocol:'openai-compat', base_url:'https://ark.cn-beijing.volces.com/api/v3', model:'', thinking:false }
];

// ── State ──
let ws = null, streaming = false, modelState = null, modelPending = false, hasMessages = false;
let allCommands = [], sessions = [], activeSessionId = '', slashCursor = 0, slashFiltered = [];
let providersData = { items: [], activeName: '', needsSetup: false }, editingName = '';
let currentWsName = '', currentWsPath = '', wsChosen = false, wsCollapsed = false, wsMenuTarget = '';
let fileSet = new Set(), fileByName = {}, ctxFilePath = '', previewPath = '';
let curTurn = null, curStepsWrap = null, curStepsBody = null, curStepsToggle = null, curToolNames = [];
let curAssist = null, curStream = '', curThink = null, curThinkText = '', curChain = null;

function relDisplayPath(s) {
  if (!s || !currentWsPath) return String(s || '');
  const norm = String(s);
  return norm.startsWith(currentWsPath) ? norm.slice(currentWsPath.length).replace(/^[\\/]+/, '') || norm : norm;
}
function ensureTurn() {
  clearWelcome();
  if (!curTurn || !$('messages-inner').contains(curTurn)) {
    curTurn = document.createElement('div');
    curTurn.className = 'msg turn-wrap';
    curTurn.innerHTML = '<span class="ai-mark">' + BRAND_SVG + '</span><div class="turn-content"></div>';
    $('messages-inner').appendChild(curTurn);
    curStepsWrap = null; curStepsBody = null; curStepsToggle = null; curToolNames = [];
  }
  return curTurn.querySelector('.turn-content');
}
function ensureStepsBody() {
  const host = ensureTurn();
  if (!curStepsBody) {
    const toggle = document.createElement('div');
    const body = document.createElement('div');
    toggle.className = 'turn-steps-toggle expanded';
    toggle.innerHTML = ico('chevronRight','sm chevron') + '<span class="steps-summary">执行中…</span>';
    body.className = 'turn-steps-body';
    toggle.onclick = () => {
      toggle.classList.toggle('expanded');
      body.classList.toggle('collapsed');
    };
    curStepsWrap = document.createElement('div');
    curStepsToggle = toggle;
    curStepsBody = body;
    curStepsWrap.appendChild(toggle);
    curStepsWrap.appendChild(body);
    host.appendChild(curStepsWrap);
  }
  return curStepsBody;
}
function updateStepsSummary(final = false) {
  if (!curStepsToggle) return;
  const label = curStepsToggle.querySelector('.steps-summary');
  const count = curToolNames.length;
  if (!count) { label.textContent = final ? '思考过程' : '思考中…'; return; }
  const uniq = [...new Set(curToolNames)].slice(0, 4).join(' · ');
  label.textContent = (final ? '已完成 ' : '执行中 ') + count + ' 步' + (uniq ? '（' + uniq + '）' : '');
}
function moveLastAssistIntoSteps() {
  if (!curAssist) return;
  const body = ensureStepsBody();
  curAssist.className = 'step-note';
  const cursor = curAssist.querySelector('.cursor'); if (cursor) cursor.remove();
  body.appendChild(curAssist);
  curAssist = null; curStream = '';
}
function finalizeTurn() {
  if (curAssist) { updateAssistant(curAssist, curStream, false); curAssist = null; curStream = ''; }
  finishThink();
  if (curStepsWrap && curStepsBody && curStepsToggle) {
    updateStepsSummary(true);
    curStepsToggle.classList.remove('expanded');
    curStepsBody.classList.add('collapsed');
  } else if (curTurn) {
    const done = document.createElement('div');
    done.className = 'done-indicator';
    done.style.paddingLeft = '0';
    done.innerHTML = ico('check','sm') + '<span>已完成</span>';
    curTurn.querySelector('.turn-content').appendChild(done);
  }
  curTurn = null; curStepsWrap = null; curStepsBody = null; curStepsToggle = null; curToolNames = []; curChain = null;
}
let autoScroll = true, pingTimer = null, reconnTimer = null;
const toolEls = {};

const send = (type, data = {}) => { if (ws && ws.readyState === WebSocket.OPEN) ws.send(JSON.stringify({ type, data })); };

// ── Markdown + WorkBuddy-style file pill ──
function matchFile(tok) {
  const c = String(tok || '').trim().replace(/^\.\//, '');
  return fileSet.has(c) ? c : (fileByName[c] || '');
}
function renderInline(raw) {
  const slots = [];
  let t = esc(raw).replace(/`([^`\n]+)`/g, (_, code) => {
    const rawTok = code.replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&quot;/g,'"');
    const fp = matchFile(rawTok);
    slots.push(fp ? '<button type="button" class="file-pill" data-file="' + escA(fp) + '">' + ico('file','sm') + '<span>' + code + '</span></button>' : '<code>' + code + '</code>');
    return '\u0000' + (slots.length - 1) + '\u0000';
  });
  t = t.replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>')
       .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
       .replace(/\*([^*\n]+)\*/g, '<em>$1</em>')
       .replace(/\u0000(\d+)\u0000/g, (_, i) => slots[Number(i)]);
  return t;
}
function renderMd(input) {
  const lines = String(input || '').replace(/\r\n/g, '\n').split('\n'), out = [];
  for (let i = 0; i < lines.length; ) {
    const l = lines[i];
    const fence = l.match(/^```(\w*)\s*$/);
    if (fence) {
      const buf = []; i++;
      while (i < lines.length && !/^```\s*$/.test(lines[i])) buf.push(lines[i++]);
      i++;
      out.push('<div class="code-block"><div class="code-head"><span>' + esc(fence[1] || 'code') + '</span><button class="copy-btn" type="button" onclick="copyCode(this)">' + ico('copy','sm') + '<span>复制</span></button></div><pre><code>' + esc(buf.join('\n')) + '</code></pre></div>');
      continue;
    }
    if (/^\s*$/.test(l)) { i++; continue; }
    if (/^(-{3,}|\*{3,}|_{3,})\s*$/.test(l)) { out.push('<hr>'); i++; continue; }
    const h = l.match(/^(#{1,4})\s+(.*)$/);
    if (h) { out.push('<h' + h[1].length + '>' + renderInline(h[2]) + '</h' + h[1].length + '>'); i++; continue; }
    if (/^>\s?/.test(l)) {
      const q = []; while (i < lines.length && /^>\s?/.test(lines[i])) q.push(lines[i++].replace(/^>\s?/, ''));
      out.push('<blockquote>' + q.map(renderInline).join('<br>') + '</blockquote>'); continue;
    }
    if (l.includes('|') && i + 1 < lines.length && /^\s*\|?\s*:?-{2,}/.test(lines[i + 1])) {
      const split = (r) => r.trim().replace(/^\|/,'').replace(/\|$/,'').split('|').map(c => c.trim());
      const head = split(l); i += 2; const rows = [];
      while (i < lines.length && lines[i].includes('|') && !/^\s*$/.test(lines[i])) rows.push(split(lines[i++]));
      out.push('<table><thead><tr>' + head.map(c => '<th>' + renderInline(c) + '</th>').join('') + '</tr></thead><tbody>' + rows.map(r => '<tr>' + head.map((_, k) => '<td>' + renderInline(r[k] || '') + '</td>').join('') + '</tr>').join('') + '</tbody></table>');
      continue;
    }
    if (/^\s*[-*+]\s+/.test(l)) {
      const items = []; while (i < lines.length && /^\s*[-*+]\s+/.test(lines[i])) items.push('<li>' + renderInline(lines[i++].replace(/^\s*[-*+]\s+/, '')) + '</li>');
      out.push('<ul>' + items.join('') + '</ul>'); continue;
    }
    if (/^\s*\d+\.\s+/.test(l)) {
      const items = []; while (i < lines.length && /^\s*\d+\.\s+/.test(lines[i])) items.push('<li>' + renderInline(lines[i++].replace(/^\s*\d+\.\s+/, '')) + '</li>');
      out.push('<ol>' + items.join('') + '</ol>'); continue;
    }
    const p = [];
    while (i < lines.length && !/^\s*$/.test(lines[i]) && !/^(```|#{1,4}\s|>|\s*[-*+]\s|\s*\d+\.\s)/.test(lines[i])) p.push(lines[i++]);
    out.push('<p>' + p.map(renderInline).join('<br>') + '</p>');
  }
  return out.join('');
}
function copyCode(btn) {
  const txt = btn.closest('.code-block').querySelector('code').textContent;
  const lbl = btn.querySelector('span:last-child');
  navigator.clipboard?.writeText(txt).then(() => { lbl.textContent = '已复制'; setTimeout(() => { lbl.textContent = '复制'; }, 1200); }).catch(() => {});
}

// ── Theme & Fullscreen ──
function applyTheme(t) {
  const mode = t === 'dark' ? 'dark' : 'light';
  document.documentElement.dataset.theme = mode;
  $('theme-icon').innerHTML = mode === 'dark' ? ICONS.sun : ICONS.moon;
  $('theme-label').textContent = mode === 'dark' ? '浅色' : '深色';
  try { localStorage.setItem('herocode-theme', mode); } catch {}
}
applyTheme((() => { try { return localStorage.getItem('herocode-theme') || 'light'; } catch { return 'light'; } })());
$('theme-toggle').onclick = () => applyTheme(document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark');

function syncFs() {
  const f = Boolean(document.fullscreenElement);
  $('fs-icon').innerHTML = f ? ICONS.minimize : ICONS.maximize;
  $('fs-label').textContent = f ? '退出' : '全屏';
}
function toggleFs() {
  if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
  else document.documentElement.requestFullscreen?.().catch(() => {});
}
if (!document.fullscreenEnabled) $('fullscreen-toggle').hidden = true;
else {
  $('fullscreen-toggle').onclick = toggleFs;
  document.addEventListener('fullscreenchange', syncFs);
  document.addEventListener('keydown', (e) => { if (e.altKey && e.key.toLowerCase() === 'f') { e.preventDefault(); toggleFs(); } });
}

// ── Recent Workspaces ──
const loadWs = () => { try { const a = JSON.parse(localStorage.getItem('herocode-recent-ws') || '[]'); return Array.isArray(a) ? a.filter(x => x && x.path && x.name) : []; } catch { return []; } };
const writeWs = (list) => { try { localStorage.setItem('herocode-recent-ws', JSON.stringify(list)); } catch {} };
function saveWs(name, path) {
  if (!path) return;
  const raw = loadWs().map(x => {
    if (x.path !== path && x.name === '默认工作区' && name === '默认工作区') {
      const base = String(x.path).split(/[\\/]/).filter(Boolean).pop() || '旧工作区';
      return { ...x, name: base };
    }
    return x;
  });
  const prev = raw.find(x => x.path === path);
  const entry = { name: prev ? prev.name : (name || path), path, pinned: Boolean(prev?.pinned) };
  writeWs([entry, ...raw.filter(x => x.path !== path)].slice(0, 8));
  renderWsPopover();
}
function togglePinWs(path) {
  writeWs(loadWs().map(x => x.path === path ? { ...x, pinned: !x.pinned } : x));
  renderWsPopover(); renderSessions();
}
// 应用内确认框（替代原生 window.confirm，不打断沉浸感）
function appConfirm(title, message, confirmText = '确定', danger = false) {
  return new Promise((resolve) => {
    const modal = $('confirm-modal');
    const okBtn = $('confirm-ok');
    $('confirm-title').textContent = title;
    $('confirm-msg').textContent = message;
    okBtn.textContent = confirmText;
    okBtn.className = danger ? 'btn-danger' : 'btn-primary';
    modal.classList.add('open');
    const done = (val) => {
      modal.classList.remove('open');
      okBtn.onclick = null; $('confirm-cancel').onclick = null; $('confirm-bg').onclick = null;
      resolve(val);
    };
    okBtn.onclick = () => done(true);
    $('confirm-cancel').onclick = () => done(false);
    $('confirm-bg').onclick = () => done(false);
  });
}

let renamingWsPath = '';
function renameWs(path) {
  renamingWsPath = path;
  renderSessions();
}
function removeWs(path) {
  writeWs(loadWs().filter(x => x.path !== path));
  renderWsPopover(); renderSessions();
}
const getWsDisplayName = (path, fallback) => (loadWs().find(x => x.path === path)?.name || fallback || '默认工作区');

// ── Welcome & Messages ──
let userMsgSeq = 0;

function syncWsPickerLabel() {
  const showName = hasMessages || wsChosen;
  $('ws-picker-label').textContent = showName ? (currentWsName || '默认工作区') : '选择分组';
  $('ws-picker-btn').title = '当前工作区：' + (currentWsName || '默认工作区');
}
function renderWelcome() {
  hasMessages = false; curChain = null; userMsgSeq = 0;
  curTurn = null; curStepsWrap = null; curStepsBody = null; curStepsToggle = null; curToolNames = []; curAssist = null; curStream = '';
  $('main').classList.add('is-empty');
  $('chat-title').textContent = '新对话';
  $('messages-inner').innerHTML = '<div class="welcome"><div class="welcome-mark">' + BRAND_SVG + '</div><h1>Hero，今天想处理什么代码任务？</h1><p>在当前工作区读取文件、检索代码或执行命令</p></div>';
  syncWsPickerLabel();
}
function clearWelcome() {
  if (!hasMessages) { $('messages-inner').innerHTML = ''; hasMessages = true; $('main').classList.remove('is-empty'); syncWsPickerLabel(); }
}
const scrollEnd = () => { if (autoScroll) requestAnimationFrame(() => { $('messages').scrollTop = $('messages').scrollHeight; }); };
$('messages').onscroll = () => { const m = $('messages'); autoScroll = m.scrollHeight - m.scrollTop - m.clientHeight < 64; };

function addUser(text) {
  clearWelcome(); curChain = null;
  const userIdx = userMsgSeq++;
  if ($('chat-title').textContent === '新对话' && text) $('chat-title').textContent = text.slice(0, 32);
  const d = document.createElement('div'); d.className = 'msg msg-user';
  const renderBubble = () => {
    d.innerHTML =
      '<div class="content">' + esc(text) + '</div>' +
      '<div class="msg-user-actions">' +
        '<button class="msg-act-btn copy-msg" type="button" title="复制">' + ico('copy','sm') + '</button>' +
        '<button class="msg-act-btn undo-msg" type="button" title="回退">' + ico('undo','sm') + '</button>' +
        '<button class="msg-act-btn edit-msg" type="button" title="编辑">' + ico('edit','sm') + '</button>' +
      '</div>';
    d.querySelector('.copy-msg').onclick = (e) => {
      const btn = e.currentTarget;
      navigator.clipboard?.writeText(text).then(() => {
        btn.innerHTML = ico('check','sm');
        setTimeout(() => { btn.innerHTML = ico('copy','sm'); }, 1200);
      }).catch(() => {});
    };
    d.querySelector('.undo-msg').onclick = async () => {
      if (streaming) return;
      if (!(await appConfirm('回退对话', '将回退到这条消息之前，并把原话放回输入框。确定继续吗？', '回退'))) return;
      $('input').value = text;
      $('input').dispatchEvent(new Event('input'));
      send('rewind_to_user', { userIndex: userIdx });
    };
    d.querySelector('.edit-msg').onclick = () => {
      if (streaming) return;
      d.innerHTML =
        '<div class="msg-edit-card">' +
          '<textarea rows="2"></textarea>' +
          '<div class="msg-edit-foot">' +
            '<span class="msg-edit-note">' + ico('alert','sm') + '<span>编辑后将从此处重新开始对话</span></span>' +
            '<div class="msg-edit-btns">' +
              '<button class="btn-secondary edit-cancel" type="button">取消</button>' +
              '<button class="btn-primary edit-send" type="button">发送</button>' +
            '</div>' +
          '</div>' +
        '</div>';
      const ta = d.querySelector('textarea');
      ta.value = text;
      const resize = () => { ta.style.height = 'auto'; ta.style.height = Math.min(ta.scrollHeight, 220) + 'px'; };
      ta.oninput = resize;
      resize();
      ta.focus();
      ta.setSelectionRange(ta.value.length, ta.value.length);
      const submitEdit = () => {
        const next = ta.value.trim();
        if (!next || streaming) return;
        streaming = true; updateUI(false);
        send('rewind_to_user', { userIndex: userIdx, newContent: next });
      };
      d.querySelector('.edit-cancel').onclick = renderBubble;
      d.querySelector('.edit-send').onclick = submitEdit;
      ta.onkeydown = (e) => {
        if (e.isComposing || e.keyCode === 229) return;
        if (e.key === 'Escape') { e.preventDefault(); renderBubble(); }
        if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); submitEdit(); }
      };
    };
  };
  renderBubble();
  $('messages-inner').appendChild(d); scrollEnd();
}
function addAssistant(standalone = false) {
  if (standalone) {
    clearWelcome();
    const d = document.createElement('div'); d.className = 'msg msg-assistant';
    d.innerHTML = '<span class="ai-mark">' + BRAND_SVG + '</span><div class="content"></div>';
    $('messages-inner').appendChild(d); scrollEnd(); return d;
  }
  const host = ensureTurn();
  const d = document.createElement('div'); d.className = 'turn-final';
  d.innerHTML = '<div class="content"></div>';
  host.appendChild(d); scrollEnd(); return d;
}
function updateAssistant(el, text, live) {
  const c = el.querySelector('.content');
  const m = text.match(/^<think>([\s\S]*?)<\/think>\s*([\s\S]*)$/);
  if (m) {
    c.innerHTML = (m[1].trim() ? '<div class="thinking-block"><div class="thinking-header" onclick="toggleBlk(this)">' + ico('chevronRight','sm chevron') + '<span>已思考</span></div><div class="thinking-body">' + esc(m[1].trim()) + '</div></div>' : '') + (m[2].trim() ? renderMd(m[2].trim()) : '') + (live ? '<span class="cursor"></span>' : '');
  } else if (text.startsWith('<think>') && live) {
    c.innerHTML = '<div class="thinking-block"><div class="thinking-header" onclick="toggleBlk(this)">' + ico('chevronRight','sm chevron') + '<span>思考中…</span></div><div class="thinking-body">' + esc(text.replace(/^<think>\s*/,'')) + '</div></div><span class="cursor"></span>';
  } else {
    c.innerHTML = renderMd(text) + (live ? '<span class="cursor"></span>' : '');
  }
  scrollEnd();
}
function toggleBlk(h) { h.classList.toggle('expanded'); h.nextElementSibling.classList.toggle('show'); }
function addSystem(t) { if (!t) return; clearWelcome(); const d = document.createElement('div'); d.className = 'msg msg-system'; d.textContent = t; $('messages-inner').appendChild(d); scrollEnd(); }
function addError(t) { clearWelcome(); const d = document.createElement('div'); d.className = 'msg msg-error'; d.innerHTML = ico('alert','sm') + '<span>' + esc(t) + '</span>'; $('messages-inner').appendChild(d); scrollEnd(); }
function finishThink() { if (curThink) { curThink.querySelector('span:last-child').textContent = '已思考'; curThink = null; curThinkText = ''; } }
function ensureChain() {
  clearWelcome();
  if (!curChain || !$('messages-inner').contains(curChain)) { curChain = document.createElement('div'); curChain.className = 'tool-chain'; $('messages-inner').appendChild(curChain); }
  return curChain;
}
function addToolUse(data) {
  moveLastAssistIntoSteps();
  const body = ensureStepsBody();
  curToolNames.push(data.toolName || 'tool');
  updateStepsSummary(false);
  const args = data.args && typeof data.args === 'object' ? data.args : null;
  const rawPrev = args ? (args.command || args.file_path || args.pattern || args.path || args.query || '') : '';
  const preview = relDisplayPath(rawPrev);
  const d = document.createElement('div'); d.className = 'tool-block';
  d.innerHTML = '<div class="tool-header" onclick="toggleBlk(this)">' + ico('chevronRight','sm chevron') + '<span class="tool-name">' + esc(data.toolName || 'tool') + '</span><span class="tool-preview">' + esc(preview) + '</span><span class="tool-status loading">运行中</span></div><div class="tool-body">' + (args ? '<div style="margin-bottom:8px;"><div class="tool-section-label">参数</div>' + esc(JSON.stringify(args, null, 2)) + '</div>' : '') + '<div class="tool-out-wrap" hidden><div class="tool-section-label">输出</div><div class="tool-out"></div></div></div>';
  body.appendChild(d); toolEls[(data.toolName || '') + '_' + (data.toolId || '')] = d; scrollEnd();
}
function updateToolResult(data) {
  const k = (data.toolName || '') + '_' + (data.toolId || ''), d = toolEls[k];
  const out = data.output ? (data.output.length > 5000 ? data.output.slice(0, 5000) + '\n…（已截断）' : data.output) : '';
  const cls = data.isError ? 'err' : 'ok';
  const badge = data.isError ? ico('x','sm') : ico('check','sm');
  if (d) {
    const s = d.querySelector('.tool-status'); s.className = 'tool-status ' + cls; s.innerHTML = badge;
    if (out) { d.querySelector('.tool-out-wrap').hidden = false; d.querySelector('.tool-out').textContent = out; }
    delete toolEls[k];
  } else {
    const body = ensureStepsBody();
    const b = document.createElement('div'); b.className = 'tool-block';
    b.innerHTML = '<div class="tool-header" onclick="toggleBlk(this)">' + ico('chevronRight','sm chevron') + '<span class="tool-name">' + esc(data.toolName || 'tool') + '</span><span class="tool-preview"></span><span class="tool-status ' + cls + '">' + badge + '</span></div><div class="tool-body">' + esc(out) + '</div>';
    body.appendChild(b);
  }
  scrollEnd();
}
function addPermCard(data) {
  const body = ensureStepsBody();
  const id = escA(data.id || ''), d = document.createElement('div'); d.className = 'action-card'; d.style.marginLeft = '0'; d.id = 'perm-' + (data.id || '');
  d.innerHTML = '<div class="action-title">' + ico('shield','sm') + '<span>需要权限确认：' + esc(data.toolName || '') + '</span></div><div class="action-desc">' + esc(data.description || '') + '</div><div class="action-buttons"><button class="btn-primary" type="button" onclick="replyPerm(\'' + id + '\',\'allow\')">允许</button><button class="btn-secondary" type="button" onclick="replyPerm(\'' + id + '\',\'allowAlways\')">始终允许</button><button class="btn-danger" type="button" onclick="replyPerm(\'' + id + '\',\'deny\')">拒绝</button></div>';
  body.appendChild(d); scrollEnd();
}
function replyPerm(id, response) {
  send('permission_response', { id, response });
  const el = $('perm-' + id);
  if (!el) return;
  if (response === 'deny') {
    el.className = 'action-card resolved';
    el.innerHTML = ico('x','sm') + '<span>已拒绝</span>';
  } else {
    el.remove();
  }
}
function addAskCard(data) {
  clearWelcome(); curChain = null;
  const id = escA(data.id || ''), qs = data.questions || [], d = document.createElement('div'); d.className = 'action-card'; d.id = 'ask-' + (data.id || '');
  d.innerHTML = '<div class="action-title">' + ico('help','sm') + '<span>需要你的确认</span></div>' + qs.map((q, qi) =>
    '<div style="margin-bottom:10px;"><div style="font-weight:500;margin-bottom:5px;">' + esc(q.question || q.Text || '') + '</div>' +
    (q.options || q.Options || []).map(o => '<label style="display:flex;gap:7px;padding:3px 0;font-size:12.5px;"><input type="radio" name="ask_' + id + '_' + qi + '" value="' + escA(o.label || o.Label || '') + '"><span>' + esc(o.label || o.Label || '') + '</span></label>').join('') +
    '<label style="display:flex;gap:7px;padding:3px 0;font-size:12.5px;"><input type="radio" name="ask_' + id + '_' + qi + '" value="__other__"><span>其他</span><input id="ask_o_' + id + '_' + qi + '" style="flex:1;padding:3px 7px;border:1px solid var(--line);border-radius:6px;background:var(--bg);"></label></div>'
  ).join('') + '<button class="btn-primary" type="button" onclick="replyAsk(\'' + id + '\',' + qs.length + ')">提交</button>';
  $('messages-inner').appendChild(d); scrollEnd();
}
function replyAsk(id, n) {
  const answers = {};
  for (let i = 0; i < n; i++) {
    let v = ''; document.querySelectorAll('input[name="ask_' + id + '_' + i + '"]').forEach(r => { if (r.checked) v = r.value === '__other__' ? $('ask_o_' + id + '_' + i).value : r.value; });
    answers['question_' + i] = v;
  }
  send('ask_user_response', { id, answers });
  const el = $('ask-' + id); if (el) { el.className = 'action-card resolved'; el.innerHTML = ico('check','sm') + '<span>已提交回答</span>'; }
}

// ── Sidebar Workspace Tree ──
function showWsMenu(x, y, path, isCur) {
  closeAll(); wsMenuTarget = path;
  const item = loadWs().find(w => w.path === path);
  $('ws-menu-pin-label').textContent = item?.pinned ? '取消置顶' : '置顶';
  $('ws-menu-remove').hidden = isCur; $('ws-menu-divider').hidden = isCur;
  const m = $('ws-group-menu'); m.hidden = false;
  m.style.left = Math.max(8, Math.min(x, window.innerWidth - 172)) + 'px';
  m.style.top = Math.max(8, Math.min(y, window.innerHeight - 160)) + 'px';
}
function renderSessions() {
  const box = $('session-list'); box.innerHTML = '';
  const all = loadWs();
  const ordered = [];
  if (currentWsPath) {
    const cur = all.find(w => w.path === currentWsPath) || { name: currentWsName || '默认工作区', path: currentWsPath, pinned: false };
    ordered.push({ ...cur, isCurrent: true });
  }
  all.filter(w => w.path !== currentWsPath).forEach(w => ordered.push({ ...w, isCurrent: false }));
  ordered.sort((a, b) => (b.pinned ? 1 : 0) - (a.pinned ? 1 : 0));

  ordered.forEach((w) => {
    const grp = document.createElement('div'); grp.className = 'ws-group';
    const hdr = document.createElement('div'); hdr.className = 'ws-row' + (w.isCurrent ? ' active' : '');
    const leadIco = w.pinned ? 'pin' : (w.isCurrent ? (wsCollapsed ? 'chevronRight' : 'chevronDown') : 'folder');
    if (renamingWsPath === w.path) {
      hdr.innerHTML = ico(leadIco, 'sm') + '<input class="ws-rename-input" type="text" style="flex:1;min-width:0;padding:2px 6px;border-radius:5px;border:1px solid var(--line-2);background:var(--surface);font-size:13px;outline:none;">';
      const inp = hdr.querySelector('input');
      inp.value = w.name;
      let committed = false;
      const finish = (save) => {
        if (committed) return; committed = true;
        const val = inp.value.trim();
        if (save && val) {
          writeWs(loadWs().map(x => x.path === w.path ? { ...x, name: val } : x));
          if (w.path === currentWsPath) { currentWsName = val; if (wsChosen) $('ws-picker-label').textContent = val; }
          renderWsPopover();
        }
        renamingWsPath = ''; renderSessions();
      };
      inp.onkeydown = (e) => {
        if (e.isComposing || e.keyCode === 229) return;
        if (e.key === 'Enter') { e.preventDefault(); finish(true); }
        if (e.key === 'Escape') { e.preventDefault(); finish(false); }
      };
      inp.onblur = () => finish(true);
      requestAnimationFrame(() => { inp.focus(); inp.select(); });
    } else {
      hdr.innerHTML =
        ico(leadIco, 'sm') +
        '<span class="ws-row-name" title="' + escA(w.name) + '">' + esc(w.name) + '</span>' +
        '<div class="ws-row-actions">' +
          '<button class="side-ico-btn ws-new" type="button" title="在此分组新建任务">' + ico('plus','sm') + '</button>' +
          '<button class="side-ico-btn ws-more" type="button" title="更多操作">' + ico('more','sm') + '</button>' +
        '</div>';
      hdr.onclick = (e) => {
        if (e.target.closest('.ws-row-actions')) return;
        if (w.isCurrent) { wsCollapsed = !wsCollapsed; renderSessions(); }
        else if (!streaming) { wsChosen = true; send('switch_workspace', { path: w.path }); }
      };
      hdr.oncontextmenu = (e) => { e.preventDefault(); showWsMenu(e.clientX, e.clientY, w.path, w.isCurrent); };
      hdr.querySelector('.ws-new').onclick = (e) => {
        e.stopPropagation();
        if (streaming) return;
        if (w.isCurrent) send('new_session');
        else { wsChosen = true; send('switch_workspace', { path: w.path }); }
      };
      hdr.querySelector('.ws-more').onclick = (e) => {
        e.stopPropagation();
        const rc = e.currentTarget.getBoundingClientRect();
        showWsMenu(rc.left, rc.bottom + 4, w.path, w.isCurrent);
      };
    }
    grp.appendChild(hdr);
    if (w.isCurrent && !wsCollapsed) {
      const kids = document.createElement('div'); kids.className = 'ws-children';
      if (!sessions.length) kids.innerHTML = '<div class="empty-hint">暂无会话</div>';
      sessions.forEach((s) => {
        const btn = document.createElement('button'); btn.type = 'button';
        btn.className = 'session-item' + (s.id === activeSessionId ? ' active' : '');
        const title = s.title || '未命名会话'; btn.title = title;
        btn.innerHTML = '<span class="session-title">' + esc(title) + '</span><span class="session-del" title="删除">' + ico('x','sm') + '</span>';
        btn.onclick = async (e) => {
          if (e.target.closest('.session-del')) {
            e.stopPropagation();
            if (!streaming && await appConfirm('删除会话', '确定删除会话 “' + title + '” 吗？此操作无法撤销。', '删除', true)) {
              send('delete_session', { sessionId: s.id });
            }
            return;
          }
          if (streaming || (s.id === activeSessionId && hasMessages)) return;
          $('app').classList.remove('sidebar-open'); send('resume_session', { sessionId: s.id });
        };
        kids.appendChild(btn);
      });
      grp.appendChild(kids);
    }
    box.appendChild(grp);
  });
}

// ── Popovers (Workspace / Permission / Model+Effort) ──
function closeAll() {
  ['ws-popover','perm-popover','model-popover','plus-popover','context-menu','ws-group-menu','model-flyout','effort-sub','ctx-sub'].forEach(id => { $(id).hidden = true; });
  ['ws-picker-btn','perm-picker-btn','model-picker-btn','input-plus'].forEach(id => { $(id).setAttribute('aria-expanded','false'); });
}
function togglePop(btnId, popId) {
  const btn = $(btnId), pop = $(popId); if (btn.disabled) return;
  const open = pop.hidden; closeAll();
  if (open) { pop.hidden = false; btn.setAttribute('aria-expanded', 'true'); }
}
function renderWsPopover() {
  const box = $('ws-recent-options'); box.innerHTML = '';
  const list = loadWs();
  (list.length ? list : (currentWsPath ? [{ name: currentWsName, path: currentWsPath }] : [])).forEach((w) => {
    const active = w.path === currentWsPath, b = document.createElement('button');
    b.type = 'button'; b.className = 'pop-item' + (active ? ' active' : ''); b.title = w.path;
    b.innerHTML = '<span class="pop-item-row">' + ico('folder','sm') + '<span class="pop-item-title">' + esc(w.name) + '</span></span>' + (active ? ico('check','sm') : '');
    b.onclick = () => { closeAll(); if (!active && !streaming) { wsChosen = true; send('switch_workspace', { path: w.path }); } };
    box.appendChild(b);
  });
}
function renderPermPicker() {
  const mode = modelState?.permissionMode || 'default';
  const cur = PERMS.find(p => p.value === mode) || PERMS[0];
  $('perm-picker-label').textContent = cur.label;
  $('perm-picker-btn').classList.toggle('danger-text', Boolean(cur.danger));
  const box = $('perm-options'); box.innerHTML = '';
  PERMS.forEach((p) => {
    const active = p.value === mode, b = document.createElement('button');
    b.type = 'button'; b.className = 'pop-item' + (active ? ' active' : '');
    b.innerHTML = '<div class="pop-item-main"><span class="pop-item-title' + (p.danger ? ' danger-text' : '') + '">' + esc(p.label) + '</span><span class="pop-item-desc">' + esc(p.desc) + '</span></div>' + (active ? ico('check','sm') : '');
    b.onclick = async () => {
      if (streaming) return;
      if (p.value === 'bypassPermissions' && mode !== 'bypassPermissions') {
        closeAll();
        if (!(await appConfirm('切换到完全访问', '完全访问会自动允许文件写入与命令执行，确定切换吗？', '确认切换', true))) return;
      }
      send('set_permission_mode', { mode: p.value }); closeAll();
    };
    box.appendChild(b);
  });
}
let flyoutHideTimer = null;
function placeSide(el, anchorRect, w, h, gap = 6) {
  let left = anchorRect.right + gap;
  if (left + w > window.innerWidth - 10) left = Math.max(10, anchorRect.left - w - gap);
  const top = Math.max(10, Math.min(anchorRect.top - 4, window.innerHeight - h - 10));
  el.style.left = left + 'px';
  el.style.top = top + 'px';
}
function showModelFlyout(opt, rowEl) {
  if (flyoutHideTimer) { clearTimeout(flyoutHideTimer); flyoutHideTimer = null; }
  const actProv = modelState?.activeProvider || '';
  const eff = modelState?.reasoningEffort || 'off';
  const ctx = modelState?.contextWindow || 0;
  $('flyout-ico').innerHTML = brandIcon((opt.provider || actProv) + ' ' + opt.model, 'sm');
  $('flyout-title').textContent = opt.model;
  $('flyout-badge').textContent = opt.provider || '';
  $('flyout-effort-val').textContent = (EFFORTS.find(e => e.value === eff) || EFFORTS[0]).label;
  $('flyout-ctx-val').textContent = (CTX_WINDOWS.find(c => c.value === ctx) || CTX_WINDOWS[0]).label;
  const fly = $('model-flyout');
  $('effort-sub').hidden = true; $('ctx-sub').hidden = true;
  fly.hidden = false;
  placeSide(fly, rowEl.getBoundingClientRect(), 236, 130);
}
function showSubMenu(subId, anchorEl, items, activeVal, onPick) {
  if (flyoutHideTimer) { clearTimeout(flyoutHideTimer); flyoutHideTimer = null; }
  $('effort-sub').hidden = subId !== 'effort-sub';
  $('ctx-sub').hidden = subId !== 'ctx-sub';
  const sub = $(subId);
  sub.innerHTML = '';
  items.forEach((it) => {
    const active = it.value === activeVal;
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'pop-item' + (active ? ' active' : '');
    b.innerHTML = '<span>' + esc(it.label) + '</span>' + (active ? ico('check','sm') : '');
    b.onclick = () => { onPick(it.value); sub.hidden = true; };
    sub.appendChild(b);
  });
  sub.hidden = false;
  placeSide(sub, anchorEl.getBoundingClientRect(), 132, items.length * 36 + 12);
}
function scheduleHideFlyout() {
  if (flyoutHideTimer) clearTimeout(flyoutHideTimer);
  flyoutHideTimer = setTimeout(() => {
    $('model-flyout').hidden = true;
    $('effort-sub').hidden = true;
    $('ctx-sub').hidden = true;
  }, 160);
}
['model-flyout','effort-sub','ctx-sub'].forEach((id) => {
  $(id).onclick = (e) => e.stopPropagation();
  $(id).onmouseenter = () => { if (flyoutHideTimer) { clearTimeout(flyoutHideTimer); flyoutHideTimer = null; } };
  $(id).onmouseleave = scheduleHideFlyout;
});
$('flyout-effort-btn').onmouseenter = () => {
  showSubMenu('effort-sub', $('flyout-effort-btn'), EFFORTS, modelState?.reasoningEffort || 'off', (val) => {
    if (!streaming) send('set_reasoning_effort', { effort: val });
  });
};
$('flyout-ctx-btn').onmouseenter = () => {
  showSubMenu('ctx-sub', $('flyout-ctx-btn'), CTX_WINDOWS, modelState?.contextWindow || 0, (val) => {
    if (!streaming) send('set_context_window', { contextWindow: val });
  });
};

function renderModelPicker() {
  if (!modelState) { $('model-picker-label').textContent = '连接中…'; $('model-effort-badge').textContent = ''; return; }
  const act = modelState.active || '', actProv = modelState.activeProvider || '', eff = modelState.reasoningEffort || 'off';
  const em = EFFORTS.find(e => e.value === eff);
  $('model-picker-ico').outerHTML = brandIcon(actProv + ' ' + act, 'sm').replace('class="ico', 'id="model-picker-ico" class="ico');
  $('model-picker-label').textContent = act || '选择模型';
  $('model-effort-badge').textContent = eff !== 'off' && em ? '· ' + em.label : '';
  const mBox = $('model-options'); mBox.innerHTML = '';
  const opts = Array.isArray(modelState.allOptions) && modelState.allOptions.length
    ? modelState.allOptions
    : (modelState.models || []).map(id => ({ provider: actProv, model: id }));
  opts.forEach((opt) => {
    const active = opt.model === act && (!opt.provider || !actProv || opt.provider === actProv);
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'pop-item' + (active ? ' active' : '');
    const hint = (opt.provider && opts.some(o => o.provider && o.provider !== opt.provider))
      ? '<span class="pill-dim" style="font-size:11px;margin-left:4px;">' + esc(opt.provider) + '</span>'
      : '';
    b.innerHTML = '<span class="pop-item-row">' + brandIcon(opt.provider + ' ' + opt.model, 'sm') + '<span class="pop-item-title">' + esc(opt.model) + '</span>' + hint + '</span>' + (active ? ico('check','sm') : '');
    b.onmouseenter = () => showModelFlyout(opt, b);
    b.onmouseleave = scheduleHideFlyout;
    b.onclick = () => {
      if (!streaming && !active) {
        modelPending = true; updateUI(false);
        send('select_model', { model: opt.model, provider: opt.provider || '' });
      }
      closeAll();
    };
    mBox.appendChild(b);
  });
  const st = modelState.loading ? '正在读取模型列表…' : (modelState.catalogError || '');
  $('model-status').textContent = st; $('model-retry').hidden = !modelState.catalogError; $('model-notice').hidden = !st && $('model-retry').hidden;
}

// ── File Preview Split Pane & Context Menu ──
function openPreview(p) { send('read_workspace_file', { path: p }); }
function downloadFile(p) { const a = document.createElement('a'); a.href = '/download?path=' + encodeURIComponent(p); a.download = ''; document.body.appendChild(a); a.click(); a.remove(); }
function attachFile(p) { const t = '@' + p + ' ', v = $('input').value; $('input').value = v ? (v.endsWith(' ') ? v + t : v + ' ' + t) : t; $('input').focus(); $('input').dispatchEvent(new Event('input')); }
function showCtx(x, y, path) {
  closeAll(); ctxFilePath = path;
  const m = $('context-menu'); m.hidden = false;
  m.style.left = Math.max(8, Math.min(x, window.innerWidth - 176)) + 'px';
  m.style.top = Math.max(8, Math.min(y, window.innerHeight - 164)) + 'px';
}

// ── Settings Modal ──
function setFb(id, text, isErr) { const el = $(id); el.textContent = text || ''; el.className = 'feedback' + (text ? (isErr ? ' err' : ' ok') : ''); }
function renderPresets() {
  const g = $('preset-grid'); g.innerHTML = '';
  PRESETS.forEach((p) => {
    const b = document.createElement('button'); b.type = 'button'; b.className = 'preset-card';
    b.innerHTML = '<div style="display:flex;align-items:center;gap:10px;">' + brandIcon(p.name, '') + '<div><div style="font-weight:500;font-size:13.5px;">' + esc(p.label) + '</div><div class="field-hint">' + esc(p.protocol) + '</div></div></div>' + ico('chevronRight','sm');
    b.onclick = () => openProvForm(p, true); g.appendChild(b);
  });
}
function renderProvList() {
  const l = $('provider-list'); l.innerHTML = '';
  const items = providersData.items || [];
  if (!items.length) { l.innerHTML = '<div class="empty-hint">暂未配置供应商</div>'; return; }
  items.forEach((it) => {
    const b = document.createElement('button'); b.type = 'button';
    b.className = 'prov-item' + (editingName === it.name && !$('provider-form').hidden ? ' selected' : '');
    b.innerHTML = '<span class="dot' + (it.active ? ' ok' : '') + '"></span><div style="min-width:0;"><div class="pop-item-title">' + esc(it.name) + '</div><div class="field-hint pop-item-title">' + esc(it.model || '') + '</div></div>';
    b.onclick = () => openProvForm(it, false); l.appendChild(b);
  });
}
function showPresets() { editingName = ''; $('preset-view').hidden = false; $('provider-form').hidden = true; setFb('pf-feedback','',false); renderProvList(); }
const PROTOCOLS = [
  { value: 'openai-compat', label: 'OpenAI 兼容' },
  { value: 'openai', label: 'OpenAI Responses' },
  { value: 'anthropic', label: 'Anthropic Messages' }
];
function setProtocolValue(val, autoUrl = false) {
  const found = PROTOCOLS.find(p => p.value === val) || PROTOCOLS[0];
  $('pf-protocol').value = found.value;
  $('pf-proto-label').textContent = found.label;
  if (autoUrl) {
    const url = $('pf-base-url').value.trim();
    if (found.value === 'anthropic') {
      if (/open\.bigmodel\.cn\/api\/(coding\/)?paas\/v4\/?$/.test(url)) $('pf-base-url').value = 'https://open.bigmodel.cn/api/anthropic';
      else if (/api\.z\.ai\/api\/(coding\/)?paas\/v4\/?$/.test(url)) $('pf-base-url').value = 'https://api.z.ai/api/anthropic';
    } else {
      if (/open\.bigmodel\.cn\/api\/anthropic\/?$/.test(url)) $('pf-base-url').value = 'https://open.bigmodel.cn/api/paas/v4';
      else if (/api\.z\.ai\/api\/anthropic\/?$/.test(url)) $('pf-base-url').value = 'https://api.z.ai/api/paas/v4';
    }
  }
}
function renderProtocolMenu() {
  const pop = $('pf-proto-pop'); pop.innerHTML = '';
  const cur = $('pf-protocol').value;
  PROTOCOLS.forEach((p) => {
    const active = p.value === cur;
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'pop-item' + (active ? ' active' : '');
    b.innerHTML = '<span>' + esc(p.label) + '</span>' + (active ? ico('check','sm') : '');
    b.onclick = () => { setProtocolValue(p.value, true); pop.hidden = true; $('pf-proto-btn').setAttribute('aria-expanded','false'); };
    pop.appendChild(b);
  });
}

function openProvForm(it, isNew) {
  editingName = isNew ? '' : (it.name || '');
  $('preset-view').hidden = true; $('provider-form').hidden = false;
  $('provider-form-title').textContent = isNew ? '添加供应商' : '编辑供应商';
  $('back-to-presets').hidden = !isNew;
  $('pf-name').value = it.name || ''; setProtocolValue(it.protocol || 'openai-compat', false);
  $('pf-base-url').value = it.base_url || ''; $('pf-model').value = it.model || '';
  $('pf-model-pop').hidden = true; $('pf-proto-pop').hidden = true;
  $('pf-api-key').value = ''; $('pf-thinking').checked = Boolean(it.thinking);
  $('pf-key-hint').textContent = !isNew && it.hasKey ? '已保存密钥；留空则保持不变' : '请输入可用 API Key';
  $('pf-delete').hidden = isNew;
  $('pf-activate').hidden = isNew || Boolean(it.active);
  setFb('pf-feedback','',false); renderProvList();
}
function openSettings() {
  $('app').classList.remove('sidebar-open'); $('settings-modal').classList.add('open');
  send('list_providers');
  showPresets();
}

// ── Workspace Browser Modal ──
function openWsBrowser(path) { $('ws-feedback').textContent = ''; $('workspace-modal').classList.add('open'); send('browse_dirs', { path: path || '' }); }
function pickWorkspace() {
  closeAll();
  wsChosen = true;
  if (ws && ws.readyState === WebSocket.OPEN && !streaming) send('pick_workspace_native');
  else openWsBrowser('');
}
function renderDirs(data) {
  const b = $('ws-dir-list'); b.innerHTML = '';
  if (data.parent) {
    const up = document.createElement('button'); up.type = 'button'; up.className = 'pop-item';
    up.innerHTML = '<span class="pop-item-row">' + ico('arrowLeft','sm') + '<span>返回上级目录</span></span>';
    up.onclick = () => send('browse_dirs', { path: data.parent }); b.appendChild(up);
  }
  const dirs = data.dirs || [];
  if (!dirs.length) { b.insertAdjacentHTML('beforeend', '<div class="empty-hint">无子文件夹</div>'); return; }
  dirs.forEach((d) => {
    const btn = document.createElement('button'); btn.type = 'button'; btn.className = 'pop-item';
    btn.innerHTML = '<span class="pop-item-row">' + ico('folder','sm') + '<span>' + esc(d.name) + '</span></span>';
    btn.onclick = () => send('browse_dirs', { path: d.path }); b.appendChild(btn);
  });
}

// ── WebSocket ──
function setConn(ok, text) {
  $('conn-status').className = 'status-pill' + (ok ? ' ok' : '');
  $('conn-status').innerHTML = '<span class="dot ' + (ok ? 'ok' : 'err') + '"></span><span class="status-text">' + esc(text) + '</span>';
}
function connect() {
  if (reconnTimer) clearTimeout(reconnTimer);
  if (pingTimer) clearInterval(pingTimer);
  if (ws) { try { ws.onclose = null; ws.close(); } catch {} }
  ws = new WebSocket((location.protocol === 'https:' ? 'wss:' : 'ws:') + '//' + location.host + '/ws');
  ws.onopen = () => { setConn(true, '已连接'); send('list_models'); send('list_sessions'); updateUI(false); pingTimer = setInterval(() => send('ping'), 10000); };
  ws.onclose = () => { setConn(false, '重连中'); modelState = null; modelPending = false; streaming = false; updateUI(false); clearInterval(pingTimer); reconnTimer = setTimeout(connect, 2500); };
  ws.onmessage = (e) => { try { handle(JSON.parse(e.data)); } catch {} };
}
function handle(msg) {
  const d = msg.data || {};
  switch (msg.type) {
    case 'connected':
      activeSessionId = d.session || ''; currentWsPath = d.cwd || '';
      currentWsName = getWsDisplayName(currentWsPath, wsChosen ? (d.cwdName || currentWsPath.split(/[\\/]/).filter(Boolean).pop() || '默认工作区') : '默认工作区');
      syncWsPickerLabel();
      saveWs(currentWsName, currentWsPath); renderSessions(); break;
    case 'sessions': sessions = Array.isArray(d) ? d : []; renderSessions(); break;
    case 'workspace_files':
      fileSet = new Set(); fileByName = {};
      (Array.isArray(d) ? d : []).forEach(f => { fileSet.add(f.path); if (!fileByName[f.name]) fileByName[f.name] = f.path; }); break;
    case 'providers': providersData = d; $('setup-banner').hidden = !d.needsSetup; renderProvList(); break;
    case 'provider_error': setFb('pf-feedback', d.message || '保存失败', true); break;
    case 'provider_saved': setFb('pf-feedback', '已保存并生效', false); editingName = d.name || ''; $('pf-api-key').value = ''; $('pf-key-hint').textContent = '已保存密钥；留空则保持不变'; break;
    case 'provider_models': {
      $('pf-fetch-models').disabled = false;
      $('pf-fetch-models').textContent = '获取';
      const ids = Array.isArray(d.models) ? d.models : [];
      if (d.error) { setFb('pf-feedback', d.error, true); break; }
      setFb('pf-feedback', '已获取到 ' + ids.length + ' 个模型', false);
      const pop = $('pf-model-pop'); pop.innerHTML = '';
      ids.forEach((mid) => {
        const b = document.createElement('button');
        b.type = 'button'; b.className = 'pop-item' + ($('pf-model').value.trim() === mid ? ' active' : '');
        b.innerHTML = '<span class="pop-item-row">' + brandIcon(mid, 'sm') + '<span class="pop-item-title">' + esc(mid) + '</span></span>';
        b.onclick = () => { $('pf-model').value = mid; pop.hidden = true; };
        pop.appendChild(b);
      });
      pop.hidden = !ids.length;
      break;
    }
    case 'model_selection': modelPending = false; if (d.selectionError) addSystem(d.selectionError);
    case 'model_state': modelState = d; renderModelPicker(); renderPermPicker(); updateUI(false); break;
    case 'commands': allCommands = Array.isArray(d) ? d : []; break;
    case 'system': addSystem(d.message); break;
    case 'clear': renderWelcome(); break;
    case 'command_done': streaming = false; updateUI(); break;
    case 'replay_user': addUser(d.content || ''); break;
    case 'replay_assistant': updateAssistant(addAssistant(true), d.content || '', false); break;
    case 'stream_text': finishThink(); curChain = null; if (!curAssist) { curAssist = addAssistant(false); curStream = ''; } curStream += d.text || ''; updateAssistant(curAssist, curStream, true); break;
    case 'stream_end': if (curAssist) updateAssistant(curAssist, curStream, false); break;
    case 'thinking_text': if (!curThink) { const body = ensureStepsBody(); curThink = document.createElement('div'); curThink.className = 'thinking-block'; curThink.innerHTML = '<div class="thinking-header" onclick="toggleBlk(this)">' + ico('chevronRight','sm chevron') + '<span>思考中…</span></div><div class="thinking-body"></div>'; body.appendChild(curThink); } curThinkText += d.text || ''; curThink.querySelector('.thinking-body').textContent = curThinkText; scrollEnd(); break;
    case 'tool_use': finishThink(); addToolUse(d); break;
    case 'tool_result': updateToolResult(d); break;
    case 'permission_request': addPermCard(d); break;
    case 'ask_user': addAskCard(d); break;
    case 'loop_complete':
      finalizeTurn();
      streaming = false; updateUI(); scrollEnd(); send('list_sessions'); break;
    case 'usage': {
      const i = d.inputTokens || 0, o = d.outputTokens || 0;
      const fmt = (n) => n >= 1000 ? (n / 1000).toFixed(1) + 'K' : String(n);
      $('token-info').textContent = (i > 0 || o > 0) ? (fmt(i) + ' / ' + fmt(o)) : '';
      $('token-info').title = '输入 / 输出 Token';
      break;
    }
    case 'error': curChain = null; curTurn = null; curStepsWrap = null; curStepsBody = null; curStepsToggle = null; curToolNames = []; curAssist = null; curStream = ''; addError(d.message || '发生错误'); streaming = false; updateUI(); break;
    case 'compact': addSystem(d.message || '已压缩上下文'); break;
    case 'retry': addSystem('正在重试：' + (d.reason || '')); break;
    case 'file_preview': {
      previewPath = d.error ? '' : (d.path || '');
      const pName = d.name || '文件预览';
      const pSub = d.error ? '' : ((d.path && d.path !== pName ? d.path : '') + (d.truncated ? '（仅显示前部分）' : ''));
      $('preview-title').textContent = d.error ? '无法预览' : pName;
      $('preview-path').textContent = pSub;
      $('preview-path').hidden = !pSub;
      $('preview-content').textContent = d.error || d.content || '';
      $('preview-pane').hidden = false; break;
    }
    case 'dir_listing': $('ws-path-input').value = d.current || ''; renderDirs(d); break;
    case 'workspace_error': setFb('ws-feedback', d.message || '切换失败', true); break;
    case 'native_picker_unavailable': openWsBrowser(''); break;
    case 'workspace_switched': $('workspace-modal').classList.remove('open'); setFb('ws-feedback','',false); break;
  }
}

// ── UI & Slash Menu ──
function updateUI(focus = true) {
  const ok = Boolean(ws && ws.readyState === WebSocket.OPEN && modelState !== null);
  const busy = Boolean(streaming || modelPending || modelState?.busy);
  const sb = $('send-btn');
  if (streaming && ok) { sb.disabled = false; sb.classList.add('stop'); sb.title = '停止'; $('send-icon').innerHTML = ICONS.stop; }
  else { sb.disabled = !ok || busy; sb.classList.remove('stop'); sb.title = '发送'; $('send-icon').innerHTML = ICONS.arrowUp; }
  $('input').disabled = Boolean(modelPending); $('new-chat-btn').disabled = !ok || busy;
  $('model-picker-btn').disabled = !ok || busy; $('perm-picker-btn').disabled = !ok || busy;
  $('model-retry').disabled = !ok || Boolean(modelState?.loading);
  if (focus) $('input').focus();
}
let attachedFiles = [], qaOnlyMode = false;
const TEXT_EXT = /\.(txt|md|markdown|py|js|jsx|ts|tsx|mjs|cjs|json|jsonl|yaml|yml|toml|ini|cfg|conf|env|xml|html|htm|css|scss|less|sql|sh|bash|zsh|ps1|bat|go|rs|java|kt|c|cc|cpp|h|hpp|cs|rb|php|swift|lua|r|csv|tsv|log|gitignore|dockerfile)$/i;

function renderAttachments() {
  const strip = $('attach-strip'); strip.innerHTML = '';
  attachedFiles.forEach((f, idx) => {
    const chip = document.createElement('div');
    chip.className = 'attach-chip';
    chip.title = f.name;
    chip.innerHTML = ico('file','sm') + '<span class="name">' + esc(f.name) + '</span><button type="button" title="移除">' + ico('x','sm') + '</button>';
    chip.querySelector('button').onclick = () => { attachedFiles.splice(idx, 1); renderAttachments(); };
    strip.appendChild(chip);
  });
}
function addFilesFromList(fileList) {
  Array.from(fileList || []).forEach((file) => {
    const isText = (file.type && file.type.startsWith('text/')) || TEXT_EXT.test(file.name) || file.type === 'application/json';
    if (!isText) {
      addSystem('暂仅支持读取文本/代码文件作为对话上下文，已跳过：' + file.name);
      return;
    }
    if (file.size > 200 * 1024) {
      addSystem('文件过大，请先截取关键片段：' + file.name);
      return;
    }
    const reader = new FileReader();
    reader.onload = () => {
      attachedFiles.push({ name: file.name, content: String(reader.result || '') });
      renderAttachments();
    };
    reader.readAsText(file, 'utf-8');
  });
}
function syncQaMode() {
  $('plus-qa-check').hidden = !qaOnlyMode;
  $('qa-badge').hidden = !qaOnlyMode;
}

function sendOrStop() {
  if (streaming) { send('cancel'); return; }
  $('slash-menu').classList.remove('show');
  const t = $('input').value.trim();
  if ((!t && !attachedFiles.length) || $('send-btn').disabled) return;
  const display = t + (attachedFiles.length ? (t ? '\n' : '') + attachedFiles.map(f => '[附件: ' + f.name + ']').join(' ') : '');
  let payload = t || '请分析以下附件内容：';
  if (attachedFiles.length) {
    payload += '\n\n' + attachedFiles.map(f => '--- 附件：' + f.name + ' ---\n' + f.content).join('\n\n');
  }
  if (qaOnlyMode) {
    payload = '（仅问答模式：请直接回答问题，不要调用工具修改文件或执行命令。）\n\n' + payload;
  }
  addUser(display); send('user_message', { content: payload });
  attachedFiles = []; renderAttachments();
  $('input').value = ''; $('input').style.height = 'auto'; streaming = true; updateUI();
}
function renderSlash() {
  const m = $('slash-menu');
  m.innerHTML = slashFiltered.map((c, i) => '<div class="slash-item' + (i === slashCursor ? ' active' : '') + '" data-i="' + i + '"><span class="cmd-name">/' + esc(c.name) + '</span><span class="cmd-desc">' + esc(c.description || '') + '</span></div>').join('');
  m.querySelectorAll('.slash-item').forEach(el => { el.onmousedown = (e) => { e.preventDefault(); $('input').value = '/' + slashFiltered[Number(el.dataset.i)].name + ' '; m.classList.remove('show'); $('input').focus(); }; });
  m.querySelector('.active')?.scrollIntoView({ block: 'nearest' });
}

// ── Events ──
$('menu-toggle').onclick = () => $('app').classList.toggle('sidebar-open');
$('backdrop').onclick = () => $('app').classList.remove('sidebar-open');
$('new-chat-btn').onclick = () => { if (!streaming) { $('app').classList.remove('sidebar-open'); send('new_session'); } };
$('settings-btn').onclick = openSettings;
$('open-model-settings').onclick = () => { closeAll(); openSettings(); };
$('setup-open-btn').onclick = openSettings;
$('add-provider-btn').onclick = showPresets;
$('back-to-presets').onclick = showPresets;
$('model-retry').onclick = () => send('list_models');
$('ws-picker-btn').onclick = (e) => { e.stopPropagation(); renderWsPopover(); togglePop('ws-picker-btn','ws-popover'); };
$('perm-picker-btn').onclick = (e) => { e.stopPropagation(); togglePop('perm-picker-btn','perm-popover'); };
$('model-picker-btn').onclick = (e) => { e.stopPropagation(); togglePop('model-picker-btn','model-popover'); };
$('ws-open-browser').onclick = pickWorkspace;
['ws-popover','perm-popover','model-popover','plus-popover','context-menu','ws-group-menu'].forEach(id => { $(id).onclick = (e) => e.stopPropagation(); });
$('input-plus').onclick = (e) => { e.stopPropagation(); togglePop('input-plus','plus-popover'); };
$('plus-upload').onclick = () => { closeAll(); $('file-input').click(); };
$('file-input').onchange = (e) => { addFilesFromList(e.target.files); e.target.value = ''; };
$('plus-qa').onclick = () => { qaOnlyMode = !qaOnlyMode; syncQaMode(); closeAll(); };
$('qa-clear').onclick = () => { qaOnlyMode = false; syncQaMode(); };
const compBox = $('composer-inner');
compBox.ondragover = (e) => { e.preventDefault(); compBox.classList.add('drag-over'); };
compBox.ondragleave = (e) => { if (!compBox.contains(e.relatedTarget)) compBox.classList.remove('drag-over'); };
compBox.ondrop = (e) => { e.preventDefault(); compBox.classList.remove('drag-over'); addFilesFromList(e.dataTransfer?.files); };
$('input').onpaste = (e) => {
  const files = e.clipboardData?.files;
  if (files && files.length) {
    e.preventDefault();
    addFilesFromList(files);
  }
};
$('send-btn').onclick = sendOrStop;
document.querySelectorAll('[data-close]').forEach(el => { el.onclick = () => { $(el.dataset.close === 'settings' ? 'settings-modal' : 'workspace-modal').classList.remove('open'); }; });

$('provider-form').onsubmit = (e) => {
  e.preventDefault(); setFb('pf-feedback','保存中…',false);
  send('save_provider', { originalName: editingName, name: $('pf-name').value.trim(), protocol: $('pf-protocol').value, base_url: $('pf-base-url').value.trim(), model: $('pf-model').value.trim(), api_key: $('pf-api-key').value.trim(), thinking: $('pf-thinking').checked, activate: true });
};
$('pf-proto-btn').onclick = (e) => {
  e.stopPropagation();
  const pop = $('pf-proto-pop');
  const open = pop.hidden;
  $('pf-model-pop').hidden = true;
  if (open) { renderProtocolMenu(); pop.hidden = false; $('pf-proto-btn').setAttribute('aria-expanded','true'); }
  else { pop.hidden = true; $('pf-proto-btn').setAttribute('aria-expanded','false'); }
};
$('pf-proto-pop').onclick = (e) => e.stopPropagation();
$('pf-model-pop').onclick = (e) => e.stopPropagation();
$('pf-fetch-models').onclick = (e) => {
  e.stopPropagation();
  triggerFetchModels(true);
};
let keyFetchTimer = null;
function triggerFetchModels(manual = false) {
  if ($('pf-protocol').value === 'anthropic') {
    if (manual) setFb('pf-feedback', 'Anthropic 协议不支持自动拉取列表，请直接输入模型名。', true);
    return;
  }
  const baseUrl = $('pf-base-url').value.trim();
  const apiKey = $('pf-api-key').value.trim();
  if (!baseUrl || (!apiKey && !editingName)) {
    if (manual) setFb('pf-feedback', '请先填写 Base URL 与 API Key。', true);
    return;
  }
  $('pf-fetch-models').disabled = true;
  $('pf-fetch-models').textContent = '…';
  setFb('pf-feedback', '正在获取模型列表…', false);
  send('fetch_provider_models', {
    originalName: editingName,
    protocol: $('pf-protocol').value,
    base_url: baseUrl,
    api_key: apiKey
  });
}
$('pf-api-key').oninput = () => {
  if (keyFetchTimer) clearTimeout(keyFetchTimer);
  const v = $('pf-api-key').value.trim();
  if (v.length >= 16 && $('pf-protocol').value !== 'anthropic' && $('pf-base-url').value.trim()) {
    keyFetchTimer = setTimeout(triggerFetchModels, 500);
  }
};
document.addEventListener('click', () => { $('pf-proto-pop').hidden = true; $('pf-model-pop').hidden = true; $('pf-proto-btn').setAttribute('aria-expanded','false'); });
$('pf-activate').onclick = () => { if (editingName) { send('activate_provider', { name: editingName }); setFb('pf-feedback','已设为默认供应商',false); } };
$('pf-delete').onclick = async () => {
  if (editingName && await appConfirm('删除供应商', '确定删除供应商 “' + editingName + '” 吗？', '删除', true)) {
    send('delete_provider', { name: editingName }); showPresets();
  }
};
$('ws-go-btn').onclick = () => send('browse_dirs', { path: $('ws-path-input').value.trim() });
$('ws-path-input').onkeydown = (e) => { if (e.key === 'Enter') { e.preventDefault(); send('browse_dirs', { path: $('ws-path-input').value.trim() }); } };
$('ws-confirm').onclick = () => { wsChosen = true; send('switch_workspace', { path: $('ws-path-input').value.trim() }); };

$('messages-inner').onclick = (e) => { const p = e.target.closest('.file-pill'); if (p) openPreview(p.dataset.file); };
$('messages-inner').oncontextmenu = (e) => { const p = e.target.closest('.file-pill'); if (p) { e.preventDefault(); showCtx(e.clientX, e.clientY, p.dataset.file); } };
$('context-menu').onclick = (e) => {
  e.stopPropagation(); const b = e.target.closest('.pop-item'); if (!b || !ctxFilePath) return;
  const a = b.dataset.action, p = ctxFilePath; closeAll();
  if (a === 'open') openPreview(p); else if (a === 'reveal') send('open_in_folder', { path: p }); else if (a === 'download') downloadFile(p); else if (a === 'attach') attachFile(p);
};
$('ws-group-menu').onclick = (e) => {
  e.stopPropagation(); const b = e.target.closest('.pop-item'); if (!b) return;
  const a = b.dataset.wsAction, t = wsMenuTarget; closeAll();
  if (a === 'pin' && t) togglePinWs(t);
  else if (a === 'reveal') send('open_workspace_folder', { path: t });
  else if (a === 'rename' && t) renameWs(t);
  else if (a === 'remove' && t) removeWs(t);
};
$('preview-close').onclick = () => { $('preview-pane').hidden = true; };
$('preview-attach').onclick = () => { if (previewPath) attachFile(previewPath); };
$('preview-download').onclick = () => { if (previewPath) downloadFile(previewPath); };
$('preview-copy').onclick = () => { navigator.clipboard?.writeText($('preview-content').textContent || '').then(() => { $('preview-copy').textContent = '已复制'; setTimeout(() => { $('preview-copy').textContent = '复制'; }, 1200); }).catch(() => {}); };

$('input').oninput = () => {
  const el = $('input'); el.style.height = 'auto'; el.style.height = Math.min(el.scrollHeight, 180) + 'px';
  const v = el.value;
  if (v.startsWith('/') && !v.includes('\n') && !v.includes(' ')) {
    slashFiltered = allCommands.filter(c => c.name.toLowerCase().startsWith(v.slice(1).toLowerCase()));
    if (slashFiltered.length) { slashCursor = 0; renderSlash(); $('slash-menu').classList.add('show'); return; }
  }
  $('slash-menu').classList.remove('show');
};
$('input').onkeydown = (e) => {
  if (e.isComposing || e.keyCode === 229) return;
  const sm = $('slash-menu');
  if (sm.classList.contains('show')) {
    if (e.key === 'ArrowDown') { e.preventDefault(); slashCursor = Math.min(slashCursor + 1, slashFiltered.length - 1); renderSlash(); return; }
    if (e.key === 'ArrowUp') { e.preventDefault(); slashCursor = Math.max(slashCursor - 1, 0); renderSlash(); return; }
    if (e.key === 'Tab' || (e.key === 'Enter' && !e.shiftKey)) { e.preventDefault(); $('input').value = '/' + slashFiltered[slashCursor].name + ' '; sm.classList.remove('show'); return; }
    if (e.key === 'Escape') { e.preventDefault(); sm.classList.remove('show'); return; }
  }
  if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); if (!streaming) sendOrStop(); }
};
document.addEventListener('contextmenu', (e) => {
  if (e.target.closest('input, textarea, pre, code, .file-pill, .ws-row')) return;
  e.preventDefault();
});
document.addEventListener('click', closeAll);
document.addEventListener('keydown', (e) => { if (e.key === 'Escape') { closeAll(); $('preview-pane').hidden = true; $('settings-modal').classList.remove('open'); $('workspace-modal').classList.remove('open'); $('confirm-modal').classList.remove('open'); } });

renderPresets(); renderPermPicker(); renderWelcome(); connect(); updateUI(false);
</script>
</body>
</html>
"""
