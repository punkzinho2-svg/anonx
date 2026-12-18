# -*- coding: utf-8 -*-
"""Cliente para APIs compatíveis com OpenAI Chat Completions."""
import json
import os
from .utils import http_post_json


def load_config(path, example_path=None):
    cfg = {}
    if os.path.exists(path):
        try:
            with open(path, encoding="utf-8") as f:
                cfg = json.load(f)
        except (OSError, json.JSONDecodeError):
            cfg = {}
    if example_path and os.path.exists(example_path):
        with open(example_path, encoding="utf-8") as f:
            base = json.load(f)
        base.update({k: v for k, v in cfg.items() if v not in (None, "")})
        cfg = base
    cfg.setdefault("provider", "ollama")
    cfg.setdefault("base_url", "http://localhost:11434/v1")
    cfg.setdefault("api_key", "")
    cfg.setdefault("model", "llama3.1")
    return cfg


def save_config(path, cfg):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)


def chat(messages, cfg, timeout=60):
    provider = (cfg.get("provider") or "ollama").lower()
    base = (cfg.get("base_url") or "http://localhost:11434/v1").rstrip("/")
    headers = {"Content-Type": "application/json"}
    key = (cfg.get("api_key") or "").strip()
    if provider not in ("ollama", "local", "lmstudio", "localai"):
        if not key:
            return None
        headers["Authorization"] = "Bearer " + key
    payload = {"model": cfg.get("model") or "llama3.1", "messages": messages,
               "temperature": 0.7, "stream": False}
    try:
        data = http_post_json(base + "/chat/completions", payload, headers=headers, timeout=timeout)
        return data["choices"][0]["message"]["content"].strip()
    except Exception as e:
        return "__ERRO_LLM__::" + str(e)


def erro_eh_fallback(resposta):
    return isinstance(resposta, str) and resposta.startswith("__ERRO_LLM__::")
