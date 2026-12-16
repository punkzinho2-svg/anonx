cat > ~/anonimatoX/anonimatoX.py << 'FIM'
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# anonx 5.0
import os, sys, json, re, time, socket, hashlib, getpass
import urllib.request, urllib.parse, urllib.error
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor

BASE = os.path.expanduser("~/anonimatoX")
LOG, KEYF, SENF, PLCF = (os.path.join(BASE,"consultas.log"), os.path.join(BASE,"cpf.key"),
                         os.path.join(BASE,"senha.txt"), os.path.join(BASE,"placa.key"))
SENHA, MAXT, BLOQ, TO = "21107269", 3, 60, 12
UA = "Mozilla/5.0 (Linux; Android 13; SM-A155M) AppleWebKit/537.36 Chrome/124 Mobile Safari/537.36"
H = []

N="\033[0m"; W="\033[1;37m"; D="\033[2m"
P="\033[38;5;141m"; P2="\033[38;5;98m"; P3="\033[38;5;177m"; PD="\033[38;5;60m"
G="\033[38;5;114m"; R="\033[38;5;204m"; Y="\033[38;5;180m"

PORTAS = [21,22,23,25,53,80,110,143,443,445,587,993,995,1433,2082,3000,3306,3389,5432,5900,6379,8080,8443,8888,9000,27017]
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

def login():
    lk = os.path.join(BASE,".lock")
    if os.path.exists(lk):
        try:
            f = BLOQ-(time.time()-float(ler(lk)))
            if f > 0: av(f"travado {int(f)+1}s"); time.sleep(f+1)
        except Exception: pass
    for i in range(1,MAXT+1):
        try: s = getpass.getpass(f"{P}[{N}{P3}+{N}{P}]{N} senha{PD}:{N} ")
        except Exception: s = input(f"{P}[+]{N} senha: ")
        if s == senha():
            ok("liberado"); os.path.exists(lk) and os.remove(lk); time.sleep(.3); return True
        err(f"errada {i}/{MAXT}")
    open(lk,"w").write(str(time.time())); err(f"travado {BLOQ}s"); return False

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
    try: print(f"  {W}rdns{N}     {socket.gethostbyaddr(ip)[0]}")
    except Exception: pass
    try:
        h = js(f"https://ipinfo.io/{ip}/json", 8).get("hostname")
        if h: print(f"  {W}host{N}     {h}")
    except Exception: pass
    d = rdap(ip)
    if d:
        t, tdoc = entidades(d.get("entities"), "registrant")
        resp, _ = entidades(d.get("entities"), "administrative")
        if d.get("startAddress"): print(f"  {W}faixa{N}    {d.get('startAddress')} - {d.get('endAddress')}")
        if t: print(f"  {W}titular{N}  {t}")
        if tdoc: print(f"  {W}doc{N}      {tdoc}")
        if resp: print(f"  {W}resp{N}     {resp}")
        if d.get("country"): print(f"  {W}pais{N}     {d.get('country')}")
        if t and any(x in t.upper() for x in OPS): print(f"  {PD}bloco de operadora - assinante nao exposto{N}")
        if t or d.get("startAddress"): return
    try:
        m = re.search(r"(?im)^refer:\s*(\S+)", sock("whois.iana.org", ip))
        out = sock(m.group(1) if m else "whois.lacnic.net", ip)
        for k,r in (("inetnum","faixa"),("inet6num","faixa"),("owner","titular"),
                    ("ownerid","doc"),("responsible","resp"),("country","pais")):
            mm = re.search(r"(?im)^"+re.escape(k)+r":\s*(.+)$", out)
            if mm: print(f"  {W}{r:<8}{N} {mm.group(1).strip()}")
    except Exception: pass

def geo(ip):
    d = js("http://ip-api.com/json/"+urllib.parse.quote(ip)+"?fields=status,message,query,country,regionName,city,zip,lat,lon,timezone,isp,org,as,mobile,proxy,hosting")
    if d.get("status") != "success": err(d.get("message","falhou")); return
    for k,r in (("query","ip"),("country","pais"),("regionName","uf"),("city","cidade"),("zip","cep"),
                ("lat","lat"),("lon","lon"),("timezone","fuso"),("isp","isp"),("org","org"),
                ("as","asn"),("mobile","movel"),("proxy","proxy"),("hosting","host")):
        if d.get(k) not in (None,"",[]): print(f"  {W}{r:<8}{N} {d[k]}")
    if d.get("lat"): print(f"  {PD}maps.google.com/?q={d['lat']},{d['lon']}{N}")
    reg("ip", ip, d)

def c_ip(a=None):
    ip = a or ask("ip (vazio = seu)")
    if not ip:
        try: ip = get("https://ifconfig.me/ip")[2].strip()
        except Exception as e: err(e); return
        av(ip)
    ident(ip); print(); geo(ip)

def c_host(a=None):
    a = a or ask("nome / dominio")
    if not a: return
    try: rs = socket.getaddrinfo(a,None,socket.AF_UNSPEC,socket.SOCK_STREAM)
    except Exception as e: err(f"nao resolve: {e}"); return
    ips = sorted({r[4][0] for r in rs})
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

def c_nome(a=None):
    n = a or ask("nome completo")
    if not n: return
    v = set()
    for q in (f'"{n}"', f'"{n}" cpf', f'"{n}" cidade', f'"{n}" empresa', f'"{n}" processo'):
        for t,u in busca(q,4):
            if u in v: continue
            v.add(u); print(f"  {W}{t}{N}\n  {PD}{u[:88]}{N}")
        time.sleep(.6)
    if not v: av("nada retornado")
    reg("nome", n, {"n":len(v)})

def cpf_ok(c):
    if len(c)!=11 or len(set(c))==1: return False
    for i in (9,10):
        s = sum(int(c[x])*((i+1)-x) for x in range(i))
        if (s*10)%11%10 != int(c[i]): return False
    return True

def c_cpf(a=None):
    c = dig(a or ask("cpf"))
    if len(c)!=11: err("11 digitos"); return
    print(f"  {W}cpf{N}      {c[:3]}.{c[3:6]}.{c[6:9]}-{c[9:]}")
    ok("valido" if cpf_ok(c) else "invalido")
    k = os.environ.get("CPF_KEY") or ler(KEYF)
    if not k: print(f"  {PD}sem chave: validou apenas{N}"); reg("cpf",c,{"v":cpf_ok(c)}); return
    try:
        r = urllib.request.Request("https://api.cpfhub.io/cpf/"+c, headers={"x-api-key":k,"User-Agent":UA})
        with urllib.request.urlopen(r, timeout=15) as x: d = json.loads(x.read().decode())
        if not d.get("success", True) and d.get("error"): err(d["error"]); return
        for kk,v in d.items():
            if isinstance(v,(str,int)) and v and kk != "success": print(f"  {W}{kk:<8}{N} {v}")
        reg("cpf", c, d)
    except Exception as e: err(e)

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
                 "cep":e.get("cep"),"ddd_telefone_1":(e.get("ddd1") or "")+(e.get("telefone1") or ""),
                 "email":e.get("email"),"qsa":r.get("socios") or []}
        except Exception as ex: err(ex); return
    e = d.get("estabelecimento") or {}
    for k,r in (("razao_social","razao"),("nome_fantasia","fantasia"),("descricao_situacao_cadastral","situacao"),
                ("data_inicio_atividade","abertura"),("capital_social","capital"),("descricao_porte","porte"),
                ("cnae_fiscal_descricao","cnae"),("logradouro","rua"),("numero","num"),("bairro","bairro"),
                ("municipio","cidade"),("uf","uf"),("cep","cep"),("ddd_telefone_1","tel"),("email","email")):
        v = d.get(k) or e.get(k)
        if v not in (None,"",[]): print(f"  {W}{r:<9}{N} {v}")
    for s in (d.get("qsa") or e.get("socios") or []):
        q = s.get("qualificacao_socio") or s.get("qualificacao")
        print(f"  {P3}socio{N} {s.get('nome_socio') or s.get('nome')} {PD}|{N} {q.get('descricao') if isinstance(q,dict) else q}")
    reg("cnpj", c, d)

def c_tel(a=None):
    t = dig(a or ask("telefone com ddd"))
    if len(t) not in (10,11): err("10 ou 11 digitos"); return
    ddd, num = t[:2], t[2:]
    print(f"  {W}numero{N}   ({ddd}) {num[:4]}-{num[4:]}")
    ok("celular" if len(t)==11 and num[0]=="9" else "fixo")
    try:
        d = js(f"https://brasilapi.com.br/api/ddd/v1/{ddd}")
        print(f"  {W}uf{N}       {d.get('state')}\n  {W}cidades{N}  {len(d.get('cities',[]))}")
        print(f"  {PD}{', '.join(d.get('cities',[])[:16])}{N}")
    except Exception: av("ddd nao localizado")
    reg("tel", t, {"ddd":ddd})

def c_mail(a=None):
    m = a or ask("e-mail")
    if "@" not in m: err("invalido"); return
    dom = m.split("@")[1]
    print(f"  {W}dominio{N}  {dom}")
    mx = []
    try: mx = [x.get("data") for x in (js(f"https://dns.google/resolve?name={urllib.parse.quote(dom)}&type=MX").get("Answer") or []) if x.get("data")]
    except Exception: pass
    ok("recebe e-mail") if mx else av("sem mx")
    print(f"  {W}avatar{N}   https://gravatar.com/avatar/{hashlib.md5(m.lower().strip().encode()).hexdigest()}?d=404")
    for t,u in busca(f'"{m}"',4): print(f"  {W}{t}{N}\n  {PD}{u[:88]}{N}")
    reg("mail", m, {"mx":mx})

def c_user(a=None):
    u = a or ask("nick")
    if not u: return
    def chk(b):
        try: return b, get(f"https://{b}/{u}", 10, True)[0]
        except urllib.error.HTTPError as e: return b, e.code
        except Exception: return b, 0
    with ThreadPoolExecutor(max_workers=12) as ex:
        for b,st in ex.map(chk, REDES):
            if st == 200: print(f"  {G}+{N} {b}/{u}")
            elif st == 0: print(f"  {PD}~ {b}{N}")
            else: print(f"  {R}-{N} {b}")
    reg("user", u, {"n":len(REDES)})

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
    a = a or ask("dominio ou ip")
    if not a: return
    try:
        if re.search(r"[a-z]", a, re.I):
            t = a.rsplit(".",1)[-1].lower()
            if t == "br": out = sock("whois.registro.br", a)
            else:
                m = re.search(r"(?im)^whois:\s*(\S+)", sock("whois.iana.org", a))
                out = sock(m.group(1) if m else "whois.iana.org", a)
            print(f"{PD}{out[:2400]}{N}")
        else:
            print(f"  {PD}use o comando ip para dados do bloco{N}")
    except Exception as e: err(e)
    reg("whois", a, {"ok":1})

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

def c_placa(a=None):
    p = re.sub(r"[^A-Za-z0-9]","", a or ask("placa")).upper()
    if not re.fullmatch(r"[A-Z]{3}[0-9][A-Z0-9][0-9]{2}", p): av("formato estranho")
    print(f"  {W}placa{N}   {p}")
    k = ler(PLCF)
    if not k: print(f"  {PD}sem chave (wdapi2) - so formato{N}"); return
    try:
        d = js(f"https://wdapi2.com.br/consulta/{p}/{k}", 15)
        if d.get("message") and len(d) == 1: err(d["message"]); return
        for kk,v in d.items():
            if isinstance(v,(str,int)) and v: print(f"  {W}{kk[:12]:<12}{N} {v}")
        reg("placa", p, d)
    except Exception as e: err(e)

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

def c_porta(a=None):
    a = a or ask("ip ou dominio")
    if not a: return
    try: ip = socket.gethostbyname(a)
    except Exception as e: err(e); return
    av(f"{ip} | {len(PORTAS)} portas"); achou = []
    with ThreadPoolExecutor(max_workers=32) as ex:
        for p in ex.map(lambda x:_p(ip,x), PORTAS):
            if p:
                achou.append(p)
                try: sv = socket.getservbyport(p)
                except Exception: sv = "?"
                print(f"  {G}+{N} {p:<6}{PD}{sv}{N}")
    if not achou: av("nada aberto")
    reg("porta", a, {"ip":ip,"abertas":achou})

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

def c_senha(a=None):
    n = getpass.getpass(f"{P}[+]{N} nova senha: ")
    if len(n)<4: err("minimo 4"); return
    open(SENF,"w").write(n); ok("trocada")

MENU = [("01","ip",c_ip),("02","host → ip",c_host),("03","nome",c_nome),("04","cpf",c_cpf),
        ("05","cnpj",c_cnpj),("06","telefone",c_tel),("07","e-mail",c_mail),("08","user",c_user),
        ("09","cep",c_cep),("10","dominio / whois",c_dom),("11","dns",c_dns),("12","portas",c_porta),
        ("13","meu ip",c_meuip),("14","headers",c_head),("15","asn",c_asn),("16","mac",c_mac),
        ("17","placa",c_placa),("18","banco",c_banco),("19","ncm",c_ncm),("20","isbn",c_isbn),
        ("21","feriados",c_feriado),("22","municipios",c_uf),("23","cotacao",c_cot),
        ("24","historico",c_hist),("25","exportar",c_dump),("26","trocar senha",c_senha)]

CMD = {r: f for _,r,f in MENU}

def ajuda():
    cl(); print(f"{P3}anonx{N} {PD}5.0{N}\n")
    print(f"  {W}uso{N}      anonx [comando] [alvo]\n  {W}exemplo{N}  anonx ip 8.8.8.8\n  {W}exemplo{N}  anonx cpf 12345678909\n  {W}exemplo{N}  anonx cep 01310100\n")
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
        tela(); print()
        if not login(): sys.exit(1)
        cl(); topo(c)
        try: f(a[1] if len(a)>1 else None)
        except KeyboardInterrupt: av("cancelado")
        except Exception as e: err(e)
        base(); return
    tela()
    if not login(): sys.exit(1)
    while True:
        tela()
        o = input(f"{P}[{N}{P3}?{N}{P}]{N} ").strip().lower()
        if o == "00": print(f"\n{PD}flw{N}"); break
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
FIM
