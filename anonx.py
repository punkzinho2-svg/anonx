#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ANONX 7.0 — consultas públicas e diagnóstico defensivo para Termux."""
import os, sys, json, re, time, socket, ssl, ipaddress, hashlib
import urllib.request, urllib.parse
from urllib.parse import urlsplit
from datetime import datetime

BASE = os.path.expanduser("~/anonimatoX")
LOG = os.path.join(BASE, "consultas.log")
TO = 10
UA = "ANONX/7.0 (Termux; public diagnostics)"
N="\033[0m"; W="\033[1;37m"; D="\033[2m"
P="\033[38;5;141m"; P3="\033[38;5;177m"; PD="\033[38;5;60m"
G="\033[38;5;114m"; R="\033[38;5;204m"; Y="\033[38;5;180m"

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
def ln(): print(f"{PD}{'─'*48}{N}")
def topo(t): print(f"{P}┌─{N} {W}{t.upper()}{N} {P}{'─'*max(2,44-len(t))}┐{N}")
def base(): print(f"{P}└{'─'*48}┘{N}")
def ok(t): print(f"{G}▸{N} {t}")
def err(t): print(f"{R}▸{N} {t}")
def av(t): print(f"{Y}▸{N} {t}")
def pausa(): input(f"\n{PD}enter...{N}")

def reg(tipo, alvo, dados):
    item = {"hora":datetime.now().strftime("%d/%m/%Y %H:%M"),"tipo":tipo,"alvo":alvo,"dados":dados}
    try:
        os.makedirs(BASE, exist_ok=True)
        with open(LOG,"a",encoding="utf-8") as f: f.write(json.dumps(item,ensure_ascii=False)+"\n")
    except OSError: pass

def js(url, timeout=TO):
    req = urllib.request.Request(url, headers={"User-Agent":UA,"Accept":"application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8","replace"))

def safe_host(host):
    host = (host or "").strip().strip(".")
    if not host or len(host) > 253 or any(c.isspace() for c in host):
        raise ValueError("dominio invalido")
    try:
        ip = ipaddress.ip_address(host)
        if not ip.is_global: raise ValueError("somente IP publico e aceito")
        return str(ip)
    except ValueError as e:
        if "somente IP publico" in str(e): raise
    if not re.fullmatch(r"(?=.{1,253}$)(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)(?:\.(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?))+", host):
        raise ValueError("informe um dominio valido, como example.com")
    try:
        infos = socket.getaddrinfo(host, None, type=socket.SOCK_STREAM)
        ips = sorted({x[4][0] for x in infos})
    except OSError as e: raise ValueError(f"DNS nao resolveu: {e}")
    if not ips: raise ValueError("dominio sem endereco")
    if any(not ipaddress.ip_address(x).is_global for x in ips):
        raise ValueError("dominio resolve para endereco privado/local; consulta bloqueada")
    return host.encode("idna").decode("ascii")

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

def http(url, method="GET", timeout=TO):
    req = urllib.request.Request(url, headers={"User-Agent":UA}, method=method)
    opener = urllib.request.build_opener(NoRedirect)
    try:
        with opener.open(req, timeout=timeout) as r:
            return r.status, dict(r.headers.items()), r.read(4096).decode("utf-8","replace")
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers.items()), ""

def url_input(value):
    raw = value or ask("URL (ex.: https://example.com)")
    if not raw: return None
    if "://" not in raw: raw = "https://" + raw
    p = urlsplit(raw)
    if p.scheme not in ("http","https") or not p.hostname or p.username or p.password:
        raise ValueError("URL invalida; use http(s), sem usuario ou senha embutidos")
    host = safe_host(p.hostname)
    return p, host

def c_ip(a=None):
    raw = a or ask("IP publico")
    if not raw: return
    ip = ipaddress.ip_address(raw)
    if not ip.is_global: raise ValueError("por seguranca, somente IP publico")
    try:
        d = js("https://ip-api.com/json/"+urllib.parse.quote(str(ip))+"?fields=status,message,query,country,regionName,isp,org,as,proxy,hosting")
        if d.get("status") != "success": raise ValueError(d.get("message","sem dados"))
        for k,n in (("query","IP"),("country","pais"),("regionName","regiao"),("isp","ISP"),("org","organizacao"),("as","ASN"),("proxy","proxy"),("hosting","hosting")):
            if d.get(k) not in (None,"",[]): print(f"  {W}{n:<13}{N} {d[k]}")
        try: print(f"  {W}{'DNS reverso':<13}{N} {socket.gethostbyaddr(str(ip))[0]}")
        except OSError: pass
        reg("ip",str(ip),d)
    except Exception as e: err(e)

def c_host(a=None):
    host = safe_host(a or ask("dominio publico"))
    infos = sorted({x[4][0] for x in socket.getaddrinfo(host,None,type=socket.SOCK_STREAM)})
    for ip in infos: print(f"  {W}{ip}{N}")
    reg("host",host,{"ips":infos})

def c_dns(a=None):
    host = safe_host(a or ask("dominio publico"))
    for typ in ("A","AAAA","MX","TXT","NS","CAA"):
        try:
            d=js("https://dns.google/resolve?name="+urllib.parse.quote(host)+"&type="+typ)
            vals=[x.get("data","") for x in d.get("Answer",[]) if x.get("data")]
            print(f"  {W}{typ:<6}{N} {', '.join(vals) if vals else '-'}")
        except Exception as e: print(f"  {W}{typ:<6}{N} {D}{e}{N}")
    reg("dns",host,{"types":["A","AAAA","MX","TXT","NS","CAA"]})

def c_tls(a=None):
    p,host=url_input(a)
    if not p: return
    if p.scheme != "https": raise ValueError("TLS exige uma URL https://")
    port=p.port or 443
    ctx=ssl.create_default_context()
    with socket.create_connection((host,port),timeout=TO) as raw:
        with ctx.wrap_socket(raw,server_hostname=host) as s:
            cert=s.getpeercert()
            print(f"  {W}host{N}       {host}\n  {W}TLS{N}        {s.version()}")
            print(f"  {W}emitido{N}    {cert.get('notBefore','-')}\n  {W}expira{N}     {cert.get('notAfter','-')}")
            print(f"  {W}emissor{N}    {cert.get('issuer', '-')}")
            reg("tls",host,{"tls":s.version(),"expires":cert.get("notAfter")})

def c_audit(a=None):
    p,host=url_input(a)
    if not p: return
    url=p.geturl()
    try: status,headers,_=http(url,"HEAD")
    except Exception:
        status,headers,_=http(url,"GET")
    print(f"  {W}HTTP status{N} {status}")
    checks=[
      ("Strict-Transport-Security","HSTS"),
      ("Content-Security-Policy","CSP"),
      ("X-Content-Type-Options","NoSniff"),
      ("X-Frame-Options","Frame"),
      ("Referrer-Policy","Referrer"),
      ("Permissions-Policy","Permissions")
    ]
    missing=[]
    for key,label in checks:
        val=next((v for k,v in headers.items() if k.lower()==key.lower()),None)
        print(f"  {G}OK{N} {label}: {val[:110]}" if val else f"  {Y}AUSENTE{N} {label}")
        if not val: missing.append(label)
    print(f"\n  {PD}{len(missing)} cabecalho(s) recomendado(s) ausente(s). Resultado informativo, nao e teste de invasao.{N}")
    reg("auditoria-web",url,{"status":status,"ausentes":missing})

def c_url(a=None):
    p,host=url_input(a)
    if not p: return
    print(f"  {W}esquema{N}    {p.scheme}")
    print(f"  {W}dominio{N}    {host}")
    print(f"  {W}porta{N}      {p.port or (443 if p.scheme=='https' else 80)}")
    print(f"  {W}caminho{N}    {p.path or '/'}")
    print(f"  {W}consulta{N}   {'presente' if p.query else 'nenhuma'}")
    print(f"  {W}fragmento{N}  {'presente' if p.fragment else 'nenhum'}")
    print(f"  {G}URL analisada localmente; nenhum formulario ou conta foi acessado.{N}")
    reg("url",host,{"scheme":p.scheme,"path":p.path})

def c_head(a=None):
    p,host=url_input(a)
    if not p: return
    status,headers,_=http(p.geturl(),"HEAD")
    print(f"  {W}status{N} {status}")
    for k,v in headers.items(): print(f"  {W}{k}{N}: {v}")
    reg("headers",p.geturl(),{"status":status,"headers":headers})

def c_meuip(a=None):
    for url in ("https://api.ipify.org","https://ifconfig.me/ip"):
        try:
            ip=urllib.request.urlopen(url,timeout=TO).read().decode().strip()
            ok("IP publico: "+ip); reg("meu-ip","local",{"ip":ip}); return
        except Exception: pass
    err("nao foi possivel consultar o IP")

def c_cnpj(a=None):
    c=re.sub(r"\D","",a or ask("CNPJ"))
    if len(c)!=14: raise ValueError("CNPJ deve ter 14 digitos")
    d=js(f"https://brasilapi.com.br/api/cnpj/v1/{c}")
    e=d.get("estabelecimento") or {}
    for k,n in (("razao_social","razao social"),("nome_fantasia","fantasia"),("descricao_situacao_cadastral","situacao"),("data_inicio_atividade","abertura"),("descricao_porte","porte"),("cnae_fiscal_descricao","atividade"),("logradouro","logradouro"),("numero","numero"),("bairro","bairro"),("municipio","cidade"),("uf","UF"),("cep","CEP")):
        v=d.get(k) or e.get(k)
        if v not in (None,"",[]): print(f"  {W}{n:<14}{N} {v}")
    reg("cnpj",c,{"razao_social":d.get("razao_social")})

def c_cep(a=None):
    c=re.sub(r"\D","",a or ask("CEP"))
    if len(c)!=8: raise ValueError("CEP deve ter 8 digitos")
    d=js(f"https://brasilapi.com.br/api/cep/v2/{c}")
    for k,n in (("cep","CEP"),("street","rua"),("neighborhood","bairro"),("city","cidade"),("state","UF")):
        if d.get(k): print(f"  {W}{n:<10}{N} {d[k]}")
    reg("cep",c,d)

def c_dom(a=None):
    host=safe_host(a or ask("dominio"))
    try:
        d=js("https://rdap.org/domain/"+urllib.parse.quote(host))
        print(f"  {W}dominio{N} {d.get('ldhName',host)}")
        print(f"  {W}status{N}  {', '.join(d.get('status',[])) or '-'}")
        for e in d.get("events",[]):
            if e.get("eventAction") in ("registration","expiration"): print(f"  {W}{e['eventAction']}{N} {e.get('eventDate')}")
        reg("rdap-dominio",host,{"status":d.get("status",[]),"events":d.get("events",[])})
    except Exception as e: err(e)

def c_asn(a=None):
    c_ip(a)

def c_mac(a=None):
    mac=re.sub(r"[^0-9a-f]","",(a or ask("MAC")).lower())
    if len(mac)<6: raise ValueError("informe ao menos os 6 primeiros caracteres")
    oui=mac[:6]
    try:
        name=urllib.request.urlopen("https://api.macvendors.com/"+oui,timeout=TO).read().decode().strip()
        ok("fabricante OUI: "+name)
    except Exception: av("fabricante nao localizado")
    reg("oui",oui,{"oui":oui})

def c_banco(a=None):
    c=re.sub(r"\D","",a or ask("codigo do banco"))
    d=js(f"https://brasilapi.com.br/api/banks/v1/{c}")
    for k,n in (("code","codigo"),("name","nome"),("fullName","nome completo"),("ispb","ISPB")):
        if d.get(k): print(f"  {W}{n}{N} {d[k]}")
    reg("banco",c,{"name":d.get("name")})

def c_ncm(a=None):
    q=a or ask("produto ou NCM")
    d=js("https://brasilapi.com.br/api/ncm/v1?search="+urllib.parse.quote(q))
    for x in d[:15]: print(f"  {W}{x.get('codigo')}{N} {x.get('descricao')}")
    reg("ncm",q,{"resultados":len(d)})

def c_isbn(a=None):
    c=re.sub(r"\D","",a or ask("ISBN"))
    if len(c) not in (10,13): raise ValueError("ISBN deve ter 10 ou 13 digitos")
    d=js(f"https://brasilapi.com.br/api/isbn/v1/{c}")
    for k,n in (("title","titulo"),("authors","autores"),("publisher","editora"),("year","ano"),("page_count","paginas")):
        if d.get(k): print(f"  {W}{n}{N} {d[k]}")
    reg("isbn",c,{"title":d.get("title")})

def c_feriado(a=None):
    ano=a or ask(f"ano (enter={datetime.now().year})") or str(datetime.now().year)
    if not ano.isdigit() or len(ano)!=4: raise ValueError("ano invalido")
    d=js(f"https://brasilapi.com.br/api/feriados/v1/{ano}")
    for x in d: print(f"  {W}{x.get('date')}{N} {x.get('name')}")
    reg("feriados",ano,{"total":len(d)})

def c_uf(a=None):
    uf=(a or ask("UF")).upper()
    if not re.fullmatch(r"[A-Z]{2}",uf): raise ValueError("UF invalida")
    d=js(f"https://brasilapi.com.br/api/ibge/municipios/v1/{uf}")
    print(f"  {W}total{N} {len(d)}")
    for x in d: print("  "+x.get("nome",""))
    reg("municipios",uf,{"total":len(d)})

def c_cot(a=None):
    for par in ("USD-BRL","EUR-BRL","BTC-BRL"):
        try:
            d=list(js(f"https://economia.awesomeapi.com.br/last/{par}").values())[0]
            print(f"  {W}{d.get('code')}{N} R$ {float(d.get('bid',0)):.2f} — {d.get('name')}")
        except Exception as e: err(f"{par}: {e}")
    reg("cotacao","cambio",{})

def c_hash(a=None):
    path=a or ask("caminho do arquivo local")
    if not path: return
    path=os.path.abspath(os.path.expanduser(path))
    if not os.path.isfile(path): raise ValueError("arquivo nao encontrado")
    h=hashlib.sha256()
    with open(path,"rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
    print(f"  {W}arquivo{N} {path}\n  {W}SHA-256{N} {h.hexdigest()}")
    reg("sha256",os.path.basename(path),{"sha256":h.hexdigest()})

def c_hist(a=None):
    try:
        with open(LOG,encoding="utf-8") as f: lines=f.readlines()
    except OSError: lines=[]
    if not lines: av("historico vazio"); return
    for line in lines[-25:]:
        try:
            x=json.loads(line); print(f"  {PD}{x.get('hora')}{N} {x.get('tipo'):<14} {x.get('alvo')}")
        except Exception: pass

def c_dump(a=None):
    try:
        with open(LOG,encoding="utf-8") as f: lines=[json.loads(x) for x in f if x.strip()]
    except OSError: lines=[]
    if not lines: av("nada para exportar"); return
    path=os.path.join(BASE,"relatorio_"+datetime.now().strftime("%Y%m%d_%H%M%S")+".json")
    with open(path,"w",encoding="utf-8") as f: json.dump(lines,f,ensure_ascii=False,indent=2)
    ok("relatorio salvo em "+path)

MENU=[
("01","ip publico",c_ip),("02","host → ip",c_host),("03","cnpj",c_cnpj),("04","cep",c_cep),
("05","dominio / RDAP",c_dom),("06","DNS completo",c_dns),("07","meu IP",c_meuip),("08","headers HTTP",c_head),
("09","ASN / IP",c_asn),("10","fabricante MAC",c_mac),("11","banco",c_banco),("12","NCM",c_ncm),
("13","ISBN",c_isbn),("14","feriados",c_feriado),("15","municipios",c_uf),("16","cotacao",c_cot),
("17","historico",c_hist),("18","exportar relatorio",c_dump),("19","auditoria web",c_audit),
("20","certificado TLS",c_tls),("21","analisar URL",c_url),("22","hash SHA-256",c_hash)]
CMD={str(i):f for i,(_,_,f) in enumerate(MENU,1)}
CMD.update({name:f for _,name,f in MENU})

def ajuda():
    print(f"{P3}ANONX{N} {PD}7.0 · Termux edition{N}")
    print("Uso: anonx [comando] [alvo]  |  anonx --test")
    for num,name,_ in MENU: print(f"  {PD}{num}{N} {name}")
    print("  comandos: dns, ip, tls, audit, url, hash, help")

def tela():
    cl(); print(f"{P}{MASC}{N}\n{P3}{NOME}{N}")
    print(f"  {W}BEM-VINDO AO ANONX 7.0{N}")
    print(f"{PD}  consultas publicas · diagnostico defensivo · {datetime.now().strftime('%d/%m %H:%M')}{N}")
    ln()
    for i in range(0,len(MENU),2):
        a=MENU[i]; b=MENU[i+1] if i+1<len(MENU) else ("  ","",None)
        print(f" [{P3}{a[0]}{N}] {a[1]:<19} [{P3}{b[0]}{N}] {b[1]}")
    ln(); print(f" [{P3}?{N}] ajuda                         [{P3}00{N}] sair")

def teste():
    falhas=0
    try: socket.gethostbyname("example.com"); ok("DNS local")
    except Exception as e: err("DNS local: "+str(e)); falhas+=1
    try:
        import urllib.parse
        p=urlsplit("https://example.com/test")
        assert p.hostname=="example.com" and p.scheme=="https"
        ok("analise de URL")
    except Exception as e: err("URL: "+str(e)); falhas+=1
    try:
        ip=ipaddress.ip_address("8.8.8.8")
        assert ip.is_global
        ok("validacao de IP publico")
    except Exception as e: err("IP: "+str(e)); falhas+=1
    try:
        os.makedirs(BASE,exist_ok=True)
        with open(os.path.join(BASE,".test"),"w") as f: f.write("ok")
        os.remove(os.path.join(BASE,".test"))
        ok("permissao de arquivos")
    except Exception as e: err("arquivos: "+str(e)); falhas+=1
    print(f"\n{G+'tudo certo'+N if not falhas else R+str(falhas)+' falha(s)'+N}")

def main():
    os.makedirs(BASE,exist_ok=True)
    args=sys.argv[1:]
    if args and args[0] in ("--test","test"): teste(); return
    if args and args[0] in ("help","ajuda","-h","--help"): ajuda(); return
    if args:
        key=args[0].lower()
        aliases={"audit":"auditoria web","tls":"certificado TLS","url":"analisar URL","hash":"hash SHA-256","dns":"DNS completo","ip":"ip publico"}
        f=CMD.get(aliases.get(key,key))
        if not f: err("comando desconhecido"); ajuda(); return
        try: f(" ".join(args[1:]) or None)
        except KeyboardInterrupt: av("cancelado")
        except Exception as e: err(str(e))
        return
    while True:
        tela()
        try: choice=input(f"{P}[{N}{P3}?{N}{P}]{N} ").strip().lower()
        except (EOFError,KeyboardInterrupt): print(); break
        if choice in ("00","sair","exit"): print("ANONX encerrado."); break
        if choice in ("?","help","ajuda"): ajuda(); pausa(); continue
        item=next((x for x in MENU if x[0]==choice),None)
        if not item: err("opcao invalida"); time.sleep(.6); continue
        cl(); topo(item[1])
        try: item[2]()
        except KeyboardInterrupt: av("cancelado")
        except Exception as e: err(str(e))
        base(); pausa()

if __name__=="__main__":
    main()
