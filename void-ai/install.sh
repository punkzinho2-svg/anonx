#!/usr/bin/env bash
set -e
echo "VOID — instalador Termux"
pkg update -y
pkg install -y python curl
mkdir -p data
if [ ! -f config.json ]; then cp config.example.json config.json; fi
echo "Instalação concluída."
echo "Configure com: python void.py --setup"
echo "Inicie com: python void.py"
echo "Ping opcional: pkg install iputils-ping"
