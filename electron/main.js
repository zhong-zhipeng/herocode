const { app, BrowserWindow, dialog, shell } = require('electron');
const { spawn } = require('child_process');
const fs = require('fs');
const http = require('http');
const os = require('os');
const path = require('path');

const PORT = 18888;
const URL = `http://127.0.0.1:${PORT}/`;
const RESOURCE_ROOT = path.join(process.resourcesPath, 'herocode');
const PYTHON = path.join(RESOURCE_ROOT, 'runtime/bin/python');
const DATA = path.join(os.homedir(), 'Library/Application Support/HeroCodeDesktop');
const LOG = path.join(DATA, 'logs', 'electron-server.log');
const PIDFILE = path.join(DATA, 'server.pid');

let server = null;
let window = null;

function ensureDataDir() {
  fs.mkdirSync(path.join(DATA, '.herocode'), { recursive: true });
  fs.mkdirSync(path.join(DATA, 'workspace'), { recursive: true });
  fs.mkdirSync(path.dirname(LOG), { recursive: true });
  const config = path.join(DATA, '.herocode/config.yaml');
  if (!fs.existsSync(config)) {
    const example = path.join(RESOURCE_ROOT, 'config.example.yaml');
    if (fs.existsSync(example)) fs.copyFileSync(example, config);
  }
}

function ping() {
  return new Promise((resolve) => {
    const req = http.get(URL, (res) => {
      res.resume();
      resolve(res.statusCode === 200);
    });
    req.setTimeout(1500, () => req.destroy());
    req.on('error', () => resolve(false));
  });
}

function startServer() {
  if (!fs.existsSync(PYTHON)) {
    dialog.showErrorBox("HeroCode", "内置 Python 运行时缺失，请重新运行 build.sh。");
    app.quit();
    return;
  }
  ensureDataDir();
  const out = fs.openSync(LOG, 'a');
  server = spawn(PYTHON, ['-m', 'herocode', '--remote'], {
    cwd: DATA,
    env: {
      ...process.env,
      PYTHONPATH: path.join(RESOURCE_ROOT, 'app'),
      PYTHONUNBUFFERED: '1'
    },
    stdio: ['ignore', out, out],
    detached: false
  });
  try { fs.writeFileSync(PIDFILE, String(server.pid)); } catch (_) {}
  server.on('error', (err) => {
    dialog.showErrorBox("HeroCode", `启动 Python 服务失败：${err.message}`);
  });
}

async function waitForServer() {
  for (let i = 0; i < 100; i++) {
    if (await ping()) return true;
    if (server && server.exitCode !== null) return false;
    await new Promise((resolve) => setTimeout(resolve, 500));
  }
  return false;
}

function createWindow() {
  window = new BrowserWindow({
    width: 1240,
    height: 840,
    minWidth: 900,
    minHeight: 600,
    title: 'HeroCode',
    show: false,
    backgroundColor: '#1e1e1e',
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true
    }
  });
  window.loadURL(URL);
  window.once('ready-to-show', () => window.show());
  window.on('closed', () => { window = null; });
}

async function bootstrap() {
  if (!(await ping())) {
    startServer();
    const ok = await waitForServer();
    if (!ok) {
      dialog.showErrorBox("HeroCode 启动失败", `本地服务未就绪，请查看日志：\n${path.join(DATA, 'logs/server.log')}`);
      app.quit();
      return;
    }
  }
  createWindow();
}

function stopServer() {
  if (server && !server.killed) {
    server.kill('SIGTERM');
  }
  try { fs.writeFileSync(PIDFILE, ''); } catch (_) {}
}

app.on('before-quit', stopServer);
app.on('window-all-closed', () => {
  stopServer();
  app.quit();
});
app.whenReady().then(bootstrap);
