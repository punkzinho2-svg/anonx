# -*- coding: utf-8 -*-
"""Validador matemático de CPF; não consulta titularidade ou situação cadastral."""
import re
from ..utils import truncar


def apenas_digitos(texto):
    return re.sub(r"\D", "", texto or "")


def _digito(digitos, tamanho):
    soma = sum(int(digitos[i]) * (tamanho + 1 - i) for i in range(tamanho))
    resto = (soma * 10) % 11
    return 0 if resto > 9 else resto


def validar(entrada):
    d = apenas_digitos(entrada)
    if len(d) != 11:
        return False, f"encontrados {len(d)} dígitos; o CPF tem 11"
    if len(set(d)) == 1:
        return False, "número com todos os dígitos iguais é considerado inválido"
    d1, d2 = _digito(d, 9), _digito(d, 10)
    if d1 != int(d[9]) or d2 != int(d[10]):
        return False, f"dígitos verificadores deveriam ser {d1}{d2}"
    return True, "dígitos verificadores corretos"


def analisar(entrada):
    d = apenas_digitos(entrada)
    ok, reason = validar(entrada)
    label = f"{d[:3]}.{d[3:6]}.{d[6:9]}-{d[9:]}" if len(d) == 11 else truncar(entrada, 60)
    status = "VÁLIDO (estruturalmente)" if ok else "INVÁLIDO"
    return (f"CPF: {label}\nNúmero: {status} — {reason}\n\n"
            "OBS: verifica apenas a matemática do dígito verificador.\n"
            "Para consulta oficial, use sua conta gov.br na Receita Federal:\n"
            "https://www.gov.br/receitafederal/pt-br/assuntos/meu-cpf\n"
            "O VOID não consulta nem divulga dados pessoais.")
