# VOID — Assistente de terminal para Termux

Assistente de linha de comando feito em Python puro (biblioteca padrão, sem dependências obrigatórias) para rodar no Termux (Android). Conversa com IA, aprende fatos com você, consulta IP/CEP, valida CPF por dígito verificador, resolve DNS, testa portas, mostra clima e faz cálculos.

> Uso legal e privacidade: o VOID apenas valida o CPF pela matemática do dígito verificador e consulta dados públicos. Não busca nomes, filiação, endereços ou situação cadastral. A consulta oficial deve ser feita pelo titular no portal gov.br. Respeite a LGPD.

## Funcionalidades
- Conversa com Ollama local ou APIs compatíveis com OpenAI Chat Completions.
- Memória local: aprender, lembrar, listar e esquecer fatos.
- IP público e consulta de IP/domínio com metadados públicos.
- Validação estrutural de CPF (não verifica existência ou titularidade).
- CEP pelo ViaCEP.
- DNS, DNS reverso, teste individual de porta TCP e ping.
- Clima por cidade via wttr.in.
- Calculadora baseada em AST, sem eval livre.

## Instalação no Termux (baixando direto do GitHub)
Abra o Termux e execute os comandos abaixo, um por vez:

```bash
pkg update -y
pkg install -y git python curl
git clone https://github.com/punkzinho2-svg/anonx.git
cd anonx/void-ai
bash install.sh
python void.py --setup
python void.py
```

Se o repositório já estiver baixado, não repita o `git clone`: use `cd ~/anonx/void-ai` (ou entre na pasta `anonx/void-ai` onde você clonou o projeto) e continue com `bash install.sh`.

Sem configurar IA, os comandos locais e de consulta pública continuam disponíveis; frases livres usam respostas offline.

## IA
O assistente aceita Ollama local ou endpoint compatível com OpenAI Chat Completions. Execute `python void.py --setup`. A chave de API fica no arquivo local `config.json`, ignorado pelo Git. Nunca publique esse arquivo.

## Comandos
```text
ajuda
ip
ip 8.8.8.8
cpf 111.444.777-35
cep 01310100
dns google.com
reverso 8.8.8.8
porta google.com 443
ping google.com
clima recife
calcular 12*(3+4)/2
aprender linguagem :: meu idioma principal é português
lembrar linguagem
memoria
esquecer 1
config
hora
sobre
sair
```

## Privacidade
- CPF é validado somente pelo dígito verificador; isso não confirma que o número foi emitido ou está regular.
- Consultas de IP, CEP e clima usam serviços públicos externos e podem transmitir o alvo/cidade consultados a esses serviços.
- A memória fica em `data/memory.json` no aparelho.
- Não use o VOID para coletar, expor ou inferir dados pessoais de terceiros.

## Estrutura
Veja os módulos em `void/` e `void/tools/`. O projeto usa a biblioteca padrão do Python; `requirements.txt` não exige pacotes externos.
