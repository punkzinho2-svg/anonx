# ANONX 7.0

Painel de consultas públicas e diagnóstico defensivo para Termux, com interface de terminal em tons roxos.

## Instalar

```bash
pkg update -y
pkg install python git curl -y
git clone https://github.com/punkzinho2-svg/anonx.git
cd anonx
bash Python.py
anonx
```

## Atualizar

Na pasta do repositório:

```bash
cd ~/anonx
git pull
bash Python.py
```

O instalador baixa a versão atual de `anonx.py`, valida a sintaxe antes de substituir o arquivo e recria o comando `anonx`.

## Testes

```bash
anonx --test
```

## Funcionalidades

- Consulta de IP público e informações de ASN.
- Resolução de domínio e consulta DNS (A, AAAA, MX, TXT, NS e CAA).
- Consulta RDAP de domínio.
- Auditoria informativa de cabeçalhos HTTP de segurança.
- Verificação do certificado TLS de um site HTTPS.
- Análise local da estrutura de uma URL.
- Consulta pública de CNPJ, CEP, bancos, NCM, ISBN, feriados e municípios.
- Identificação de fabricante por prefixo MAC (OUI).
- Cálculo local de hash SHA-256 de arquivos.
- Histórico local e exportação JSON.

## Segurança e limites

O ANONX não inclui disparos em massa, rastreamento de pessoas, busca de dados privados, invasão de contas, enumeração de usuários ou varredura de portas. Consultas de rede aceitam apenas destinos públicos; endereços privados/locais são bloqueados nas funções de diagnóstico web. Use as verificações apenas em domínios e sistemas que você tem autorização para analisar.

Histórico e relatórios ficam em `~/anonimatoX`.
