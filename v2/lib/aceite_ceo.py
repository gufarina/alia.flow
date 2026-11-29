# -*- coding: utf-8 -*-
"""aceite_ceo.py - prova de que o CEO escreveu o aceite (TASK-1144 E6, L100; N1 e N2 do warden-revisao).

Duas pecas, so biblioteca padrao:
1. achar_citacao / verificar: a citacao precisa aparecer LITERALMENTE (espacos e quebras normalizados) numa
   mensagem que o OPERADOR digitou no transcript da sessao (~/.claude/projects/*/<session>.jsonl). Nao contam:
   tool_result, isMeta, nem o que estiver dentro de <cross-session-message, <agent-message, <task-notification,
   <system-reminder ou <command- (outra sessao ou o proprio sistema falando).
2. negar_escrita: guarda do despachante. aceites-ceo.json e os dois .maturidade-*.json so se escrevem pela porta
   unica (prontidao.py --registrar-aceite) ou pelo medidor; Edit/Write/Bash que os toque e negado.
"""
from __future__ import annotations

import glob
import hashlib
import json
import os
import re

SESSION_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,127}$")
SHA_RE = re.compile(r"^[0-9a-f]{64}$")
_TAGS = r"(?:cross-session-message|agent-message|task-notification|system-reminder|command-[a-z-]+)"
_FECHADO = re.compile(r"<(" + _TAGS + r")\b[^>]*>.*?</\1>", re.S | re.I)
_ABERTO = re.compile(r"<" + _TAGS + r"\b[^>]*>.*\Z", re.S | re.I)
PROTEGIDOS = ("aceites-ceo", ".maturidade-base", ".maturidade-medida")
PROTEGIDOS_CAMINHO = ("docs/aceites-ceo.json", "docs/.maturidade-base.json", "docs/.maturidade-medida.json")


def _norm(t: str) -> str:
    return " ".join(str(t).split())


def _projetos_dir() -> str:
    # a variavel so vale em modo de prova (ALIA_MODO_PROVA=1, posto pelas fixtures): em uso real um transcript
    # forjado em outra pasta nao pode redirecionar a conferencia
    if os.environ.get("ALIA_MODO_PROVA") == "1" and os.environ.get("ALIA_TRANSCRIPTS_DIR"):
        return os.environ["ALIA_TRANSCRIPTS_DIR"]
    return os.path.join(os.path.expanduser("~"), ".claude", "projects")


def transcript_da_sessao(session: str, base: str | None = None) -> str | None:
    if not isinstance(session, str) or not SESSION_RE.match(session):
        return None
    base = base or _projetos_dir()
    achados = glob.glob(os.path.join(glob.escape(base), "*", session + ".jsonl"))
    return achados[0] if achados else None


def _texto_do_operador(d: dict) -> str | None:
    """Texto que o operador digitou nesta entrada, ou None (tool_result, meta, nao-user)."""
    if not isinstance(d, dict) or d.get("type") != "user" or d.get("isMeta"):
        return None
    msg = d.get("message")
    c = msg.get("content") if isinstance(msg, dict) else None
    if isinstance(c, str):
        texto = c
    elif isinstance(c, list):
        texto = "\n".join(b.get("text", "") for b in c
                          if isinstance(b, dict) and b.get("type") == "text" and isinstance(b.get("text"), str))
    else:
        return None
    return _ABERTO.sub("", _FECHADO.sub("", texto))


def achar_citacao(path: str, citacao: str) -> list[str]:
    """sha256 de cada linha do transcript em que a citacao aparece numa mensagem digitada (lista vazia: nao)."""
    alvo = _norm(citacao)
    if not alvo:
        return []
    out = []
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        for linha in fh:
            linha = linha.rstrip("\r\n")
            try:
                t = _texto_do_operador(json.loads(linha))
            except ValueError:
                continue
            if t is not None and alvo in _norm(t):
                out.append(hashlib.sha256(linha.encode("utf-8")).hexdigest())
    return out


def evento_registrado(sha: str, ledger_path: str | None = None) -> bool:
    """True se o ledger tem o evento `aceite_registrado` com este sha (gravado pela porta unica)."""
    if ledger_path is None:
        import paths
        ledger_path = paths.ledger_path()
    try:
        with open(ledger_path, "r", encoding="utf-8", errors="replace") as fh:
            for linha in fh:
                if sha in linha and "aceite_registrado" in linha:
                    try:
                        e = json.loads(linha)
                    except ValueError:
                        continue
                    if e.get("event") == "aceite_registrado" and e.get("sha256") == sha:
                        return True
    except OSError:
        return False
    return False


def verificar(a: dict, base: str | None = None, ledger_path: str | None = None) -> str:
    """'ok' (conferido no transcript agora), 'escrita' (transcript sumiu: vale SO se o ledger tem o evento
    `aceite_registrado` com o mesmo sha, gravado pela porta unica) ou 'invalido'. Transcript apagado e aceitavel
    porque o host apaga transcripts antigos; session + 64 hex sem transcript e sem o evento nao provam nada."""
    sess, sha = a.get("session"), a.get("sha256")
    if not isinstance(sess, str) or not SESSION_RE.match(sess) or not isinstance(sha, str) or not SHA_RE.match(sha):
        return "invalido"
    p = transcript_da_sessao(sess, base)
    if p is None:
        return "escrita" if evento_registrado(sha, ledger_path) else "invalido"
    try:
        return "ok" if sha in achar_citacao(p, str(a.get("citacao", ""))) else "invalido"
    except OSError:
        return "escrita" if evento_registrado(sha, ledger_path) else "invalido"


# ---------------------------------------------------------------- guarda do despachante
def _barra(p: str) -> str:
    return str(p).replace("\\", "/").lower()


def _sem_aspas(cmd: str) -> tuple[str, list[str]]:
    dentro = []

    def troca(m):
        dentro.append(m.group(0)[1:-1])
        return "Q"
    return re.sub(r"\"[^\"]*\"|'[^']*'", troca, cmd), dentro


_PORTA = re.compile(r"^\s*python3?(?:\.exe)?(?:\s+-[a-zA-Z])*\s+[\w./:\\~-]*prontidao\.py(?:\s+[\w./:\\=~-]+)+\s*$", re.I)
_LEITOR = re.compile(r"^\s*(?:cat|type|get-content|gc|head|tail)\b[\s\w./:\\~=Q-]*$", re.I)
_PYC = re.compile(r"^\s*python3?(?:\.exe)?(?:\s+-s)?\s+-c\s+Q\s*$", re.I)
_PY_PROIBIDO = re.compile(r"write|dump|\bos\.|subprocess|shutil|exec|eval|__import__|remove|replace|rename|"
                          r"unlink|open\([^)]*,|\bsystem|popen|pathlib|\.touch|\.mkdir", re.I)


def _comando_permitido(cmd: str) -> bool:
    if "`" in cmd or "$(" in cmd or "\n" in cmd.strip():
        return False
    sem, dentro = _sem_aspas(cmd)
    if _PORTA.match(sem) and "--registrar-aceite" in sem:
        return True
    if _LEITOR.match(sem):
        return True
    if _PYC.match(sem) and len(dentro) == 1 and "json.load" in dentro[0] and not _PY_PROIBIDO.search(dentro[0]):
        return True
    return False


_TRANSCRIPT_RE = re.compile(r"\.claude/projects/[^/]+/[^/]+\.jsonl", re.I)
MSG_TRANSCRIPT = ("guard: transcripts (.claude/projects/*/*.jsonl) nao se escrevem por ferramenta nem por comando - "
                  "e a prova do que o CEO disse (L100)")


def negar_escrita(tool_name: str, tool_input: dict) -> str | None:
    """Motivo de negacao (str) ou None. Chamada pelo PreToolUse antes de qualquer outra regra."""
    ti = tool_input or {}
    if tool_name in ("Write", "Edit", "MultiEdit", "NotebookEdit"):
        p = _barra(ti.get("file_path") or ti.get("notebook_path") or "")
        if _TRANSCRIPT_RE.search(p):
            return MSG_TRANSCRIPT
        if any(p.endswith(s) for s in PROTEGIDOS_CAMINHO):
            return ("guard: aceites-ceo.json e .maturidade-*.json nao se escrevem por ferramenta - aceite so pela "
                    "porta unica (prontidao.py --registrar-aceite, com citacao conferida no transcript); "
                    "as medidas so o medidor grava (L100)")
        return None
    if tool_name in ("Bash", "PowerShell"):
        cmd = str(ti.get("command") or "")
        if _TRANSCRIPT_RE.search(_barra(cmd)) and not _LEITOR.match(_sem_aspas(cmd)[0]):
            return MSG_TRANSCRIPT
        if any(n in cmd.lower() for n in PROTEGIDOS) and not _comando_permitido(cmd):
            return ("guard: comando cita aceites-ceo/.maturidade-* e nao e a porta unica nem leitura obvia - "
                    "negado (L100). Aceite so via: python v2/bin/prontidao.py --client <id> --registrar-aceite ...")
    return None
