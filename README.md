# ANONX 5.2 — ANONX REX

Base clássica do painel restaurada a partir do histórico do projeto, com validações seguras e um assistente local opcional.

## Instalação no Termux

    pkg update -y
    pkg install python git curl -y
    git clone https://github.com/punkzinho2-svg/anonx.git
    cd anonx
    bash Python.py
    anonx

## Recursos

- Mantém o painel clássico de consultas públicas.
- IP e ASN com metadados gerais de rede; sem geolocalização precisa de pessoas.
- Host, DNS e RDAP de domínio.
- CNPJ sem exibir ou guardar e-mails, telefones ou dados de sócios.
- CEP, bancos, NCM, ISBN, feriados, municípios e cotações.
- Histórico local e exportação JSON.
- Telefone: validação básica e país/DDD, sem titular, endereço ou localização.
- E-mail: validação de formato, provedor conhecido e DNS/MX do domínio; não verifica contas ou caixa postal.
- Chat offline/local com Vertex 0.6 100M Instruct (GGUF Q5_K_S, cerca de 78,4 MB), llama.cpp, base de conhecimento editável e histórico local.

## Preparar o assistente local

    bash ~/anonimatoX/setup_chat.sh

O setup compila llama.cpp no Termux e baixa o Vertex 0.6 100M Instruct v2 quantizado Q5_K_S (cerca de 78,4 MB). O modelo tem aproximadamente 97 milhões de parâmetros: é muito leve, mas também limitado; pode repetir, errar fatos e responder de forma simples. O tempo de resposta depende do aparelho e não há garantia de 5 segundos. O chat não exige chave de API e processa as mensagens no aparelho.

A base inicial fica em ~/anonimatoX/knowledge.json. Edite esse arquivo para acrescentar documentação confirmada do projeto. O modelo não sabe automaticamente tudo: ele usa o conhecimento fornecido e deve dizer quando não sabe.

## Proprietário e conhecimento

O assistente reconhece o proprietário público do repositório pelo login GitHub punkzinho2-svg. Isso não significa que ele saiba ou deva inferir a identidade civil, endereço ou dados privados do proprietário.

## Comandos

    anonx
    anonx --test
    anonx help

## Privacidade e limites

O ANONX não identifica titulares de telefones ou e-mails, não localiza pessoas, não procura contas pessoais e não consulta histórico de números. As consultas de telefone e e-mail ficam limitadas a metadados técnicos. Não inclui invasão de contas, disparos em massa ou varredura de portas.

Os logs ficam em ~/anonimatoX. O histórico do chat também é local e pode ser apagado com /limpar dentro do assistente.

## Mascote ANONX REX

O painel do Termux exibe o mascote ASCII do dinossauro ANONX REX.
