# -*- coding: utf-8 -*-
"""licao_destino.py - TASK-1193: para onde vai a licao do close. Com --skill: .claude/skills/<nome>/LICOES.md.
Sem: secao '## Ultimos erros' da ficha-nivel1 do Client (ate 5 linhas; a mais velha vai para licoes-arquivo.md,
nunca apagada; teto de 4000 caracteres da ficha). Repeticao = mesmo texto normalizado ja gravado no Client.
So biblioteca padrao.
"""
from __future__ import annotations

import os
import re

MAX_LINHAS = 5
TETO = 4000
VAZIA = "- (sem erros ativos)"
_ACENTO = str.maketrans("áàâãéêíóôõúüçÁÀÂÃÉÊÍÓÔÕÚÜÇ", "aaaaeeiooouucAAAAEEIOOOUUC")


def norm(t: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", t.translate(_ACENTO).lower()).strip()


def _texto_da_linha(l: str) -> str:
    """So o texto da licao: sem marca, sem prefixo de data/TASK, sem sufixos ' | ...'."""
    l = re.sub(r"^-\s*(\[(errada|velha)\]\s*)?", "", l.strip())
    l = l.split(" | ")[0]
    l = re.sub(r"^.*?TASK-\d+\)?:?\s*(\(\d\d/\d\d/\d{4}\)\s*)?", "", l, count=1)
    return l


def _caminhos(raiz: str, client: str) -> tuple[str, str]:
    k = os.path.join(raiz, "clients", client, "squad", "knowledge")
    return os.path.join(k, "ficha-nivel1.md"), os.path.join(k, "licoes-arquivo.md")


def _ler(p: str) -> str:
    try:
        with open(p, "r", encoding="utf-8") as fh:
            return fh.read()
    except OSError:
        return ""


def _escrever(p: str, t: str) -> None:
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(t)


def _anexar(p: str, linhas: list[str]) -> None:
    ant = _ler(p) or "# Licoes arquivadas (nunca apagadas)\n"
    _escrever(p, ant.rstrip("\n") + "\n" + "\n".join(linhas) + "\n")


def _secao(texto: str) -> tuple[list[str], int, int] | None:
    """(linhas da secao Ultimos erros, indice do 1o item, indice depois do ultimo) no texto dividido em linhas."""
    ls = texto.split("\n")
    ini = next((i for i, l in enumerate(ls) if l.startswith("## ") and norm(l[3:]) == "ultimos erros"), None)
    if ini is None:
        return None
    fim = next((i for i in range(ini + 1, len(ls)) if ls[i].startswith("## ")), len(ls))
    return ls, ini, fim


def _repeticoes(raiz: str, client: str, licao: str) -> int:
    ficha, arq = _caminhos(raiz, client)
    alvo = norm(licao)
    n = 0
    for p in (ficha, arq):
        for l in _ler(p).splitlines():
            if l.startswith("- ") and norm(_texto_da_linha(l)) == alvo:
                n += 1
    return n


def _refazer_indice(raiz: str, cli: str) -> tuple[bool, str]:
    """Achado da E13: a ficha mudou, o indice do Client envelheceu. Refaz (kb-index, custo zero). Nunca levanta."""
    try:
        import importlib.util
        sp = importlib.util.spec_from_file_location('frescor_lib', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'frescor.py'))
        frescor = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(frescor)
        k = os.path.join(raiz, "clients", cli, "squad", "knowledge")
        return frescor._refazer_indice(raiz, os.path.join(raiz, "clients", cli), k)
    except Exception as exc:  # noqa: BLE001
        return False, str(exc)[:200]


def gravar(raiz: str, task: dict, licao: str, skill: str = "", parar: str = "") -> dict:
    """Grava a licao do close. Devolve {destino, repeticao, ...}. Nunca levanta por falta de ficha."""
    licao = " ".join((licao or "").split())
    if not licao:
        return {"destino": "nenhum"}
    tid, cli = task.get("id", "?"), task.get("client") or ""
    data = (task.get("closed_at") or "")[:10]
    if skill:
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", skill):
            return {"destino": "recusado", "motivo": "nome de skill invalido"}
        p = os.path.join(raiz, ".claude", "skills", skill, "LICOES.md")
        ant = _ler(p) or f"# Licoes da skill {skill}\n"
        _escrever(p, ant.rstrip("\n") + f"\n- {data} {tid} ({cli}): {licao}\n")
        return {"destino": "skill", "arquivo": p}
    if not cli:
        return {"destino": "nenhum", "motivo": "Task sem Client"}
    ficha, arq = _caminhos(raiz, cli)
    sec = _secao(_ler(ficha))
    if sec is None:
        return {"destino": "ficha_ausente", "arquivo": ficha}
    rep = _repeticoes(raiz, cli, licao)
    linha = f"- {data} {tid}: {licao}" + (f" | parar de fazer: {parar}" if parar else "") + (f" | repeticao: {rep}" if rep else "")
    ls, ini, fim = sec
    itens = [l for l in ls[ini + 1:fim] if l.startswith("- ") and l.strip() != VAZIA]
    itens.append(linha)
    sai: list[str] = []
    while len(itens) > MAX_LINHAS:
        sai.append(itens.pop(0))
    def novo() -> str:
        return "\n".join(ls[:ini + 1] + itens + ([""] if fim < len(ls) else []) + ls[fim:])

    while len(novo()) > TETO and len(itens) > 1:
        sai.append(itens.pop(0))
    texto = novo()
    if sai:
        _anexar(arq, sai)
    _escrever(ficha, texto)
    ok, motivo = _refazer_indice(raiz, cli)
    return {"destino": "ficha", "arquivo": ficha, "repeticao": rep, "arquivadas": len(sai), "chars": len(texto),
            "indice_refeito": ok, **({} if ok else {"indice_motivo": motivo})}


def marcar(raiz: str, client: str, task_id: str, estado: str) -> dict:
    """Marca [errada]/[velha] na linha da Task e a leva da ficha para o arquivo-morto. Nada e apagado."""
    if estado not in ("errada", "velha"):
        return {"ok": False, "error": "estado deve ser errada ou velha"}
    ficha, arq = _caminhos(raiz, client)
    marca = f"[{estado}]"
    pad = re.compile(r"\b" + re.escape(task_id) + r"\b")
    sec = _secao(_ler(ficha))
    if sec is not None:
        ls, ini, fim = sec
        for i in range(ini + 1, fim):
            if ls[i].startswith("- ") and pad.search(ls[i]):
                resto = re.sub(r"^-\s*(\[(errada|velha)\]\s*)?", "", ls[i])
                del ls[i]
                if not any(l.startswith("- ") for l in ls[ini + 1:fim - 1]):
                    ls.insert(ini + 1, VAZIA)
                _escrever(ficha, "\n".join(ls))
                _anexar(arq, [f"- {marca} {resto}"])
                return {"ok": True, "onde": "ficha->arquivo", "linha": resto}
    ar = _ler(arq).split("\n")
    for i, l in enumerate(ar):
        if l.startswith("- ") and pad.search(l):
            ar[i] = "- " + marca + " " + re.sub(r"^-\s*(\[(errada|velha)\]\s*)?", "", l)
            _escrever(arq, "\n".join(ar))
            return {"ok": True, "onde": "arquivo"}
    return {"ok": False, "error": "licao da Task nao encontrada na ficha nem no arquivo", "task": task_id}
