# -*- coding: utf-8 -*-
"""DNS, reverso, teste pontual de porta TCP e ping."""
import socket
import subprocess


def dns(host):
    host = host.strip()
    if not host:
        return "Informe um domínio. Ex.: dns google.com"
    try:
        _, _, ips = socket.gethostbyname_ex(host)
        return f"DNS de {host}:\n" + "\n".join(f"  - {ip}" for ip in sorted(set(ips)))
    except socket.gaierror as e:
        return f"Não foi possível resolver {host}: {e}"


def reverso(ip):
    try:
        name, _, ips = socket.gethostbyaddr(ip.strip())
        return f"PTR/reverso de {ip}: {name}\nIPs associados: {', '.join(ips)}"
    except (socket.herror, OSError) as e:
        return f"Não foi possível consultar o DNS reverso: {e}"


def porta(host, port):
    try:
        port = int(port)
        if not 1 <= port <= 65535:
            raise ValueError
    except ValueError:
        return "Porta inválida. Informe um número entre 1 e 65535."
    if not host.strip():
        return "Informe um host."
    try:
        with socket.create_connection((host.strip(), port), timeout=3):
            return f"Porta {port} em {host}: ABERTA"
    except socket.timeout:
        return f"Porta {port} em {host}: sem resposta (filtrada ou bloqueada)."
    except OSError:
        return f"Porta {port} em {host}: fechada ou inacessível."


def ping(host):
    host = host.strip()
    if not host:
        return "Informe um alvo. Ex.: ping google.com"
    try:
        result = subprocess.run(["ping", "-c", "4", "-W", "2", host],
                                capture_output=True, text=True, timeout=15)
    except FileNotFoundError:
        return "Comando ping não instalado. No Termux execute: pkg install iputils-ping"
    except subprocess.TimeoutExpired:
        return f"ping em {host} demorou mais de 15s."
    lines = [line for line in result.stdout.splitlines() if line.strip()]
    summary = [line for line in lines if "packet loss" in line or "rtt" in line or "round-trip" in line]
    body = "\n".join(summary[-3:]) if summary else "\n".join(lines[-5:])
    return f"ping {host}:\n{body}" + ("" if result.returncode == 0 else "\n(alvo sem resposta)")
