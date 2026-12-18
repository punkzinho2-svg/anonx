#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""VOID — ponto de entrada."""
import getpass
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from void.core import Assistant, BANNER, HELP
from void import llm as llm_mod


def setup_wizard(assist):
    print("== Configuração da IA do VOID ==")
    print("1) Ollama local")
    print("2) API compatível com OpenAI")
    escolha = input("Escolha [1/2] (padrão 1): ").strip() or "1"
    cfg = dict(assist.cfg)
    if escolha == "2":
        cfg["provider"] = "openai"
        cfg["base_url"] = input("Base URL: ").strip() or "https://openrouter.ai/api/v1"
        cfg["model"] = input("Modelo: ").strip() or "openai/gpt-4o-mini"
        cfg["api_key"] = getpass.getpass("Chave de API (salva apenas neste aparelho): ").strip()
    else:
        cfg["provider"] = "ollama"
        cfg["base_url"] = input("URL [http://localhost:11434/v1]: ").strip() or "http://localhost:11434/v1"
        cfg["model"] = input("Modelo [llama3.1]: ").strip() or "llama3.1"
        cfg["api_key"] = ""
    llm_mod.save_config(assist.config_path, cfg)
    print("Configuração salva em:", assist.config_path)


def main():
    assist = Assistant(HERE)
    if "--setup" in sys.argv[1:]:
        setup_wizard(assist)
        return
    if any(x in sys.argv[1:] for x in ("--ajuda", "--help", "-h")):
        print(HELP)
        return
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    if args:
        print(assist.processar(" ".join(args)))
        return
    print(BANNER)
    print("Digite ajuda para ver os comandos. Ctrl+C ou sair encerra.\n")
    while True:
        try:
            raw = input("void> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nAté mais!")
            break
        if not raw:
            continue
        try:
            saida = assist.processar(raw, interativo=True)
        except SystemExit:
            print("Até mais!")
            break
        if saida:
            print(saida, "\n")


if __name__ == "__main__":
    main()
