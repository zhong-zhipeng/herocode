#!/bin/bash
# Build HeroCode.app as a native macOS window app (Electron shell + local Python service).
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
APP="$HERE/HeroCode.app"
ELECTRON_DIR="$HERE/electron"
OUT="$HERE/.build-native"

"$HERE/stop.command" >/dev/null 2>&1 || true

LEGACY_RES="$APP/Contents/Resources"
BUNDLED_RES="$LEGACY_RES/herocode"
if [ -x "$BUNDLED_RES/runtime/bin/python" ]; then
  SRC_RES="$BUNDLED_RES"
elif [ -x "$LEGACY_RES/runtime/bin/python" ]; then
  SRC_RES="$LEGACY_RES"
elif [ -x "$HERE/runtime/bin/python" ]; then
  SRC_RES="$HERE"
else
  echo "未找到 Python 运行时。请先在仓库根目录创建 runtime（见 README「从源码构建」）。" >&2
  exit 1
fi

mkdir -p "$OUT"
STAGE="$OUT/app-staging"
rm -rf "$STAGE"
rsync -a --exclude '__pycache__' --exclude '*.pyc' --exclude '.DS_Store' "$SRC_RES/app/" "$STAGE/"

python3 "$HERE/patches/ui_enhance.py" "$STAGE"
python3 "$HERE/patches/openai_thinking.py" "$STAGE"
python3 "$HERE/patches/reasoning_effort.py" "$STAGE"
python3 "$HERE/patches/permission_switch.py" "$STAGE"
python3 "$HERE/patches/ui_theme.py" "$STAGE"

(
  cd "$ELECTRON_DIR"
  npm install
  node pack.js
)

NEW_APP="$OUT/HeroCodeNative-darwin-arm64/HeroCodeNative.app"
if [ ! -d "$NEW_APP" ]; then
  echo "Electron 打包失败，找不到 $NEW_APP" >&2
  exit 1
fi

DEST="$NEW_APP/Contents/Resources/herocode"
mkdir -p "$DEST"
rsync -a "$SRC_RES/runtime" "$DEST/"
rsync -a "$STAGE/" "$DEST/app/"
if [ -f "$SRC_RES/config.example.yaml" ]; then
  cp "$SRC_RES/config.example.yaml" "$DEST/config.example.yaml"
fi

python3 - "$NEW_APP/Contents/Info.plist" <<'PY'
import plistlib, sys
p = sys.argv[1]
with open(p, "rb") as f:
    d = plistlib.load(f)
d["CFBundleName"] = "HeroCodeNative"
d["CFBundleDisplayName"] = "HeroCode"
d["CFBundleIdentifier"] = "local.herocode.desktop"
with open(p, "wb") as f:
    plistlib.dump(d, f)
PY

TS="$(date +%s)"
if [ -d "$APP" ]; then
  mv "$APP" "/tmp/HeroCode-app-backup-$TS"
  echo "旧 app 已备份到 /tmp/HeroCode-app-backup-$TS"
fi
mv "$NEW_APP" "$APP"

{
  echo "built_at=$(date '+%Y-%m-%d %H:%M:%S %z')"
  echo "mode=electron-native-window"
  echo "source=$(cd "$APP/Contents/Resources/herocode/app" && pwd)"
} > "$APP/Contents/Resources/herocode/build-info.txt"

echo "构建完成：$APP"
