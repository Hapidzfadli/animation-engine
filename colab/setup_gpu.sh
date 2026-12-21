#!/usr/bin/env bash
# Aktifkan jalur NVIDIA EGL + Vulkan ICD di runtime GPU Google Colab (T4/L4/G4/A100/H100)
# agar Chromium headless (Remotion --gl=angle-egl) memakai GPU NVIDIA sungguhan, bukan CPU Mesa/SwiftShader.
set -euo pipefail

if [ -d /usr/lib64-nvidia ] && [ -e /usr/lib64-nvidia/libEGL_nvidia.so.0 ]; then
  echo "/usr/lib64-nvidia" > /etc/ld.so.conf.d/00-nvidia.conf
  ldconfig
  mkdir -p /usr/share/glvnd/egl_vendor.d /etc/vulkan/icd.d
  cat <<'JSON' > /usr/share/glvnd/egl_vendor.d/10_nvidia.json
{
    "file_format_version" : "1.0.0",
    "ICD" : {
        "library_path" : "libEGL_nvidia.so.0"
    }
}
JSON
  cat <<'JSON' > /etc/vulkan/icd.d/nvidia_icd.json
{
    "file_format_version" : "1.0.0",
    "ICD" : {
        "library_path" : "libGLX_nvidia.so.0",
        "api_version" : "1.3.275"
    }
}
JSON
  echo "NVIDIA EGL/Vulkan ICD aktif: $(nvidia-smi --query-gpu=name,driver_version --format=csv,noheader 2>/dev/null || echo 'OK')"
else
  echo "Tidak ditemukan /usr/lib64-nvidia/libEGL_nvidia.so.0 (runtime tanpa GPU NVIDIA)."
fi
