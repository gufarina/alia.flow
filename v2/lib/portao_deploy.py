#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""portao_deploy.py - portao de deploy de Production (TASK-1144, E3 e E8; desenho em
artifacts/prontidao-2026-11-28/lattice-mecanismo.md, secoes 2.7 e 3.5).

E3 (pre): comando de deploy de Production so passa se toda parte `exposta` do Client (descoberto pelo
codePath do cwd) estiver em nivel >= `publicar_exige`, pela ultima medicao (maturidade --check). Parte nova
com exposta=false nao bloqueia (ovo e galinha da 2.7). Registra deploy_aprovado / deploy_negado no ledger.
E8 (pos): maturidade.pos_deploy compara a ultima implantacao de Production do provedor com o ledger.
Ligado pelo despachante v2/hooks/dispatch.py (PreToolUse e PostToolUse de Bash). So biblioteca padrao.
"""
from __future__ import annotations

import glob
import os
import re
from datetime import date

import frescor as _fr
import ledger

VALOR_FLAGS = {"--token", "-t", "--scope", "-S", "--cwd", "--target", "--local-config", "-A", "--archive",
               "--project", "--org", "--env", "-e", "--build-env", "-b", "--meta", "-m", "--region", "--regions"}
LANCADORES = {"npx", "pnpx", "bunx", "pnpm", "yarn", "npm", "dlx", "exec", "-y", "--yes"}
SEGREDO_LONGO = re.compile(r"\b[A-Za-z0-9_\-]{32,}\b")


def _clausulas(command: str) -> list[str]:
    return [c.strip() for c in re.split(r"&&|\|\||;|\||\r?\n", command or "") if c.strip()]


def _toks(clausula: str) -> list[str]:
    return [t.strip("\"'") for t in re.findall(r"\"[^\"]*\"|'[^']*'|\S+", clausula)]


def _base(tok: str) -> str:
    b = os.path.basename(tok.replace("\\", "/")).lower()
    b = re.sub(r"\.(cmd|exe|ps1|bat)$", "", b)
    return re.sub(r"@[^/@]*$", "", b)  # vercel@latest, vercel@39.1.0 -> vercel


ATRIB = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
TOKEN_ATRIB = re.compile(r"^([A-Za-z0-9_]*TOKEN[A-Za-z0-9_]*)=", re.I)


def _sem_prefixo(toks: list[str]) -> list[str]:
    """Tira VAR=valor e `env` (com os VAR=valor e flags dele) do comeco da clausula."""
    i = 0
    while i < len(toks):
        if ATRIB.match(toks[i]):
            i += 1
        elif _base(toks[i]) == "env":
            i += 1
            while i < len(toks) and (ATRIB.match(toks[i]) or toks[i].startswith("-")):
                i += 1
        else:
            break
    return toks[i:]


def _vercel_prod(toks: list[str]) -> bool:
    """tokens a partir do `vercel`: True se e deploy de Production (ou promote; redeploy fora de preview)."""
    pos, flags, i = [], {}, 0
    while i < len(toks):
        t = toks[i]
        if t.startswith("-"):
            k, eq, v = t.partition("=")
            if eq:
                flags[k] = v
            elif k in VALOR_FLAGS and i + 1 < len(toks):
                flags[k] = toks[i + 1]
                i += 1
            else:
                flags[k] = ""
        else:
            pos.append(t)
        i += 1
    sub = pos[0] if pos else None
    alvo = flags.get("--target", "").lower()
    if sub == "promote":
        return True
    if sub == "redeploy":
        return alvo != "preview"
    if sub in (None, "deploy"):
        return "--prod" in flags or "--production" in flags or alvo == "production"
    return False


def _gcloud_prod(toks: list[str]) -> bool:
    pos = [t for t in toks if not t.startswith("-")]
    return pos[:2] == ["run", "deploy"] or pos[:3] == ["run", "services", "update-traffic"]


def eh_deploy_prod(command: str) -> bool:
    # imports pesados (maturidade, claims) so depois de reconhecer deploy: ver avaliar_pre
    for cl in _clausulas(command):
        toks = _sem_prefixo(_toks(cl))
        for i, t in enumerate(toks[:6]):
            b = _base(t)
            if b == "vercel" and all(_base(x) in LANCADORES for x in toks[:i]):
                return _vercel_prod(toks[i + 1:])
            if b == "gcloud" and i == 0:
                return _gcloud_prod(toks[1:])
    return False


def normalizar(command: str) -> str:
    """Comando para o ledger: sem valor de -t/--token (separado ou com =), sem *TOKEN*=valor, sem sequencia longa."""
    toks, out, i = _toks(command.replace(chr(10), " ")), [], 0
    while i < len(toks):
        t = toks[i]
        if t in ("--token", "-t") and i + 1 < len(toks):
            out += [t, "***"]
            i += 2
            continue
        m = TOKEN_ATRIB.match(t)
        if t.startswith("--token=") or t.startswith("-t="):
            out.append(t.split("=", 1)[0] + "=***")
        elif m:
            out.append(m.group(1) + "=***")
        else:
            out.append(SEGREDO_LONGO.sub("***", t))
        i += 1
    return " ".join(out)[:300]


def _norm(p: str) -> str:
    return os.path.normcase(os.path.normpath(p.replace("\\", "/")))


def _dir_efetivo(command: str, cwd: str) -> str:
    """cwd, ajustado por `cd <dir>` em clausula ANTERIOR a do deploy (o ultimo cd vence)."""
    atual = cwd or os.getcwd()
    for cl in _clausulas(command):
        toks = _toks(cl)
        if toks and toks[0] == "cd" and len(toks) > 1:
            alvo = toks[-1]
            atual = alvo if os.path.isabs(alvo) or re.match(r"^[A-Za-z]:", alvo) else os.path.join(atual, alvo)
        elif toks and eh_deploy_prod(cl):
            break
    return atual


def client_do_dir(root: str, pasta: str) -> str | None:
    """Id do Client cujo codePath contem `pasta` (o mais especifico vence); None se nenhum."""
    melhor, tam = None, -1
    alvo = _norm(os.path.abspath(pasta))
    for md in glob.glob(os.path.join(root, "clients", "*", "client.md")):
        cdir = os.path.dirname(md)
        cp = _fr._codepath(md)
        if not cp:
            continue
        cp = cp if os.path.isabs(cp) else os.path.join(cdir, cp)
        n = _norm(os.path.abspath(cp))
        if (alvo == n or alvo.startswith(n.rstrip("/") + "/")) and len(n) > tam:
            melhor, tam = os.path.basename(cdir), len(n)
    return melhor


def _pior_exposta(root: str, client: str) -> tuple[int, str]:
    """(exit do medidor, pior parte exposta abaixo do publicar_exige ou ''). exit 2: sem medicao valida."""
    import maturidade as _mat  # so depois de eh_deploy_prod verdadeiro (L2 do Lattice)
    r = _mat.avaliar_client(root, client, check=True)
    if r["exit"] == 2:
        return 2, r["linha"]
    if not r["resultado"]:
        return 0, ""
    reg = _mat.validar_registro(root, client, _mat._json(os.path.join(_mat._docs(root, client), _mat.ARQ_REGISTRO)))
    reg_por_id = {p["id"]: p for p in reg}
    abaixo = [(m["nivel"], m["parte"], reg_por_id[m["parte"]]["publicar_exige"])
              for m in r["resultado"]["partes"]
              if m["parte"] in reg_por_id and reg_por_id[m["parte"]]["exposta"]
              and m["nivel"] < reg_por_id[m["parte"]]["publicar_exige"]]
    if not abaixo:
        return 0, ""
    n, parte, exige = min(abaixo)
    return r["exit"] or 1, f"{parte} {n}/{exige}"


def avaliar_pre(root: str, command: str, cwd: str, ledger_path: str) -> str | None:
    """None = passa; texto = motivo da negacao. Fail-closed so depois de reconhecer deploy de Production."""
    try:
        if not eh_deploy_prod(command):
            return None
    except Exception:  # noqa: BLE001 - deteccao falha: nao trava Bash comum
        return None
    try:
        client = client_do_dir(root, _dir_efetivo(command, cwd))
        if client is None:
            return None
        cod, pior = _pior_exposta(root, client)
        negado = cod != 0
        motivo = (pior if cod == 2 else f"parte exposta abaixo do exigido: {pior}")
        if not negado:  # L101: feature LANCADO em CLAIMS.md tem de estar sustentada pelo mapa
            import claims_prontidao as _claims
            fora = _claims.features_lancadas_sem_mapa(root, client)
            if fora:
                negado, motivo = True, f"LANCADO sem mapa: {fora[0][0]} ({fora[0][1]})"
    except Exception as exc:  # noqa: BLE001
        client, negado, motivo = "?", True, f"erro ao medir ({str(exc)[:80]})"
    ledger.append_event(ledger_path, {"event": "deploy_negado" if negado else "deploy_aprovado", "client": client,
                                      "comando": normalizar(command), "data": date.today().isoformat()})
    if negado:
        return (f"portao de deploy: {client} nao pode ir a Production ({motivo}). "
                f"Rode python v2/bin/prontidao.py --client {client}")
    return None


def avaliar_pos(root: str, command: str, cwd: str, ledger_path: str) -> str | None:
    """PostToolUse: linha de aviso se a producao do Client subiu sem portao (ou nao deu para provar)."""
    if not eh_deploy_prod(command):
        return None
    client = client_do_dir(root, _dir_efetivo(command, cwd))
    if client is None:
        return None
    import maturidade as _mat
    r = _mat.pos_deploy(root, client, ledger_path=ledger_path)
    return r["linha"] if r["exit"] != 0 else None
