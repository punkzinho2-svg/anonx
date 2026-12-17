#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chat local ANONX REX: llama.cpp + Vertex 0.6 100M Instruct v2 GGUF."""
import json
import os
import subprocess
import time
import urllib.request

BASE = os.path.expanduser("~/anonimatoX")
MODEL = os.path.join(BASE, "models", "Vertex-0.6-100M-8192-Instruct-v2-Q5_K_S.gguf")
KNOWLEDGE = os.path.join(BASE, "knowledge.json")
HISTORY = os.path.join(BASE, "chat_history.jsonl")
HOST = "127.0.0.1"
PORT = 8080
API = "http://127.0.0.1:8080"
SERVER_PROCESS = None

def read_knowledge():
    try:
        with open(KNOWLEDGE, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}

def read_history():
    rows = []
    try:
        with open(HISTORY, encoding="utf-8") as f:
            for line in f:
                try:
                    item = json.loads(line)
                    if item.get("role") in ("user", "assistant") and isinstance(item.get("content"), str):
                        rows.append(item)
                except ValueError:
                    continue
    except OSError:
        pass
    return rows[-4:]

def save_message(role, content):
    os.makedirs(BASE, exist_ok=True)
    rows = []
    try:
        with open(HISTORY, encoding="utf-8") as f:
            rows = [x for x in f if x.strip()][-199:]
    except OSError:
        pass
    rows.append(json.dumps({"role":role,"content":content,"time":time.strftime("%Y-%m-%d %H:%M:%S")}, ensure_ascii=False))
    with open(HISTORY, "w", encoding="utf-8") as f:
        f.write("\n".join(rows) + "\n")

def health():
    try:
        with urllib.request.urlopen(API + "/health", timeout=2) as response:
            return response.status == 200
    except Exception:
        return False

def post_chat(payload):
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        API + "/v1/chat/completions",
        data=data,
        headers={"Content-Type":"application/json"}
    )
    with urllib.request.urlopen(req, timeout=240) as response:
        return json.loads(response.read().decode("utf-8","replace"))

def server_binary():
    prefix = os.environ.get("PREFIX", "/data/data/com.termux/files/usr")
    candidates = [
        os.path.join(prefix, "bin", "llama-server"),
        os.path.expanduser("~/llama.cpp/build/bin/llama-server"),
        os.path.expanduser("~/llama.cpp/build/bin/server")
    ]
    for path in candidates:
        if os.path.isfile(path) and os.access(path, os.X_OK):
            return path
    return None

def ensure_server():
    global SERVER_PROCESS
    if health():
        return
    binary = server_binary()
    if not binary:
        raise RuntimeError("llama-server nao encontrado. Execute: bash ~/anonimatoX/setup_chat.sh")
    if not os.path.isfile(MODEL):
        raise RuntimeError("modelo Vertex nao encontrado. Execute: bash ~/anonimatoX/setup_chat.sh")
    log = open(os.path.join(BASE, "llama-server.log"), "a", encoding="utf-8")
    SERVER_PROCESS = subprocess.Popen(
        [binary, "-m", MODEL, "-c", "1024", "-t", "2", "--host", HOST, "--port", str(PORT)],
        stdin=subprocess.DEVNULL, stdout=log, stderr=log, close_fds=True
    )
    for _ in range(90):
        if SERVER_PROCESS.poll() is not None:
            raise RuntimeError("llama-server encerrou; consulte ~/anonimatoX/llama-server.log")
        if health():
            return
        time.sleep(1)
    raise RuntimeError("o modelo demorou demais para iniciar; tente novamente")

def system_prompt():
    knowledge = read_knowledge()
    return (
        "Voce e o assistente local do projeto ANONX. Responda em portugues brasileiro, "
        "com tom natural e direto. Use a base local abaixo para fatos do projeto. "
        "O dono publico do repositorio e identificado somente pelo login GitHub informado; "
        "nao invente nome civil, endereco, telefone ou identidade privada. "
        "Voce nao sabe tudo: se a informacao nao estiver na base ou no contexto, diga que nao sabe. "
        "Nao afirme que consultou a internet. Nao ajude a identificar titulares de telefones ou emails, "
        "localizar pessoas, descobrir contas ou obter dados privados. "
        "As consultas de telefone e email do ANONX servem apenas para metadados tecnicos.\n\n"
        "BASE DE CONHECIMENTO LOCAL:\n" +
        json.dumps(knowledge, ensure_ascii=False, indent=2)
    )

def ask_model(question, history):
    messages = [{"role":"system","content":system_prompt()}]
    messages.extend(history[-4:])
    messages.append({"role":"user","content":question})
    result = post_chat({
        "model":"vertex-0.6-100m-local",
        "messages":messages,
        "temperature":0.55,
        "top_p":0.88,
        "repeat_penalty":1.12,
        "max_tokens":128,
        "stream":False
    })
    choices = result.get("choices") or []
    if not choices:
        raise RuntimeError("o modelo nao retornou resposta")
    return choices[0].get("message",{}).get("content","").strip()

def main():
    global SERVER_PROCESS
    print("\033[38;5;177mANONX REX — CHAT LOCAL\033[0m")
    print("Modelo: Vertex 0.6 100M Q5_K_S (~78 MB) | local | sem chave de API")
    print("Aviso: IA bem compacta; pode errar ou repetir respostas.")
    print("Comandos: /sair | /limpar | /ajuda\n")
    try:
        ensure_server()
        print("Assistente iniciado.\n")
        history = read_history()
        while True:
            try:
                question = input("\033[38;5;141mvoce > \033[0m").strip()
            except (EOFError, KeyboardInterrupt):
                print()
                break
            if not question:
                continue
            if question.lower() in ("/sair","/exit","sair"):
                break
            if question.lower() == "/ajuda":
                print("Converse normalmente. /limpar apaga o historico local e /sair fecha o chat.")
                continue
            if question.lower() == "/limpar":
                try:
                    os.remove(HISTORY)
                except OSError:
                    pass
                history = []
                print("Historico local apagado.")
                continue
            try:
                answer = ask_model(question, history)
                if not answer:
                    answer = "Nao consegui formular uma resposta. Tente perguntar de outra forma."
                print("\033[38;5;114mANONX >\033[0m " + answer + "\n")
                history.extend([{"role":"user","content":question},{"role":"assistant","content":answer}])
                history = history[-10:]
                save_message("user", question)
                save_message("assistant", answer)
            except Exception as e:
                print("\033[38;5;204mErro: " + str(e) + "\033[0m")
    except Exception as e:
        print("\033[38;5;204m" + str(e) + "\033[0m")
    finally:
        if SERVER_PROCESS is not None and SERVER_PROCESS.poll() is None:
            SERVER_PROCESS.terminate()
            try:
                SERVER_PROCESS.wait(timeout=5)
            except subprocess.TimeoutExpired:
                SERVER_PROCESS.kill()

if __name__ == "__main__":
    main()
