"""skill_escolha.py - escolhedor deterministico de skill (TASK-1197, E10). Sem modelo, so stdlib.

escolher(texto) -> {"skill": nome|None, "score": float, "top3": [[nome, score], ...]}
Indice: TF-IDF (tf sublinear, cosseno) sobre description + frases `deve` de cada skill ATIVA ou SOMBRA no
`skills.lock.json`. Penaliza a semelhanca com as frases `nao_deve`. Abaixo do limiar devolve None ("nenhuma").
Contexto: `linha(skill)` e o MAXIMO que entra no prompt (nome + 1 linha); custo = chars/4, teto 1200 tokens.
"""
from __future__ import annotations

import json
import math
import os
import re
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ESTADOS = ("ativa", "sombra")
# Caminhos padrao da instalacao; ALIA_SKILLS_LOCK / ALIA_SKILLS_DIR trocam (provas montam o proprio cenario).
LOCK_PADRAO = os.path.join(ROOT, "v2", "lib", "skills.lock.json")
PASTA_PADRAO = os.path.join(ROOT, ".claude", "skills")
TETO_TOKENS = 1200
# Ajustados SO na metade A do gabarito (ver v2/bin/skill_escolha_avaliar.py); a metade B nunca os viu.
LIMIAR = 0.22
ALFA = 0.0

_STOP = set("""a o as os um uma uns umas de do da dos das em no na nos nas por para com sem sobre entre ate e ou que se
ao aos como mais menos mas ja so ser sao foi era esta estao tem ter tudo todo toda todos todas isso isto esse essa
este desta deste nele nela seu sua seus suas quando onde qual quais pelo pela pelos pelas the of and to use usa
usar quando pedir pede peca pedido faz fazer faca skill the in for""".split())


def _tok(t: str) -> list[str]:
    t = unicodedata.normalize("NFKD", str(t).lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return [w[:6] for w in re.findall(r"[a-z0-9]{3,}", t) if w not in _STOP]


def _desc(skill_md: str) -> str:
    m = re.search(r"^description:\s*(.+?)(?=^\w[\w-]*:|\Z|^---)", skill_md, re.S | re.M)
    return re.sub(r"\s+", " ", m.group(1)).strip().strip("\"'>|") if m else ""


def _carrega(lock: str, pasta: str) -> dict:
    try:
        itens = json.load(open(lock, encoding="utf-8-sig")).get("skills", [])
    except (OSError, ValueError):
        return {}
    docs = {}
    for it in itens:
        nome = it.get("nome")
        if not nome or it.get("estado") not in ESTADOS:
            continue
        try:
            desc = _desc(open(os.path.join(pasta, nome, "SKILL.md"), encoding="utf-8-sig").read())
            g = json.load(open(os.path.join(pasta, nome, "gatilho.json"), encoding="utf-8-sig"))
        except (OSError, ValueError):
            continue
        deve, nao = [str(x) for x in g.get("deve", [])], [str(x) for x in g.get("nao_deve", [])]
        docs[nome] = {"desc": desc, "pos": _tok(" ".join([desc, nome.replace("-", " ")] + deve)),
                      "neg": [_tok(x) for x in nao]}
    return docs


def _vec(tokens: list[str], idf: dict) -> dict:
    tf: dict = {}
    for w in tokens:
        tf[w] = tf.get(w, 0) + 1
    v = {w: (1 + math.log(c)) * idf.get(w, 0.0) for w, c in tf.items()}
    n = math.sqrt(sum(x * x for x in v.values())) or 1.0
    return {w: x / n for w, x in v.items()}


def _cos(a: dict, b: dict) -> float:
    if len(a) > len(b):
        a, b = b, a
    return sum(x * b.get(w, 0.0) for w, x in a.items())


_CACHE: dict = {}


def _indice(lock: str, pasta: str) -> dict:
    k = (lock, pasta)
    if k not in _CACHE:
        docs = _carrega(lock, pasta)
        n = max(len(docs), 1)
        df: dict = {}
        for d in docs.values():
            for w in set(d["pos"]):
                df[w] = df.get(w, 0) + 1
        idf = {w: math.log(1 + n / c) for w, c in df.items()}
        _CACHE[k] = {"idf": idf, "docs": {nm: {"desc": d["desc"], "pos": _vec(d["pos"], idf),
                                              "neg": [_vec(x, idf) for x in d["neg"]]} for nm, d in docs.items()}}
    return _CACHE[k]


def pontuar(texto: str, lock: str | None = None, pasta: str | None = None, alfa: float = ALFA) -> list[tuple[str, float]]:
    ix = _indice(lock or os.environ.get("ALIA_SKILLS_LOCK") or LOCK_PADRAO,
                 pasta or os.environ.get("ALIA_SKILLS_DIR") or PASTA_PADRAO)
    q = _vec(_tok(texto), ix["idf"])
    out = []
    for nm, d in ix["docs"].items():
        neg = max([_cos(q, n) for n in d["neg"]] or [0.0])
        out.append((nm, _cos(q, d["pos"]) - alfa * neg))
    return sorted(out, key=lambda x: -x[1])


def escolher(texto: str, lock: str | None = None, pasta: str | None = None,
             limiar: float = LIMIAR, alfa: float = ALFA) -> dict:
    r = pontuar(texto, lock, pasta, alfa)
    top3 = [[n, round(s, 4)] for n, s in r[:3]]
    if not r or r[0][1] < limiar:
        return {"skill": None, "score": round(r[0][1], 4) if r else 0.0, "top3": top3}
    return {"skill": r[0][0], "score": round(r[0][1], 4), "top3": top3}


def linha(skill: str, lock: str | None = None, pasta: str | None = None) -> str:
    """O unico texto que pode entrar no contexto: nome + 1 linha (primeira frase da description, <= 160 chars)."""
    ix = _indice(lock or os.environ.get("ALIA_SKILLS_LOCK") or LOCK_PADRAO,
                 pasta or os.environ.get("ALIA_SKILLS_DIR") or PASTA_PADRAO)
    d = (ix["docs"].get(skill) or {}).get("desc", "")
    return f"{skill}: {re.split(r'(?<=[.!?]) ', d)[0][:160]}"


def custo_tokens(texto: str) -> int:
    return math.ceil(len(texto) / 4)
