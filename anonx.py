#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ANONX 5.1 — base clássica + assistente local
import os, sys, json, re, time, socket, hashlib, ipaddress, subprocess
import urllib.request, urllib.parse, urllib.error
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor

BASE = os.path.expanduser("~/anonimatoX")
LOG = os.path.join(BASE,"consultas.log")
TO = 12
UA = "Mozilla/5.0 (Linux; Android 13; SM-A155M) AppleWebKit/537.36 Chrome/124 Mobile Safari/537.36"
H = []

N="\033[0m"; W="\033[1;37m"; D="\033[2m"
P="\033[38;5;141m"; P2="\033[38;5;98m"; P3="\033[38;5;177m"; PD="\033[38;5;60m"
G="\033[38;5;114m"; R="\033[38;5;204m"; Y="\033[38;5;180m"

REDES = ["github.com","t.me","reddit.com/user","pinterest.com","twitch.tv","steamcommunity.com/id",
         "tiktok.com/@","gitlab.com","behance.net","medium.com/@","letterboxd.com","replit.com/@"]
OPS = ("VIVO","TELEFONICA","CLARO","TIM","OI S","EMBRATEL","ALGAR","NET ","DESKTOP","GIGA","LIGGA",
       "BRISANET","SUMICITY","UNIFIQUE","AMAZON","GOOGLE","MICROSOFT","CLOUDFLARE","DIGITALOCEAN",
       "HETZNER","OVH","AKAMAI","FASTLY","ORACLE","LINOX","COMCAST","AZURE","EQUINIX","SERVER","NIC.BR")
RDAP = ("https://rdap.lacnic.net/rdap/ip/","https://rdap.arin.net/registry/ip/",
        "https://rdap.db.ripe.net/ip/","https://rdap.apnic.net/ip/")

MASC = r"""
        ,-----.
      ,'  ,-.  '.
     /   /   \   \
    |   | o o |   |
    |   |  ‿  |   |
     \   \___/   /
      '._______.'
       /_/   \_\
"""

NOME = r"""
 █████    ██    ██    █████    ██   ██
██   ██   ███   ██   ██   ██    ██ ██
███████   ██ █  ██   ██   ██     ███
██   ██   ██  █ ██   ██   ██    ██ ██
██   ██   ██    ██    █████    ██   ██
"""

def cl(): os.system("clear")
def ask(t): return input(f"{P}[{N}{P3}+{N}{P}]{N} {t}{PD}:{N} ").strip()
def ln(): print(f"{PD}{'─'*44}{N}")
def topo(t): print(f"{P}┌─{N} {W}{t.upper()}{N} {P}{'─'*max(2,40-len(t))}┐{N}")
def base(): print(f"{P}└{'─'*44}┘{N}")
def ok(t): print(f"{G}▸{N} {t}")
def err(t): print(f"{R}▸{N} {t}")
def av(t): print(f"{Y}▸{N} {t}")
def pausa(): input(f"\n{PD}enter...{N}")

def get(u, to=TO, head=False):
    r = urllib.request.Request(u, headers={"User-Agent":UA,"Accept":"*/*"}, method="HEAD" if head else "GET")
    with urllib.request.urlopen(r, timeout=to) as x: return x.status, dict(x.headers), x.read().decode("utf-8","replace")

def js(u, to=TO):
    r = urllib.request.Request(u, headers={"User-Agent":UA,"Accept":"application/json"})
    with urllib.request.urlopen(r, timeout=to) as x: return json.loads(x.read().decode("utf-8","replace"))

def sock(srv, q, porta=43, to=10):
    with socket.create_connection((srv, porta), timeout=to) as s:
        s.sendall((q+"\r\n").encode()); b=b""
        while True:
            p = s.recv(4096)
            if not p: break
            b += p
    return b.decode("utf-8","replace")

def txt(s): return re.sub(r"\s+"," ", re.sub(r"<[^>]+>","", s)).strip()
def dig(s): return re.sub(r"\D","", s)

def reg(t,a,d):
    H.append({"h":datetime.now().strftime("%d/%m %H:%M"),"t":t,"a":a,"d":d})
    try: open(LOG,"a",encoding="utf-8").write(json.dumps(H[-1],ensure_ascii=False)+"\n")
    except Exception: pass

def ler(f):
    try: return open(f).read().strip()
    except Exception: return ""

def senha(): return ler(SENF) or SENHA

def fn(e):
    v = e.get("vcardArray") or []
    if len(v) > 1:
        for c in v[1]:
            if c and c[0] == "fn": return c[3]
    return None

def doc(e):
    for p in (e.get("publicIds") or []):
        if p.get("identifier"): return p.get("identifier")
    return None

def entidades(lst, papel):
    for e in lst or []:
        r = e.get("roles") or []
        if papel in r:
            n = fn(e)
            if n: return n, doc(e)
        n = entidades(e.get("entities"), papel)
        if n[0]: return n
    return (None, None)

def rdap(ip):
    for b in RDAP:
        try: return js(b+ip, 8)
        except Exception: continue
    return None

def ident(ip):
    """Mostra somente metadados gerais da rede, sem titular ou documento pessoal."""
    try:
        print(f"  {W}rdns{N}     {socket.gethostbyaddr(ip)[0]}")
    except Exception:
        pass
    d = rdap(ip)
    if d:
        if d.get("startAddress"):
            print(f"  {W}faixa{N}    {d.get('startAddress')} - {d.get('endAddress')}")
        if d.get("country"):
            print(f"  {W}pais{N}     {d.get('country')}")
        if d.get("handle"):
            print(f"  {W}registro{N} {d.get('handle')}")
    
def geo(ip):
    """Consulta apenas país/região e metadados técnicos do bloco de rede."""
    d = js("https://ipapi.co/" + urllib.parse.quote(ip) + "/json/")
    if d.get("error"):
        raise ValueError(d.get("reason", "sem dados"))
    safe = {
        "ip": d.get("ip"),
        "pais": d.get("country_name"),
        "regiao": d.get("region"),
        "provedor": d.get("org"),
        "asn": d.get("asn")
    }
    for key, label in (("ip","ip"),("pais","pais"),("regiao","regiao"),("provedor","rede/ISP"),("asn","ASN")):
        if safe.get(key):
            print(f"  {W}{label:<9}{N} {safe[key]}")
    reg("ip", ip, safe)

def c_ip(a=None):
    ip = a or ask("ip (vazio = seu)")
    if not ip:
        try: ip = get("https://ifconfig.me/ip")[2].strip()
        except Exception as e: err(e); return
        av(ip)
    parsed = ipaddress.ip_address(ip)
    if not parsed.is_global: raise ValueError("somente IP publico e aceito")
    ident(str(parsed)); print(); geo(str(parsed))

def c_host(a=None):
    a = a or ask("nome / dominio")
    if not a: return
    try: rs = socket.getaddrinfo(a,None,socket.AF_UNSPEC,socket.SOCK_STREAM)
    except Exception as e: err(f"nao resolve: {e}"); return
    ips = sorted({r[4][0] for r in rs})
    if not ips or any(not ipaddress.ip_address(ip).is_global for ip in ips):
        raise ValueError("dominio com destino privado/local bloqueado")
    for ip in ips:
        try: rv = socket.gethostbyaddr(ip)[0]
        except Exception: rv = "-"
        print(f"  {W}{ip:<38}{N} {PD}{rv}{N}")
    reg("host", a, {"ips":ips})
    if input(f"{Y}▸{N} ver dados? s/n: ").lower() == "s":
        for ip in ips: print(); ident(ip); print(); geo(ip)

def busca(q, n=6):
    r = []
    try:
        h = get("https://html.duckduckgo.com/html/?q="+urllib.parse.quote(q), 15)[2]
        for m in list(re.finditer(r'<a[^>]+(?:result__a|result-link)[^>]*href="([^"]+)"[^>]*>(.*?)</a>', h, re.S))[:n]:
            l = m.group(1)
            if "uddg=" in l:
                try: l = urllib.parse.unquote(re.search(r"uddg=([^&]+)", l).group(1))
                except Exception: pass
            if l.startswith("http"): r.append((txt(m.group(2))[:70], l))
    except Exception: pass
    if r: return r
    try:
        h = get("https://www.bing.com/search?q="+urllib.parse.quote(q), 15)[2]
        for m in list(re.finditer(r'<h2><a href="([^"]+)"[^>]*>(.*?)</a></h2>', h, re.S))[:n]:
            l, t = m.group(1), txt(m.group(2))[:70]
            if "bing.com/ck" in l or not l.startswith("http"): continue
            r.append((t, l))
    except Exception: pass
    return r

def c_cnpj(a=None):
    c = re.sub(r"\W","", a or ask("cnpj"))
    if len(c)!=14: err("14 digitos"); return
    d = None
    try: d = js(f"https://brasilapi.com.br/api/cnpj/v1/{c}")
    except Exception:
        try:
            r = js(f"https://publica.cnpj.ws/cnpj/{c}"); e = r.get("estabelecimento") or {}
            d = {"razao_social":r.get("razao_social"),"nome_fantasia":e.get("nome_fantasia"),
                 "descricao_situacao_cadastral":e.get("situacao_cadastral"),
                 "data_inicio_atividade":e.get("data_inicio_atividade"),"capital_social":r.get("capital_social"),
                 "descricao_porte":(r.get("porte") or {}).get("descricao"),
                 "cnae_fiscal_descricao":(e.get("atividade_principal") or {}).get("descricao"),
                 "logradouro":e.get("logradouro"),"numero":e.get("numero"),"bairro":e.get("bairro"),
                 "municipio":(e.get("cidade") or {}).get("nome"),"uf":(e.get("estado") or {}).get("sigla"),
                 "cep":e.get("cep")}
        except Exception as ex: err(ex); return
    e = d.get("estabelecimento") or {}
    for k,r in (("razao_social","razao"),("nome_fantasia","fantasia"),("descricao_situacao_cadastral","situacao"),
                ("data_inicio_atividade","abertura"),("capital_social","capital"),("descricao_porte","porte"),
                ("cnae_fiscal_descricao","cnae"),("logradouro","rua"),("numero","num"),("bairro","bairro"),
                ("municipio","cidade"),("uf","uf"),("cep","cep")):
        v = d.get(k) or e.get(k)
        if v not in (None,"",[]): print(f"  {W}{r:<9}{N} {v}")
    for obj in (d, e):
        if isinstance(obj, dict):
            for key in ("email","ddd_telefone_1","ddd_telefone_2","telefone","telefone1","telefone2","ddd1","ddd2","qsa","socios"):
                obj.pop(key, None)
    reg("cnpj", c, d)

def c_cep(a=None):
    c = dig(a or ask("cep"))
    if len(c)!=8: err("8 digitos"); return
    try: d = js(f"https://brasilapi.com.br/api/cep/v2/{c}")
    except Exception:
        try: d = js(f"https://viacep.com.br/ws/{c}/json/")
        except Exception as e: err(e); return
        if d.get("erro"): err("nao existe"); return
        d = {"cep":d.get("cep"),"street":d.get("logradouro"),"neighborhood":d.get("bairro"),
             "city":d.get("localidade"),"state":d.get("uf")}
    for k,r in (("cep","cep"),("street","rua"),("neighborhood","bairro"),("city","cidade"),("state","uf")):
        if d.get(k): print(f"  {W}{r:<9}{N} {d[k]}")
    co = (d.get("location") or {}).get("coordinates") or {}
    if co: print(f"  {PD}maps.google.com/?q={co.get('latitude')},{co.get('longitude')}{N}")
    reg("cep", c, d)

def c_dom(a=None):
    host = (a or ask("dominio")).strip().lower()
    if not host: return
    if "://" in host or "/" in host:
        raise ValueError("informe somente o dominio, sem caminho")
    d = js("https://rdap.org/domain/" + urllib.parse.quote(host))
    print(f"  {W}dominio{N} {d.get('ldhName', host)}")
    print(f"  {W}status{N}  {', '.join(d.get('status', [])) or '-'}")
    events = []
    for ev in d.get("events", []):
        action = ev.get("eventAction")
        if action in ("registration","expiration"):
            events.append({"eventAction":action,"eventDate":ev.get("eventDate")})
            print(f"  {W}{action}{N} {ev.get('eventDate','-')}")
    reg("rdap-dominio", host, {"status":d.get("status",[]),"events":events})

def c_dns(a=None):
    a = a or ask("dominio")
    if not a: return
    for t in ("A","AAAA","MX","TXT","NS","CNAME"):
        try: r = [x.get("data") for x in (js(f"https://dns.google/resolve?name={urllib.parse.quote(a)}&type={t}").get("Answer") or []) if x.get("data")]
        except Exception as e: r = [str(e)]
        print(f"  {W}{t:<6}{N} {', '.join(map(str,r)) if r else '-'}")
    reg("dns", a, {"ok":1})

def c_asn(a=None):
    ip = a or ask("ip")
    if not ip: return
    try: d = js(f"http://ip-api.com/json/{urllib.parse.quote(ip)}?fields=status,as,asname,isp,org,country")
    except Exception as e: err(e); return
    if d.get("status") != "success": err("sem dados"); return
    for k,r in (("as","asn"),("asname","nome"),("isp","isp"),("org","org"),("country","pais")):
        if d.get(k): print(f"  {W}{r:<7}{N} {d[k]}")
    reg("asn", ip, d)

def c_mac(a=None):
    m = re.sub(r"[^0-9A-Fa-f]","", a or ask("mac"))[:6].upper()
    if len(m) < 6: err("minimo 6 digitos"); return
    print(f"  {W}oui{N}     {':'.join(m[i:i+2] for i in range(0,6,2))}")
    try: ok(get(f"https://api.macvendors.com/{m}", 10)[2].strip())
    except Exception: av("fabricante nao localizado")
    reg("mac", m, {"oui":m})

def c_banco(a=None):
    c = dig(a or ask("codigo do banco"))
    try: d = js(f"https://brasilapi.com.br/api/banks/v1/{c}")
    except Exception as e: err(e); return
    print(f"  {W}codigo{N}   {d.get('code')}\n  {W}nome{N}     {d.get('name')}\n  {W}completo{N} {d.get('fullName')}\n  {W}ispb{N}     {d.get('ispb')}")
    reg("banco", c, d)

def c_ncm(a=None):
    q = a or ask("produto ou ncm")
    try: d = js("https://brasilapi.com.br/api/ncm/v1?search="+urllib.parse.quote(q))
    except Exception as e: err(e); return
    for x in d[:18]: print(f"  {W}{x.get('codigo')}{N} {x.get('descricao')[:110]}")
    reg("ncm", q, {"n":len(d)})

def c_isbn(a=None):
    c = dig(a or ask("isbn"))
    if len(c) not in (10,13): err("10 ou 13"); return
    try:
        d = js(f"https://brasilapi.com.br/api/isbn/v1/{c}")
        print(f"  {W}titulo{N}   {d.get('title')}\n  {W}autores{N}  {', '.join(d.get('authors') or [])}\n  {W}editora{N}  {d.get('publisher')}\n  {W}ano{N}      {d.get('year')}\n  {W}paginas{N}  {d.get('page_count')}")
        reg("isbn", c, d)
    except Exception as e: err(e)

def c_feriado(a=None):
    ano = a or ask(f"ano (enter={datetime.now().year})") or str(datetime.now().year)
    try: d = js(f"https://brasilapi.com.br/api/feriados/v1/{ano}")
    except Exception as e: err(e); return
    for f in d: print(f"  {W}{f.get('date')}{N} {f.get('name')}")
    reg("feriado", ano, {"n":len(d)})

def c_uf(a=None):
    uf = (a or ask("uf")).upper()[:2]
    if len(uf)!=2: err("uf invalida"); return
    try: d = js(f"https://brasilapi.com.br/api/ibge/municipios/v1/{uf}")
    except Exception as e: err(e); return
    print(f"  {W}total{N} {len(d)}\n"); print("  " + ", ".join(m["nome"] for m in d))
    reg("uf", uf, {"n":len(d)})

def c_cot(a=None):
    for par in ("USD-BRL","EUR-BRL","BTC-BRL"):
        try:
            d = list(js(f"https://economia.awesomeapi.com.br/last/{par}").values())[0]
            print(f"  {W}{d.get('code')}{N}  R$ {float(d.get('bid',0)):.2f}   {PD}{d.get('name')}{N}")
        except Exception: err(par)
    reg("cot", "cambio", {"ok":1})

def _p(ip,p):
    s = socket.socket(); s.settimeout(1.0)
    try: return p if s.connect_ex((ip,p))==0 else None
    except Exception: return None
    finally: s.close()

def c_head(a=None):
    u = a or ask("url")
    if not u: return
    if not u.startswith("http"): u = "https://"+u
    try:
        st,hd,_ = get(u, head=True)
        print(f"  {W}status{N} {st}")
        for k,v in hd.items(): print(f"  {W}{k}{N}: {v}")
        reg("header", u, {"status":st})
    except Exception as e: err(e)

def c_meuip(a=None):
    try: ip = get("https://ifconfig.me/ip")[2].strip()
    except Exception as e: err(e); return
    av(ip); print(); ident(ip); print(); geo(ip)

def c_hist(a=None):
    try: ls = [l for l in open(LOG,encoding="utf-8").read().splitlines() if l.strip()]
    except Exception: ls = []
    if not ls: av("nada"); return
    print(f"  {PD}{len(ls)} registros salvos{N}\n")
    for i,l in enumerate(ls[-20:],1):
        try:
            x = json.loads(l); print(f"  {PD}{i:02d}{N} {x.get('h')} {x.get('t',''):<7} {x.get('a')}")
        except Exception: pass

def c_dump(a=None):
    if not H: av("nada"); return
    f = os.path.join(BASE,"dump_"+datetime.now().strftime("%d%m_%H%M%S")+".json")
    open(f,"w",encoding="utf-8").write(json.dumps(H,ensure_ascii=False,indent=2)); ok(f)



BRAZIL_DDDS = {
    "11":"SP","12":"SP","13":"SP","14":"SP","15":"SP","16":"SP","17":"SP","18":"SP","19":"SP",
    "21":"RJ","22":"RJ","24":"RJ","27":"ES","28":"ES","31":"MG","32":"MG","33":"MG","34":"MG","35":"MG","37":"MG","38":"MG",
    "41":"PR","42":"PR","43":"PR","44":"PR","45":"PR","46":"PR","47":"SC","48":"SC","49":"SC",
    "51":"RS","53":"RS","54":"RS","55":"RS","61":"DF","62":"GO","63":"TO","64":"GO","65":"MT","66":"MT","67":"MS","68":"AC","69":"RO",
    "71":"BA","73":"BA","74":"BA","75":"BA","77":"BA","79":"SE","81":"PE","82":"AL","83":"PB","84":"RN","85":"CE","86":"PI","87":"PE","88":"CE","89":"PI",
    "91":"PA","92":"AM","93":"PA","94":"PA","95":"RR","96":"AP","97":"AM","98":"MA","99":"MA"
}
COUNTRY_CODES = {
    "1":"EUA/Canadá","7":"Rússia/Cazaquistão","20":"Egito","27":"África do Sul","30":"Grécia","31":"Países Baixos",
    "32":"Bélgica","33":"França","34":"Espanha","36":"Hungria","39":"Itália","40":"Romênia","41":"Suíça",
    "43":"Áustria","44":"Reino Unido","45":"Dinamarca","46":"Suécia","47":"Noruega","48":"Polônia","49":"Alemanha",
    "51":"Peru","52":"México","54":"Argentina","55":"Brasil","56":"Chile","57":"Colômbia","58":"Venezuela",
    "60":"Malásia","61":"Austrália","62":"Indonésia","63":"Filipinas","64":"Nova Zelândia","65":"Singapura",
    "66":"Tailândia","81":"Japão","82":"Coreia do Sul","84":"Vietnã","86":"China","90":"Turquia","91":"Índia",
    "92":"Paquistão","93":"Afeganistão","94":"Sri Lanka","95":"Mianmar","98":"Irã","212":"Marrocos",
    "213":"Argélia","216":"Tunísia","351":"Portugal","352":"Luxemburgo","353":"Irlanda","354":"Islândia",
    "358":"Finlândia","359":"Bulgária","370":"Lituânia","371":"Letônia","372":"Estônia","380":"Ucrânia",
    "420":"Tchéquia","421":"Eslováquia","852":"Hong Kong","853":"Macau","855":"Camboja","856":"Laos",
    "880":"Bangladesh","886":"Taiwan","971":"Emirados Árabes Unidos","972":"Israel","974":"Catar","977":"Nepal","998":"Uzbequistão"
}

def c_tel(a=None):
    raw = (a or ask("numero com DDD ou +codigo do pais")).strip()
    if not raw: return
    digits = re.sub(r"\D", "", raw)
    international = raw.startswith("+") or raw.startswith("00")
    if raw.startswith("00"):
        digits = digits[2:]
    if not international and len(digits) in (10,11):
        digits = "55" + digits
    country = None
    for n in (3,2,1):
        cc = digits[:n]
        if cc in COUNTRY_CODES:
            country = (cc, COUNTRY_CODES[cc])
            break
    if not country:
        raise ValueError("codigo internacional nao reconhecido; use +codigo do pais")
    cc, country_name = country
    national = digits[len(cc):]
    print(f"  {W}pais{N}       {country_name} (+{cc})")
    if cc == "55":
        if len(national) not in (10,11):
            raise ValueError("numero brasileiro deve ter DDD e 8 ou 9 digitos")
        ddd = national[:2]
        if ddd not in BRAZIL_DDDS:
            raise ValueError("DDD brasileiro nao reconhecido")
        print(f"  {W}DDD{N}        {ddd}")
        print(f"  {W}estado{N}     {BRAZIL_DDDS[ddd]}")
        print(f"  {W}formato{N}    plausivel para numero brasileiro")
    else:
        print(f"  {W}formato{N}    codigo do pais reconhecido; validacao completa indisponivel offline")
    print(f"  {PD}Nao consulta titular, endereco, localizacao, contas ou historico do numero.{N}")
    reg("telefone-metadata", "+"+digits[:len(cc)+2], {"pais":country_name,"codigo_pais":cc})

def c_email(a=None):
    raw = (a or ask("email para validar")).strip()
    if not raw: return
    if len(raw) > 254 or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[A-Za-z]{2,63}", raw):
        raise ValueError("formato de email invalido")
    local, domain = raw.rsplit("@",1)
    try:
        domain = domain.rstrip(".").encode("idna").decode("ascii").lower()
    except UnicodeError:
        raise ValueError("dominio invalido")
    if len(local) > 64 or len(domain) > 253:
        raise ValueError("email fora dos limites de tamanho")
    print(f"  {W}dominio{N}  {domain}")
    providers = {
        "gmail.com":"Google/Gmail","outlook.com":"Microsoft","hotmail.com":"Microsoft",
        "live.com":"Microsoft","yahoo.com":"Yahoo","icloud.com":"Apple",
        "proton.me":"Proton","protonmail.com":"Proton","zoho.com":"Zoho"
    }
    if domain in providers:
        print(f"  {W}provedor{N}  {providers[domain]}")
    mx = []
    try:
        data = js("https://dns.google/resolve?name="+urllib.parse.quote(domain)+"&type=MX")
        mx = [x.get("data","") for x in data.get("Answer",[]) if x.get("data")]
        if mx:
            print(f"  {W}MX{N}       encontrado: {', '.join(mx[:3])}")
        else:
            print(f"  {Y}MX{N}       nenhum registro MX encontrado")
    except Exception as e:
        print(f"  {Y}DNS{N}      nao foi possivel verificar MX: {e}")
    print(f"  {PD}Verifica apenas sintaxe e dominio; nao confirma caixa postal, titular ou contas.{N}")
    reg("email-metadata", domain, {"provedor":providers.get(domain), "mx":bool(mx)})

def c_chat(a=None):
    path = os.path.join(BASE, "assistant.py")
    if not os.path.isfile(path):
        err("assistente local nao instalado; execute bash ~/anonx/Python.py")
        return
    subprocess.run([sys.executable, path], check=False)


MENU = [("01","ip",c_ip),("02","host → ip",c_host),("03","cnpj",c_cnpj),("04","cep",c_cep),
        ("05","dominio / whois",c_dom),("06","dns",c_dns),("07","meu ip",c_meuip),("08","headers",c_head),
        ("09","asn",c_asn),("10","mac",c_mac),("11","banco",c_banco),("12","ncm",c_ncm),
        ("13","isbn",c_isbn),("14","feriados",c_feriado),("15","municipios",c_uf),("16","cotacao",c_cot),
        ("17","historico",c_hist),("18","exportar",c_dump),
        ("19","telefone / DDD",c_tel),("20","email / dominio",c_email),("21","chat local",c_chat)]
CMD = {r: f for _,r,f in MENU}
CMD.update({num: f for num, _, f in MENU})

def ajuda():
    cl(); print(f"{P3}ANONX{N} {PD}5.1 — base clássica + assistente local{N}\n")
    print(f"  {W}uso{N}      anonx [comando] [alvo]\n  {W}exemplo{N}  anonx ip 8.8.8.8\n  {W}exemplo{N}  anonx dns example.com\n  {W}exemplo{N}  anonx cep 01310100\n")
    ln(); print(f"  {PD}sem comando abre o painel{N}\n")
    for c,r,_ in MENU: print(f"  {PD}{c}{N} {r.replace(' → ','/')}")
    ln(); print(f"  {PD}chaves opcionais{N} cpf.key · placa.key  {PD}em{N} ~/anonimatoX")

def tela():
    cl(); print(f"{P}{MASC}{N}")
    print(f"{P3}{NOME}{N}")
    print(f"{PD}        consultas · termux · {datetime.now().strftime('%d/%m %H:%M')}{N}")
    ln()
    for i in range(0, len(MENU), 2):
        a = MENU[i]; b = MENU[i+1] if i+1 < len(MENU) else ("  ","",None)
        print(f" {PD}[{N}{P3}{a[0]}{N}{PD}]{N} {a[1]:<17}{PD}[{N}{P3}{b[0]}{N}{PD}]{N} {b[1]}")
    ln()
    print(f" {PD}[{N}{P3}?{N}{PD}]{N} ajuda              {PD}[{N}{P3}00{N}{PD}]{N} sair")

CHECKS = [("cep","https://brasilapi.com.br/api/cep/v1/01310100",0),
          ("cnpj","https://brasilapi.com.br/api/cnpj/v1/19131243000197",0),
          ("cnpj alt","https://publica.cnpj.ws/cnpj/19131243000197",0),
          ("ddd","https://brasilapi.com.br/api/ddd/v1/11",0),
          ("banco","https://brasilapi.com.br/api/banks/v1/1",0),
          ("ncm","https://brasilapi.com.br/api/ncm/v1?search=arroz",0),
          ("isbn","https://brasilapi.com.br/api/isbn/v1/9788545702870",0),
          ("feriados","https://brasilapi.com.br/api/feriados/v1/2026",0),
          ("ibge","https://brasilapi.com.br/api/ibge/municipios/v1/SP",0),
          ("registrobr","https://brasilapi.com.br/api/registrobr/v1/brasilapi.com.br",0),
          ("viacep","https://viacep.com.br/ws/01310100/json/",0),
          ("ip-api","http://ip-api.com/json/8.8.8.8?fields=status,country",0),
          ("ipinfo","https://ipinfo.io/8.8.8.8/json",0),
          ("rdap","https://rdap.lacnic.net/rdap/ip/200.160.2.3",0),
          ("dns","https://dns.google/resolve?name=google.com&type=A",0),
          ("mac","https://api.macvendors.com/005056",0),
          ("cotacao","https://economia.awesomeapi.com.br/last/USD-BRL",0),
          ("meu ip","https://ifconfig.me/ip",0),
          ("busca 1","https://html.duckduckgo.com/html/?q=teste",0),
          ("busca 2","https://www.bing.com/search?q=teste",0),
          ("cpf","https://api.cpfhub.io/cpf/00000000000",1),
          ("placa","https://wdapi2.com.br/consulta/ABC1D23/teste",1)]

def teste():
    print(f"python {sys.version.split()[0]}\n")
    falhas = 0
    for nome,u,chave in CHECKS:
        try:
            get(u,12); print(f"  {G}ok{N}    {nome}")
        except Exception as e:
            if chave: print(f"  {Y}chave{N} {nome} (precisa de chave)")
            else: print(f"  {R}falha{N} {nome}  {D}{e}{N}"); falhas += 1
    print()
    try:
        open(LOG,"a").write(json.dumps({"t":"teste","a":"x","h":"00/00 00:00"})+"\n")
        open(LOG,encoding="utf-8").read(); print(f"  {G}ok{N}    log gravado e lido")
    except Exception as e: print(f"  {R}falha{N} log {e}"); falhas += 1
    try:
        socket.gethostbyname("google.com"); print(f"  {G}ok{N}    dns local")
    except Exception: print(f"  {R}falha{N} dns local"); falhas += 1
    print(f"\n{PD}{'tudo ok' if not falhas else str(falhas)+' falha(s)'}{N}")

def main():
    os.makedirs(BASE, exist_ok=True)
    a = sys.argv[1:]
    if a and a[0] == "--test": teste(); return
    if a:
        c = a[0].lower()
        if c in ("help","ajuda","-h","--help"): ajuda(); return
        f = CMD.get(c)
        if not f: err(f"comando '{c}' nao existe"); print(); ajuda(); return
        cl(); tela(); print()
        topo(c)
        try: f(a[1] if len(a)>1 else None)
        except KeyboardInterrupt: av("cancelado")
        except Exception as e: err(e)
        base(); return
    while True:
        tela()
        o = input(f"{P}[{N}{P3}?{N}{P}]{N} ").strip().lower()
        if o == "00": print(f"\n{PD}ANONX encerrado.{N}"); break
        if o in ("?","help","ajuda"): ajuda(); pausa(); continue
        m = next((x for x in MENU if x[0]==o), None)
        if not m: err("codigo errado"); time.sleep(.7); continue
        cl(); topo(m[1])
        try: m[2]()
        except KeyboardInterrupt: av("cancelado")
        except Exception as e: err(e)
        base(); pausa()

if __name__ == "__main__":
    try: main()
    except KeyboardInterrupt: print()
