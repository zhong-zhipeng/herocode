#!/bin/bash
PIDFILE="$HOME/Library/Application Support/HeroCodeDesktop/server.pid"
STOPPED=0

if [ -f "$PIDFILE" ]; then
  PID="$(cat "$PIDFILE" 2>/dev/null || true)"
  if [ -n "$PID" ] && kill -0 "$PID" 2>/dev/null; then
    kill "$PID" 2>/dev/null || true
    echo "已停止 HeroCode Python 服务 (PID $PID)"
    STOPPED=1
  fi
  : > "$PIDFILE"
fi

APP_PIDS="$(pgrep -f 'HeroCode.app/Contents/MacOS/HeroCodeNative' 2>/dev/null || true)"
if [ -n "$APP_PIDS" ]; then
  for PID in $APP_PIDS; do
    kill "$PID" 2>/dev/null || true
  done
  echo "已关闭 HeroCode 原生窗口"
  STOPPED=1
fi

if [ "$STOPPED" -eq 0 ]; then
  echo "HeroCode 未在运行"
fi
