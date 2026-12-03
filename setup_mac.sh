#!/bin/bash
# One-time setup for Tour Studio on an Apple Silicon Mac.  Run:  bash setup_mac.sh
set -e
cd "$(dirname "$0")"
echo "== Python packages (sharpening, image tools)"
# Homebrew's Python refuses global installs, so the packages live in .venv inside this folder
[ -x .venv/bin/python ] || python3 -m venv .venv
PY="$PWD/.venv/bin/python"
"$PY" -m pip install --upgrade pip >/dev/null
"$PY" -m pip install numpy pillow scipy torch torchvision spandrel yt-dlp
echo "== Real-ESRGAN weights (free sharpener)"
mkdir -p kit/pano/models
[ -f kit/pano/models/realesr-general-x4v3.pth ] || curl -L -o kit/pano/models/realesr-general-x4v3.pth https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-general-x4v3.pth
[ -f kit/pano/models/RealESRGAN_x4plus.pth ] || curl -L -o kit/pano/models/RealESRGAN_x4plus.pth https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth
echo "== ffmpeg (listing videos)"
if ! command -v ffmpeg >/dev/null; then
  if command -v brew >/dev/null; then brew install ffmpeg; else echo "!! Install Homebrew (https://brew.sh) then run: brew install ffmpeg"; fi
fi
echo "== Blender"
if ! command -v blender >/dev/null; then
  if [ -x /Applications/Blender.app/Contents/MacOS/Blender ]; then
    mkdir -p "$HOME/.local/bin"; ln -sf /Applications/Blender.app/Contents/MacOS/Blender "$HOME/.local/bin/blender"
    echo "Linked blender into ~/.local/bin (add it to PATH if needed: export PATH=\$HOME/.local/bin:\$PATH)"
  else echo "!! Install Blender from https://www.blender.org/download/ into /Applications, then re-run this script"; fi
fi
echo "== Free furniture, textures and sky (Poly Haven)"
ASSETS="$PWD/assets" "$PY" kit/get_assets.py
echo "== Playwright for automated QA screenshots (optional)"
command -v npx >/dev/null && (npm init -y >/dev/null 2>&1; npm install playwright >/dev/null 2>&1 && npx playwright install chromium >/dev/null 2>&1 && echo "playwright ok") || echo "Node.js not found: skipping QA screenshots (optional)"
echo
echo "Done. Start the studio with:  python3 studio/server.py   then open http://localhost:8787"
