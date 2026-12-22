#!/usr/bin/env bash
# Dijalankan DI Colab: siapkan GPU (EGL NVIDIA), pasang dependensi, render satu cerita.
# Pakai: bash colab/remote_render.sh <slug> [kualitas] [bagian]
# Bagian (opsional) diteruskan sebagai JAKARTA_PART; hasilnya di out/<bagian>/<kualitas>.mp4.
set -euo pipefail
SLUG=$1; Q=${2:-preview}; PART=${3:-}
OUT="stories/$SLUG/out${PART:+/$PART}"
if [ -n "$PART" ]; then export JAKARTA_PART="$PART"; fi
cd /content/ae
bash colab/setup_gpu.sh
apt-get -qq install -y libegl1 >/dev/null 2>&1 || true
pip -q install -r requirements.txt
export ENGINE_GL=egl
GL=$(python - <<'PY'
import moderngl as gl
print(gl.create_standalone_context(require=330, backend="egl").info["GL_RENDERER"])
PY
)
echo "GL_RENDERER: $GL"
case "$GL" in *NVIDIA*|*Tesla*) ;; *) echo "RENDER_GAGAL: bukan GPU NVIDIA ($GL)"; exit 1;; esac
if [ -z "$PART" ]; then python colab/parallel_render.py "stories/$SLUG" "$Q" ${PROSES:-}; else python -m engine render "stories/$SLUG" --quality "$Q"; fi
python -m engine sheet "$OUT/$Q.mp4"
python -m engine check "stories/$SLUG" --video "$OUT/$Q.mp4" || true
echo RENDER_SELESAI
