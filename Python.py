#!/data/data/com.termux/files/usr/bin/bash
# ANONX 5.2 — instalador/atualizador do Termux
set -eu
APP_DIR="$HOME/anonimatoX"
RAW="https://raw.githubusercontent.com/punkzinho2-svg/anonx/main"
mkdir -p "$APP_DIR"

if ! command -v python >/dev/null 2>&1; then
  echo "Python nao encontrado. Instale com: pkg install python -y"
  exit 1
fi
if ! command -v curl >/dev/null 2>&1 && ! command -v wget >/dev/null 2>&1; then
  pkg install curl -y
fi
download() {
  url="$1"
  target="$2"
  if command -v curl >/dev/null 2>&1; then
    curl -fLsS --retry 2 "$url" -o "$target"
  else
    wget -q "$url" -O "$target"
  fi
}
FILES="anonx.py assistant.py knowledge.json setup_chat.sh"
for file in $FILES; do
  echo "[ANONX] Baixando $file..."
  download "$RAW/$file" "$APP_DIR/$file.new"
done

python -m py_compile "$APP_DIR/anonx.py.new"
python -m py_compile "$APP_DIR/assistant.py.new"
python -m json.tool "$APP_DIR/knowledge.json.new" >/dev/null
bash -n "$APP_DIR/setup_chat.sh.new"
for file in $FILES; do
  mv "$APP_DIR/$file.new" "$APP_DIR/$file"
done

cp "$APP_DIR/anonx.py" "$APP_DIR/anonimatoX.py"
chmod 755 "$APP_DIR/anonx.py" "$APP_DIR/anonimatoX.py" "$APP_DIR/assistant.py" "$APP_DIR/setup_chat.sh"
if [ -n "$PREFIX" ] && [ -d "$PREFIX/bin" ] && [ -w "$PREFIX/bin" ]; then
  cat > "$PREFIX/bin/anonx" <<'ANONX_CMD'
#!/data/data/com.termux/files/usr/bin/bash
exec python "$HOME/anonimatoX/anonx.py" "$@"
ANONX_CMD
  chmod 755 "$PREFIX/bin/anonx"
fi
echo
echo "ANONX 5.2 instalado/atualizado."
echo "Abra com: anonx"
echo "Teste com: anonx --test"
echo "Para preparar a IA local (~78 MB): bash ~/anonimatoX/setup_chat.sh"
