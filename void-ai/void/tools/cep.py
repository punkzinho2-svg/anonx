# -*- coding: utf-8 -*-
"""Consulta de CEP na API pública ViaCEP."""
import re
from ..utils import http_get_json


def consultar(entrada):
    cep = re.sub(r"\D", "", entrada or "")
    if len(cep) != 8:
        return "CEP inválido: informe 8 dígitos. Ex.: cep 01310100"
    try:
        data = http_get_json(f"https://viacep.com.br/ws/{cep}/json/", timeout=10)
    except Exception as e:
        return f"Falha ao acessar o ViaCEP: {e}. Verifique a internet."
    if data.get("erro"):
        return f"CEP {cep} não encontrado na base do ViaCEP."
    return "\n".join([
        f"CEP: {data.get('cep', cep)}",
        f"Logradouro: {data.get('logradouro') or '—'}",
        f"Complemento: {data.get('complemento') or '—'}",
        f"Bairro: {data.get('bairro') or '—'}",
        f"Cidade/UF: {data.get('localidade') or '—'} / {data.get('uf') or '—'}",
        f"IBGE: {data.get('ibge') or '—'}",
        f"DDD: {data.get('ddd') or '—'}"
    ])
