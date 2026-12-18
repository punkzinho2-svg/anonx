# -*- coding: utf-8 -*-
"""HTTP e utilitários compartilhados (biblioteca padrão)."""
import json
import socket
import urllib.error
import urllib.request

USER_AGENT = "VOID-Termux/1.0"


def http_get_json(url, timeout=12, headers=None):
    h = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", "ignore"))


def http_post_json(url, payload, headers=None, timeout=60):
    data = json.dumps(payload).encode("utf-8")
    h = {"User-Agent": USER_AGENT, "Content-Type": "application/json"}
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, data=data, headers=h, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8", "ignore"))
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "ignore")[:300]
        raise RuntimeError(f"HTTP {e.code}: {detail}")


def eh_ip(valor):
    for family in (socket.AF_INET, socket.AF_INET6):
        try:
            socket.inet_pton(family, valor)
            return True
        except OSError:
            pass
    return False


def mascurar_chave(chave):
    if not chave:
        return "(nenhuma)"
    if len(chave) <= 6:
        return "****"
    return chave[:4] + "****" + chave[-3:]


def truncar(texto, n=220):
    texto = " ".join(texto.split())
    return texto if len(texto) <= n else texto[:n - 1] + "…"
