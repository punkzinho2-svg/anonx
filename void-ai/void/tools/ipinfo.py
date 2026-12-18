# -*- coding: utf-8 -*-
"""Consultas de IP por serviços públicos; não identifica pessoas."""
from ..utils import http_get_json, eh_ip


def _format(data, source):
    if source == "ipinfo":
        loc = (data.get("loc") or ",").split(",")
        fields = (data.get("ip", "?"), data.get("city") or "?", data.get("region") or "?",
                  data.get("country") or "?", data.get("org") or "?", data.get("timezone") or "?",
                  loc[0], loc[1] if len(loc) > 1 else "?")
    else:
        fields = (data.get("query", "?"), data.get("city") or "?", data.get("regionName") or "?",
                  data.get("country") or "?", data.get("isp") or data.get("org") or "?",
                  data.get("timezone") or "?", data.get("lat", "?"), data.get("lon", "?"))
    ip, city, region, country, org, zone, lat, lon = fields
    return (f"IP: {ip}\nLocal: {city} / {region} / {country}\nRede: {org}\n"
            f"Fuso: {zone}\nCoordenadas: {lat}, {lon}")


def meu_ip():
    for url, source in (("https://ipinfo.io/json", "ipinfo"),
                        ("http://ip-api.com/json/", "ip-api")):
        try:
            return "SEU IP PÚBLICO\n" + _format(http_get_json(url, timeout=10), source), None
        except Exception:
            pass
    return None, "Não foi possível consultar o IP público. Verifique a internet."


def consultar_ip(alvo):
    alvo = alvo.strip()
    if not alvo:
        return None, "Informe um IP ou domínio."
    try:
        if eh_ip(alvo):
            data = http_get_json(f"http://ip-api.com/json/{alvo}?fields=status,message,query,country,regionName,city,isp,org,timezone,lat,lon", timeout=10)
        else:
            data = http_get_json(f"http://ip-api.com/json/{alvo}?fields=status,message,query,country,regionName,city,isp,org,timezone,lat,lon", timeout=10)
    except Exception as e:
        return None, f"Consulta falhou: {e}"
    if data.get("status") == "fail":
        return None, f"IP/domínio não reconhecido: {data.get('message', 'inválido')}"
    suffix = "" if eh_ip(alvo) else " (resolvido a partir do domínio)"
    return _format(data, "ip-api") + suffix, None
