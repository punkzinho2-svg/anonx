#!/data/data/com.termux/files/usr/bin/bash
# Setup opcional do chat local ANONX no Termux.
set -eu
APP_DIR="$HOME/anonimatoX"
SRC="$HOME/llama.cpp"
MODEL_DIR="$APP_DIR/models"
MODEL="$MODEL_DIR/Qwen3-0.6B-Q4_0.gguf"
MODEL_URL="https://huggingface.co/ggml-org/Qwen3-0.6B-GGUF/resolve/main/Qwen3-0.6B-Q4_0.gguf"

mkdir -p "$MODEL_DIR"
if ! command -v pkg >/dev/null 2>&1; then
  echo "Este instalador foi feito para Termux."
  exit 1
fi
echo "[ANONX] Instalando ferramentas de compilacao..."
pkg update -y
pkg install -y clang cmake git make curl

if [ ! -d "$SRC/.git" ]; then
  echo "[ANONX] Baixando llama.cpp..."
  git clone --depth 1 https://github.com/ggml-org/llama.cpp.git "$SRC"
else
  echo "[ANONX] Atualizando llama.cpp..."
  git -C "$SRC" pull --ff-only
fi

echo "[ANONX] Compilando llama-server com um processo para reduzir uso de RAM..."
cmake -S "$SRC" -B "$SRC/build" \
  -DCMAKE_BUILD_TYPE=Release \
  -DGGML_OPENMP=OFF \
  -DLLAMA_BUILD_TESTS=OFF \
  -DLLAMA_BUILD_EXAMPLES=ON \
  -DLLAMA_BUILD_SERVER=ON
cmake --build "$SRC/build" --config Release -j1 --target llama-server

if [ ! -s "$MODEL" ]; then
  echo "[ANONX] Baixando modelo Qwen3 0.6B Q4_0 (aprox. 429 MB)..."
  curl -fL --retry 3 --retry-delay 2 "$MODEL_URL" -o "$MODEL.part"
  mv "$MODEL.part" "$MODEL"
else
  echo "[ANONX] Modelo ja existe; download ignorado."
fi
if [ ! -x "$SRC/build/bin/llama-server" ]; then
  echo "Erro: llama-server nao foi encontrado apos a compilacao."
  exit 1
fi
echo
echo "Assistente local preparado. Abra o ANONX e escolha 21 - chat local."
echo "Modelo salvo em: $MODEL"
echo "A compilacao e os downloads exigem espaco livre e podem demorar."
