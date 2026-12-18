# -*- coding: utf-8 -*-
"""Núcleo do VOID: REPL, roteador de comandos e integração com IA."""
import os
import re
from . import llm as llm_mod
from .memory import Memory
from .tools import ipinfo, cpf, cep, netutils, weather, misc
from .utils import truncar, mascurar_chave

BANNER = r"""
 ██████╗ ██╗   ██╗██╗██████╗
 ██╔══██╗╚██╗ ██╔╝██║██╔══██╗
 ██████╔╝ ╚████╔╝ ██║██║  ██║
 ██╔══██╗  ╚██╔╝  ██║██║  ██║
 ██║  ██║   ██║   ██║██████╔╝
 ╚═╝  ╚═╝   ╚═╝╚═════╝
        assistente de terminal · v1.0
"""
SOBRE = ("VOID — Assistente de terminal para Termux (Android).\n"
         "Python puro, memória local, IA configurável e ferramentas de rede.\n"
         "CPF é validado apenas por dígito verificador; não consulta titularidade.")
HELP = """COMANDOS
Conversa: digite uma frase (configure IA com python void.py --setup)
Memória: aprender assunto :: conteúdo | lembrar assunto | memoria | esquecer número
Rede: ip [alvo] | dns domínio | reverso IP | porta host porta | ping host
Dados públicos: cpf número | cep 8 dígitos | clima cidade
Utilidades: calcular expressão | hora | config | sobre | ajuda | limpar | sair
CPF: somente validação matemática; não identifica titular nem situação cadastral.
"""

SYSTEM_PROMPT = ("Você é o VOID, assistente de terminal no Termux. Responda em português "
"brasileiro, de forma direta. Use fatos da memória quando relevantes. Não invente "
"documentos, nomes ou endereços. CPF é apenas validação matemática; não revela titularidade.")


class Assistant:
    def __init__(self, root_dir):
        self.root = root_dir
        self.data_dir = os.path.join(root_dir, "data")
        os.makedirs(self.data_dir, exist_ok=True)
        self.config_path = os.path.join(root_dir, "config.json")
        self.example_path = os.path.join(root_dir, "config.example.json")
        self.cfg = llm_mod.load_config(self.config_path, self.example_path)
        self.mem = Memory(os.path.join(self.data_dir, "memory.json"))
        self.history = []

    def _cmd_ip(self, rest):
        if not rest:
            text, err = ipinfo.meu_ip()
        else:
            text, err = ipinfo.consultar_ip(rest)
        return text or err

    def _cmd_cpf(self, rest):
        return cpf.analisar(rest) if rest else "Informe o CPF. Ex.: cpf 111.444.777-35"

    def _cmd_cep(self, rest):
        return cep.consultar(rest) if rest else "Informe o CEP. Ex.: cep 01310100"

    def _cmd_aprender(self, rest):
        if not rest:
            return "Use: aprender <assunto> :: <conteúdo>"
        topic, content = rest.split("::", 1) if "::" in rest else ("anotação geral", rest)
        fact = self.mem.add(topic, content)
        return f"Aprendi! Fato #{fact['id']} — {fact['topic']}: {fact['text']}"

    def _cmd_lembrar(self, rest):
        facts = self.mem.recall(rest, k=5)
        if not facts:
            return "Nada na memória sobre isso ainda. Use aprender para guardar."
        return "Lembro disso:\n" + "\n".join(
            f"#{f['id']} ({f['created']}) {f['topic']}: {f['text']}" for f in facts)

    def _cmd_memoria(self):
        facts = self.mem.list_all()
        if not facts:
            return "Memória vazia. Use aprender <assunto> :: <conteúdo>."
        return f"Memória ({len(facts)} fato(s)):\n" + "\n".join(
            f"#{f['id']} [{f['created']}] {f['topic']}: {truncar(f['text'], 90)}" for f in facts)

    def _cmd_config(self):
        return ("Configuração da IA:\n"
                f"Provedor: {self.cfg.get('provider')}\nEndpoint: {self.cfg.get('base_url')}\n"
                f"Modelo: {self.cfg.get('model')}\nChave: {mascurar_chave(self.cfg.get('api_key', ''))}\n"
                "Para alterar: python void.py --setup")

    def processar(self, texto, interativo=True):
        texto = texto.strip()
        if not texto:
            return ""
        low = texto.lower()
        if low in ("ajuda", "help", "?", "comandos", "menu"):
            return HELP
        if low in ("sair", "exit", "quit"):
            raise SystemExit(0)
        if low == "limpar":
            os.system("clear")
            return ""
        if low in ("sobre", "créditos", "creditos"):
            return SOBRE
        if low in ("hora", "data", "que horas são"):
            return misc.agora()
        if low in ("config", "configurar"):
            return self._cmd_config()
        if low == "ip" or low.startswith("ip ") or low.startswith("meu ip"):
            return self._cmd_ip(re.sub(r"^(meu\s+)?ip\s*", "", texto, flags=re.I).strip())
        if low.startswith("cpf "):
            return self._cmd_cpf(texto[4:].strip())
        if low.startswith("cep "):
            return self._cmd_cep(texto[4:].strip())
        if low.startswith(("dns ", "resolver ")):
            return netutils.dns(re.sub(r"^(dns|resolver)\s+", "", texto, flags=re.I).strip())
        if low.startswith("reverso "):
            return netutils.reverso(texto[8:].strip())
        if low.startswith("porta "):
            parts = texto[6:].split()
            return netutils.porta(parts[0], parts[1]) if len(parts) >= 2 else "Use: porta host porta"
        if low.startswith("ping "):
            return netutils.ping(texto[5:].strip())
        if low.startswith(("clima ", "tempo ", "weather ")):
            city = re.sub(r"^(clima|tempo|weather)\s+", "", texto, flags=re.I).strip()
            return weather.clima(city)
        if low.startswith(("calcular ", "calc ")):
            expr = re.sub(r"^(calcular|calc)\s+", "", texto, flags=re.I).strip()
            return misc.calcular(expr)
        if texto.startswith("="):
            return misc.calcular(texto[1:])
        if low.startswith("aprender "):
            return self._cmd_aprender(texto[9:].strip())
        if low.startswith(("lembrar ", "lembre ")):
            return self._cmd_lembrar(re.sub(r"^(lembrar|lembre)\s+", "", texto, flags=re.I))
        if low in ("memoria", "memória", "memorias"):
            return self._cmd_memoria()
        if low.startswith("esquecer "):
            try:
                fid = int(texto[9:].strip())
            except ValueError:
                return "Informe o número do fato. Ex.: esquecer 3"
            return "Fato removido." if self.mem.forget(fid) else f"Fato #{fid} não existe."
        return self.conversar(texto)

    def conversar(self, texto):
        facts = self.mem.context_block(texto, k=4)
        system = SYSTEM_PROMPT + ("\n\n" + facts if facts else "")
        messages = [{"role": "system", "content": system}] + self.history[-10:]
        messages.append({"role": "user", "content": texto})
        answer = llm_mod.chat(messages, self.cfg)
        if answer is None or llm_mod.erro_eh_fallback(answer):
            detail = answer.split("::", 1)[1] if llm_mod.erro_eh_fallback(answer) else ""
            return self._fallback(texto, detail)
        self.history.extend([{"role": "user", "content": texto},
                             {"role": "assistant", "content": answer}])
        self.history = self.history[-20:]
        return answer

    def _fallback(self, texto, erro=None):
        low = texto.lower()
        if re.search(r"\b(oi|ol[áa]|bom dia|boa tarde|boa noite|hey|salve)\b", low):
            base = "Oi! Eu sou o VOID. Digite ajuda para ver os comandos."
        elif "obrigad" in low or "valeu" in low:
            base = "De nada! Estou por aqui quando precisar."
        else:
            facts = self.mem.recall(texto, k=3)
            base = ("Sobre isso, eu lembro:\n" + "\n".join(
                f"- {f['topic']}: {f['text']}" for f in facts)) if facts else (
                "No modo offline não consigo responder livremente. Configure a IA com "
                "python void.py --setup ou digite ajuda para ver os comandos.")
        if erro:
            base += "\n(erro de conexão: " + erro[:150] + ")"
        return base
