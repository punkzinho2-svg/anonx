# -*- coding: utf-8 -*-
"""Clima atual via wttr.in."""
import urllib.parse
from ..utils import http_get_json


def clima(cidade):
    cidade = cidade.strip()
    if not cidade:
        return "Informe a cidade. Ex.: clima cuiaba"
    q = urllib.parse.quote(cidade)
    try:
        data = http_get_json(f"https://wttr.in/{q}?format=j1&lang=pt", timeout=12)
        current = data["current_condition"][0]
        area = data["nearest_area"][0]
        local = ", ".join([area["areaName"][0]["value"],
                           area["region"][0]["value"] if area.get("region") else "—",
                           area["country"][0]["value"]])
        desc = current["weatherDesc"][0]["value"]
        return (f"Clima em {local}\nAgora: {current['temp_C']}°C "
                f"(sensação {current['FeelsLikeC']}°C), {desc}\n"
                f"Umidade: {current['humidity']}% · Vento: {current['windspeedKmph']} km/h")
    except Exception as e:
        return f"Falha ao obter o clima: {e}"
