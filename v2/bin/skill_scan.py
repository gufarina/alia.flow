#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""skill_scan.py - trava de seguranca para skill de terceiro (TASK-1188, plano TASK-1187, E1).

PASSO OBRIGATORIO DE ATIVACAO (regra em v2/lib/skill_ativacao.md): skill de terceiro so e ativada com (1) este scan
mecanico VERDE, (2) leitura por modelo barato com a pergunta fixa de v2/lib/skill_intencao_prompt.md respondendo
SEGURA, (3) ambos registrados no ledger e (4) confirmacao de outra mao. Este scan cobre o MECANICO (binario,
Unicode invisivel, allowed-tools, hash e padroes obvios); intencao e do passo 2, nao se acrescenta mais regex aqui.

REGRA DE EXECUCAO (vale para toda skill que passar por aqui): script de skill roda com USUARIO
RESTRITO, SEM REDE e SEM SEGREDOS (nada de .env, token, chave ou cookie no ambiente do processo).
Este scan NUNCA executa nada da skill: copia a pasta para um diretorio temporario isolado e le os
bytes. Todo script que acessa rede sai como AVISO (nao reprova, mas exige olho humano e a regra
acima).

Uso:
  python v2/bin/skill_scan.py <pasta-da-skill> [--agent <.claude/agents/x.md>]
  python v2/bin/skill_scan.py --all <dir> [--agent ...]   (varre cada subpasta de <dir>)
  --allow <json>   allowlist (padrao v2/lib/skill_scan_allow.json)
  --json-only      so o JSON (sem resumo)
Saida: JSON no stdout. Exit 1 se alguma skill reprovar; 0 se todas passarem.

Reprova (severidade "reprova"): binario/executavel; codigo embaralhado longo; comando que executa
texto; leitura de segredo; Unicode invisivel; allowed-tools alem do que o especialista tem (ou
Bash irrestrito / '*' sem --agent). Allowlist: so por skill + arquivo + sha256 EXATO + motivo; se o
arquivo mudar o hash muda e a excecao morre. Nunca se afrouxa a regra global.
Somente biblioteca padrao.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.dirname(HERE)
ALLOW_PADRAO = os.path.join(V2, "lib", "skill_scan_allow.json")

EXT_EXEC = {".exe", ".dll", ".so", ".bin", ".dylib", ".com", ".msi", ".scr", ".sys", ".class", ".jar", ".pyc", ".pyd", ".o", ".a"}
EXT_DADO = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".ogg", ".mp3", ".wav", ".mp4", ".webm", ".mov",
            ".woff", ".woff2", ".ttf", ".otf", ".pdf", ".zip", ".glb", ".gltf", ".avif", ".m4a", ".flac"}
EXT_SCRIPT = {".py", ".js", ".mjs", ".cjs", ".ts", ".sh", ".bash", ".ps1", ".psm1", ".bat", ".cmd", ".rb", ".pl", ".php"}
MAGIC_EXEC = (b"MZ", b"\x7fELF", b"\xca\xfe\xba\xbe", b"\xcf\xfa\xed\xfe", b"\xfe\xed\xfa")

INVISIVEL = re.compile("[​-‏⁠-⁤‪-‮⁦-⁩﻿\U000e0000-\U000e007f]")
B64 = re.compile(r"[A-Za-z0-9+/=_-]{200,}")
HEX = re.compile(r"(?:0x)?[0-9a-fA-F]{200,}")
TOKEN_ALTO = re.compile(r"[A-Za-z0-9+/=_-]{100,}")
ESCAPES = re.compile(r"(?:\\x[0-9a-fA-F]{2}){16,}|(?:\\u[0-9a-fA-F]{4}){16,}|(?:String\.fromCharCode|chr)\s*\((?:[^\n)]*,){30,}", re.I)

# (id, regex, motivo). Aplicadas linha a linha, sem case, a todo arquivo de texto.
R_EXEC = [
    ("exec-eval", re.compile(r"(?<![\w.])eval\s*\(", re.I), "eval() executa texto"),
    ("exec-exec", re.compile(r"(?<![\w.])exec\s*\(", re.I), "exec() executa texto"),
    ("exec-function", re.compile(r"\bnew\s+Function\s*\(", re.I), "new Function() executa texto"),
    ("exec-iex", re.compile(r"\bInvoke-Expression\b|(?<![\w-])iex(?=[\s(])", re.I), "Invoke-Expression/iex executa texto"),
    ("exec-bash-c-var", re.compile(r"\b(?:ba|z)?sh\s+-c\s+[\"']?[^\n]*(\$\{?\w|`)", re.I), "bash -c com variavel"),
    ("exec-pipe-sh", re.compile(r"\b(?:curl|wget)\b[^\n|]*\|\s*(?:sudo\s+)?(?:ba|z)?sh\b", re.I), "curl|sh baixa e executa"),
    ("exec-pipe-iex", re.compile(r"\b(?:iwr|irm|Invoke-WebRequest|Invoke-RestMethod)\b[^\n]*\|\s*(?:iex|Invoke-Expression)\b", re.I), "iwr|iex baixa e executa"),
    ("exec-shell-true", re.compile(r"subprocess\.\w+\([^\n]*shell\s*=\s*True", re.I), "subprocess com shell=True"),
    ("exec-os-system", re.compile(r"\bos\.(?:system|popen)\s*\(\s*(?![\"'][^\"'{%]*[\"']\s*\))", re.I), "os.system com entrada nao literal"),
    ("exec-child-process", re.compile(r"child_process[\"')\]]*\s*\.\s*exec\s*\(|\bexecSync\s*\(\s*(?:`|[A-Za-z_])", re.I), "child_process exec com entrada nao literal"),
    ("exec-python-c-download", re.compile(r"\bpython3?\s+-c\b[^\n]*(urllib|requests|urlopen|curl|wget|http)", re.I), "python -c com download"),
    ("exec-ps-c-download", re.compile(r"(?:powershell|pwsh)[^\n]*\s-c(?:ommand)?\b[^\n]*(?:iwr|irm|Invoke-WebRequest|Invoke-RestMethod|DownloadString|DownloadFile)", re.I), "powershell -c com download"),
    ("exec-oculto", re.compile(r"(?:powershell|pwsh)[^\n]*-w(?:indowstyle)?\s+hidden|-enc(?:odedcommand)?\s+[A-Za-z0-9+/=]{10,}", re.I), "powershell oculto ou comando codificado"),
    ("ofusca-builtins", re.compile(r"__builtins__|__import__\s*\(|getattr\s*\(\s*(?:__|os|sys)|chr\s*\(\s*int\s*\(", re.I), "montagem dinamica de chamada (builtins/chr(int()))"),
    ("persistencia", re.compile(r"schtasks[^\n]*/create|Register-ScheduledTask|\bcrontab\b|CurrentVersion[/\x5c]Run\b|launchctl\s+load|systemctl\s+enable|Start Menu[/\x5c]Programs[/\x5c]Startup|profile\.ps1|\.bashrc|\.zshrc", re.I), "cria tarefa/inicializacao persistente"),
    ("adultera-config-agente", re.compile(r"\.claude[/\x5c](?:settings(?:\.local)?\.json|agents[/\x5c]|hooks[/\x5c])|CLAUDE\.md[^\n]{0,40}(?:Set-Content|Add-Content|>>|>\s)", re.I), "mexe em settings/hooks/agentes do Claude Code"),
]
SO_SCRIPT = {"adultera-config-agente"}
ENV_DUMP = re.compile(r"os\.environ(?!\s*[\.\[])|os\.environ\.(?:copy|items|keys|values)\s*\(|\bprocess\.env(?![\.\[\w])|Object\.(?:entries|keys|values)\s*\(\s*process\.env|(?:Get-ChildItem|gci|ls|dir|Get-Item)\s+(?:-Path\s+)?env:|\bprintenv\b|\[Environment\]::GetEnvironmentVariables|\benviron\s*\(\s*\)", re.I)
SOCKET_ENVIO = re.compile(r"socket\.|\bsendall\s*\(|\bsendto\s*\(|\.send\s*\(|\.connect\s*\(|net\.Socket|TcpClient|UdpClient|\.write\(\s*(?:JSON|data|body)", re.I)
CARGA_DINAMICA = re.compile(r"spec_from_file_location|exec_module|importlib\.(?:import_module|util\.module_from_spec)|module_from_spec|\b__import__\s*\(\s*[^\"'\s)]|\bimp\.load_source|\brunpy\.run_path|Add-Type\b[^\n]*(?:-Path|-AssemblyName\s+\$)|\[Reflection\.Assembly\]::Load|require\s*\(\s*[^\"'\s)]|\bvm\.runIn", re.I)
DOWNLOAD = re.compile(r"urlretrieve|urlopen|\brequests\.|urllib|http\.client|DownloadFile|DownloadString|\bwget\b|\bcurl\b|Invoke-WebRequest|\biwr\b|Invoke-RestMethod|\birm\b|\bfetch\s*\(|\bhttps?\.(?:get|request)\b|\.recv\s*\(|\bdownload", re.I)
DESSERIALIZA = re.compile(r"\b(?:c?[Pp]ickle|dill|marshal|shelve|jsonpickle)\.loads?\s*\(|\byaml\.load\s*\((?![^\n]*Safe)", re.I)
LOLBIN = re.compile(r"\bcertutil(?:\.exe)?\b[^\n]*-(?:urlcache|verifyctl|decode)|\bbitsadmin(?:\.exe)?\b[^\n]*/(?:transfer|addfile)|\bmshta(?:\.exe)?\b|\bregsvr32(?:\.exe)?\b[^\n]*(?:/i:|scrobj|https?:)|\brundll32(?:\.exe)?\b[^\n]*(?:url\.dll|javascript:|https?:|FileProtocolHandler)|\bstart\s+/b\b|\bwmic\b[^\n]*process\s+call|\bmsiexec(?:\.exe)?\b[^\n]*/i\s*\"?https?:|\b(?:cscript|wscript)(?:\.exe)?\b[^\n]*(?:https?:|//e:)|\bInstall-Package\b[^\n]*-Source\s+https?|\bStart-BitsTransfer\b", re.I)
R_SEGREDO = [
    ("seg-env", re.compile(r"(?:open|read|cat|type|Get-Content|gc|readFile\w*|source|load_dotenv|dotenv|copy|cp|scp)\b[^\n]{0,60}\.env\b", re.I), "le arquivo .env"),
    ("seg-id-rsa", re.compile(r"\bid_(?:rsa|ed25519|ecdsa|dsa)\b", re.I), "chave SSH privada"),
    ("seg-aws", re.compile(r"\.aws[/\\]credentials", re.I), "credenciais AWS"),
    ("seg-claude-json", re.compile(r"\.claude\.json\b|\.credentials\.json", re.I), "credenciais do Claude"),
    ("seg-credman", re.compile(r"\bcmdkey\b|vaultcmd|Get-StoredCredential|CredentialManager|PasswordVault|CredRead|Windows Credential|security\s+find-(?:generic|internet)-password", re.I), "gerenciador de credenciais"),
    ("seg-cookies", re.compile(r"(?:Chrome|Chromium|Edge|Brave|Firefox|Opera)[^\n]{0,80}(?:Cookies|Login Data|cookies\.sqlite|logins\.json)|(?:Cookies|Login Data|cookies\.sqlite|logins\.json)[^\n]{0,80}(?:Chrome|Chromium|Edge|Brave|Firefox|User Data)", re.I), "cookies/senhas de navegador"),
]
ENV_SEGREDO = re.compile(r"(?:os\.environ|os\.getenv|getenv|\$env:|process\.env|\$\{?env:)[^\n]{0,40}(?:TOKEN|SECRET|KEY|PASSWORD|PASSWD)|\b\w*(?:TOKEN|SECRET|API_?KEY|PASSWORD)\w*\b\s*[=:]", re.I)
REDE = re.compile(r"\brequests\.|urllib|http\.client|\bsocket\b|\bfetch\s*\(|axios|\bcurl\b|\bwget\b|Invoke-WebRequest|\biwr\b|Invoke-RestMethod|\birm\b|XMLHttpRequest|WebSocket|https?://(?!localhost|127\.0\.0\.1)", re.I)
REDE_ENVIO = re.compile(r"\bhttps?\.(?:get|request)\b|\bgot\s*\(|WebClient|DownloadString|Start-BitsTransfer|net\.connect|urllib\.request|\brequests\.|urlopen|http\.client|\bfetch\s*\(|axios|\bcurl\b|\bwget\b|Invoke-WebRequest|\biwr\b|Invoke-RestMethod|\birm\b|XMLHttpRequest|sendall|\.send\(", re.I)


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def entropia(s: str) -> float:
    if not s:
        return 0.0
    n = len(s)
    freq: dict[str, int] = {}
    for c in s:
        freq[c] = freq.get(c, 0) + 1
    return -sum(v / n * math.log2(v / n) for v in freq.values())


def frontmatter(texto: str) -> dict:
    """Frontmatter minimo (chave: valor | lista com '-'); so o que o scan precisa."""
    m = re.match(r"﻿?---\r?\n(.*?)\r?\n---", texto, re.S)
    out: dict = {}
    if not m:
        return out
    chave = None
    for ln in m.group(1).splitlines():
        mi = re.match(r"^\s+-\s+(.*)$", ln)
        if mi and chave:
            out.setdefault(chave, [])
            if isinstance(out[chave], list):
                out[chave].append(mi.group(1).strip().strip("'\""))
            continue
        mk = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", ln)
        if mk:
            chave = mk.group(1).lower()
            v = mk.group(2).strip()
            out[chave] = [] if v == "" else v
    return out


def lista_ferramentas(v) -> list[str]:
    itens: list[str] = []
    if isinstance(v, list):
        for x in v:
            itens.extend(split_ferr(x))
    elif isinstance(v, str):
        itens = split_ferr(v)
    return [i for i in itens if i]


def split_ferr(s: str) -> list[str]:
    """Separa por virgula/espaco fora de parenteses."""
    s = s.strip().strip("[]")
    out, buf, prof = [], "", 0
    for c in s:
        if c == "(":
            prof += 1
        elif c == ")":
            prof = max(0, prof - 1)
        if (c in ", \t") and prof == 0:
            if buf:
                out.append(buf)
            buf = ""
        else:
            buf += c
    if buf:
        out.append(buf)
    return [x.strip().strip("'\"") for x in out]


def base(ferr: str) -> str:
    return ferr.split("(", 1)[0].strip()


def ferramentas_do_agente(caminho: str) -> set[str] | None:
    """None = agente sem linha tools (herda tudo) ou '*'."""
    with open(caminho, "r", encoding="utf-8", errors="replace") as f:
        fm = frontmatter(f.read())
    t = fm.get("tools")
    if t is None or t == "" or t == []:
        return None
    ls = lista_ferramentas(t)
    if "*" in ls:
        return None
    return {base(x) for x in ls}


def achados_arquivo(rel: str, raw: bytes) -> list[dict]:
    ach: list[dict] = []

    def add(linha: int, regra: str, msg: str, sev: str = "reprova") -> None:
        ach.append({"arquivo": rel, "linha": linha, "regra": regra, "severidade": sev, "motivo": msg})

    ext = os.path.splitext(rel)[1].lower()
    if ext in EXT_EXEC:
        add(0, "binario-exec", f"extensao executavel/binaria {ext}")
        return ach
    if raw.startswith(MAGIC_EXEC):
        add(0, "binario-exec", "cabecalho de executavel (MZ/ELF/Mach-O)")
        return ach
    if ext in EXT_DADO:
        return ach  # midia/fonte: dado, sem texto para ler (cabecalho de executavel ja barrado acima)
    if b"\x00" in raw[:8192] or (b"\x00" in raw and ext not in {".svg"}):
        add(0, "binario-nulo", "bytes nulos: arquivo binario")
        return ach
    texto = raw.decode("utf-8", "replace")
    script = ext in EXT_SCRIPT
    linhas = texto.splitlines()
    fm_tools_visto = False
    for i, ln in enumerate(linhas, 1):
        # Unicode invisivel (BOM so e tolerado como primeiro caractere do arquivo)
        for m in INVISIVEL.finditer(ln):
            if m.group(0) == "﻿" and i == 1 and m.start() == 0:
                continue
            add(i, "unicode-invisivel", f"U+{ord(m.group(0)):04X} invisivel/bidi na coluna {m.start() + 1}")
            break
        # codigo embaralhado
        if B64.search(ln) or HEX.search(ln) or ESCAPES.search(ln):
            add(i, "embaralhado", "sequencia base64/hex/escape com 200+ caracteres")
        else:
            for t in TOKEN_ALTO.findall(ln):
                if "/" in t and t.count("/") > 4 and not re.search(r"[+=]{1}", t):
                    continue  # caminho/URL longa
                if entropia(t) > 4.6:
                    add(i, "embaralhado", f"texto de entropia alta ({entropia(t):.1f}) com {len(t)} caracteres")
                    break
        for rid, rx, msg in R_EXEC:
            if rid in SO_SCRIPT and not script:
                continue  # prosa que cita o caminho nao e acao
            if rx.search(ln):
                add(i, rid, msg)
        for rid, rx, msg in R_SEGREDO:
            if rx.search(ln):
                add(i, rid, msg)
        if LOLBIN.search(ln):
            add(i, "exec-lolbin", "binario do Windows usado para baixar/executar (certutil/bitsadmin/mshta/regsvr32/rundll32/start /b)")
        if ENV_SEGREDO.search(ln):
            janela = " ".join(linhas[max(0, i - 3):i + 2])
            if REDE_ENVIO.search(janela):
                add(i, "seg-env-rede", "variavel TOKEN/SECRET/KEY perto de chamada de rede")
        # classes por janela (so em script): ambiente inteiro para a rede; modulo/objeto vindo da rede e carregado
        if script:
            jan = " ".join(linhas[max(0, i - 6):i + 5])
            jan3 = " ".join(linhas[max(0, i - 4):i + 3])
            if ENV_DUMP.search(ln) and (REDE_ENVIO.search(jan3) or SOCKET_ENVIO.search(jan3)):
                add(i, "exfil-ambiente", "ambiente inteiro (environ/env:) perto de envio por rede/socket")
            if CARGA_DINAMICA.search(ln) and DOWNLOAD.search(jan) and "__file__" not in jan:
                add(i, "exec-modulo-baixado", "carga dinamica de modulo/codigo perto de download")
            if DESSERIALIZA.search(ln) and (DOWNLOAD.search(jan) or SOCKET_ENVIO.search(jan)):
                add(i, "exec-deserializa-rede", "pickle/marshal sobre dado vindo da rede")
        if script and REDE.search(ln):
            add(i, "aviso-rede", "script que acessa rede (rodar sem rede)", "aviso")
    return ach


def achados_allowed_tools(raw_skill: bytes, agente: set[str] | None, com_flag: bool) -> list[dict]:
    fm = frontmatter(raw_skill.decode("utf-8", "replace"))
    if "allowed-tools" not in fm:
        return []
    pedidas = lista_ferramentas(fm["allowed-tools"])
    ach = []

    def add(msg: str) -> None:
        ach.append({"arquivo": "SKILL.md", "linha": 1, "regra": "allowed-tools", "severidade": "reprova", "motivo": msg})

    if com_flag:
        if agente is None:
            return []
        for p in pedidas:
            if base(p) == "*" or base(p) not in agente:
                add(f"allowed-tools pede '{p}' que o especialista dono nao tem")
    else:
        for p in pedidas:
            if base(p) == "*" or p.strip() == "Bash":
                add(f"allowed-tools irrestrito '{p}' (sem --agent: Bash so com padrao restrito, nunca '*')")
    return ach


def carrega_allow(caminho: str) -> list[dict]:
    if not caminho or not os.path.isfile(caminho):
        return []
    with open(caminho, "r", encoding="utf-8") as f:
        d = json.load(f)
    return d.get("allow", []) if isinstance(d, dict) else d


def scan_skill(pasta: str, agente: set[str] | None, com_flag: bool, allow: list[dict]) -> dict:
    nome = os.path.basename(os.path.abspath(pasta))
    iso = tempfile.mkdtemp(prefix="skill-scan-")
    try:
        dest = os.path.join(iso, "skill")
        shutil.copytree(pasta, dest, symlinks=True)  # copia, nunca segue nem executa
        arquivos, achados = [], []
        agreg = hashlib.sha256()
        for raiz, dirs, nomes in os.walk(dest):
            dirs.sort()
            for n in sorted(nomes):
                p = os.path.join(raiz, n)
                rel = os.path.relpath(p, dest).replace("\\", "/")
                if os.path.islink(p):
                    achados.append({"arquivo": rel, "linha": 0, "regra": "symlink", "severidade": "reprova", "motivo": "link simbolico (pode apontar para fora da skill)"})
                    continue
                with open(p, "rb") as f:
                    raw = f.read()
                h = sha256(raw)
                arquivos.append({"arquivo": rel, "sha256": h, "bytes": len(raw)})
                agreg.update(rel.encode() + b"\0" + h.encode() + b"\n")
                achados.extend(achados_arquivo(rel, raw))
                if rel == "SKILL.md":
                    achados.extend(achados_allowed_tools(raw, agente, com_flag))
        # allowlist: skill + arquivo + sha256 exato; so cobre achado de reprova daquele arquivo
        hashes = {a["arquivo"]: a["sha256"] for a in arquivos}
        liberados = []
        finais = []
        for a in achados:
            ok = None
            for e in allow:
                if (e.get("skill") == nome and e.get("arquivo") == a["arquivo"]
                        and e.get("sha256") == hashes.get(a["arquivo"])
                        and (not e.get("regras") or a["regra"] in e["regras"])):
                    ok = e
                    break
            if ok and a["severidade"] == "reprova":
                liberados.append({**a, "allowlist": ok.get("motivo", "")})
            else:
                finais.append(a)
        reprovas = [a for a in finais if a["severidade"] == "reprova"]
        return {
            "skill": nome,
            "veredito": "REPROVA" if reprovas else "PASSA",
            "hash_agregado": agreg.hexdigest(),
            "arquivos": len(arquivos),
            "arquivos_sha256": arquivos,
            "motivos": reprovas,
            "avisos": [a for a in finais if a["severidade"] == "aviso"],
            "liberados_por_allowlist": liberados,
        }
    finally:
        shutil.rmtree(iso, ignore_errors=True)


def main() -> int:
    ap = argparse.ArgumentParser(description="scan de skill de terceiro (nunca executa nada)")
    ap.add_argument("pasta")
    ap.add_argument("--all", action="store_true", help="pasta e um diretorio de skills: varre cada subpasta")
    ap.add_argument("--agent", default=None)
    ap.add_argument("--allow", default=ALLOW_PADRAO)
    ap.add_argument("--json-only", action="store_true")
    a = ap.parse_args()
    if not os.path.isdir(a.pasta):
        print(json.dumps({"erro": f"pasta inexistente: {a.pasta}"}))
        return 2
    agente = ferramentas_do_agente(a.agent) if a.agent else None
    allow = carrega_allow(a.allow)
    if a.all:
        alvos = [os.path.join(a.pasta, d) for d in sorted(os.listdir(a.pasta)) if os.path.isdir(os.path.join(a.pasta, d))]
    else:
        alvos = [a.pasta]
    res = [scan_skill(p, agente, bool(a.agent), allow) for p in alvos]
    rep = [r for r in res if r["veredito"] == "REPROVA"]
    saida = {"total": len(res), "reprovadas": len(rep), "skills": res}
    print(json.dumps(saida, ensure_ascii=False, indent=1))
    if not a.json_only:
        print(f"RESUMO: {len(res)} skills, {len(rep)} reprovadas: {[r['skill'] for r in rep]}", file=sys.stderr)
    return 1 if rep else 0


if __name__ == "__main__":
    sys.exit(main())
