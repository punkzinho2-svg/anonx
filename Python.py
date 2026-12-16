#!/data/data/com.termux/files/usr/bin/bash
# ANONX 7.0 — instalador/atualizador para Termux
set -eu

APP_DIR="$HOME/anonimatoX"
RAW="https://raw.githubusercontent.com/punkzinho2-svg/anonx/main/anonx.py"
mkdir -p "$APP_DIR"

if ! command -v python >/dev/null 2>&1; then
  echo "Python nao encontrado. Instale com: pkg install python -y"
  exit 1
fi

TMP="$APP_DIR/anonx.py.tmp"
echo "[ANONX] Baixando a versao mais recente..."
if command -v curl >/dev/null 2>&1; then
  curl -fLsS "$RAW" -o "$TMP"
elif command -v wget >/dev/null 2>&1; then
  wget -q "$RAW" -O "$TMP"
else
  echo "Instalando curl..."
  pkg install curl -y
  curl -fLsS "$RAW" -o "$TMP"
fi

python -m py_compile "$TMP"
mv "$TMP" "$APP_DIR/anonx.py"
cp "$APP_DIR/anonx.py" "$APP_DIR/anonimatoX.py"
chmod 755 "$APP_DIR/anonx.py" "$APP_DIR/anonimatoX.py"

if [ -n "\${PREFIX:-}" ] && [ -d "$PREFIX/bin" ] && [ -w "$PREFIX/bin" ]; then
  cat > "$PREFIX/bin/anonx" <<'ANONX_CMD'
#!/data/data/com.termux/files/usr/bin/bash
exec python "$HOME/anonimatoX/anonx.py" "$@"
ANONX_CMD
  chmod 755 "$PREFIX/bin/anonx"
fi

echo
echo "ANONX 7.0 instalado/atualizado."
echo "Abra com: anonx"
echo "Teste com: anonx --test"
