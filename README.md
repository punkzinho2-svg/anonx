# ANONX 6.0

Ferramenta de consultas públicas e diagnóstico de rede para Termux.

## Instalação

```bash
pkg update -y
pkg install python git -y
git clone https://github.com/punkzinho2-svg/anonx.git
cd anonx
bash Python.py
```

Abra o painel:

```bash
anonx
```

Se o comando não estiver disponível, use:

```bash
python ~/anonimatoX/anonimatoX.py
```

## Comandos

```bash
anonx help
anonx ip 8.8.8.8
anonx dns example.com
anonx host example.com
anonx cep 01310100
anonx --test
```

## Observações

- Não exige senha ou chave de API para abrir.
- Consultas que dependem da internet precisam de conexão.
- O painel mantém consultas técnicas e dados públicos não sensíveis.
- Recursos de busca de dados pessoais e varredura de portas foram retirados.
- O histórico fica em `~/anonimatoX/consultas.log`.
