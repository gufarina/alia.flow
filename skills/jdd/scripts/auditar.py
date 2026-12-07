#!/usr/bin/env python3
"""auditar.py - a auditoria no modelo do axe-core: só ACUSA o que tem certeza; o resto vai para A CONFERIR.

Junta o leitor de controles e o mapa de telas e separa:

  ACUSA        SEM AÇÃO (botão, não campo), VAZIO, REPETIDA, SEM TECLADO, ÓRFÃ, VOLTAR PERDE.
               Cada acusação traz arquivo:linha e vira um teste de jornada que falha (provas/).
  A CONFERIR   o que pode ser defeito mas o código sozinho não decide: campo que ninguém lê, SÓ VISUAL,
               NINGUÉM LÊ, NUNCA USADO, não resolvido, fundo clicável que o Esc fecha, trabalho aberto que
               a troca de contexto não descarta (CONTEXTO PRESO), mapa suspeito. Não é acusação.

Uso: python auditar.py <pasta do app> [--json saida.json]
Exit 0 sempre que leu; 3 se não achou controle nem tela.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import controles  # noqa: E402
import mapa_telas  # noqa: E402

RE_VOLTAR = re.compile(r"^\s*(?:voltar|back|←|‹|<)\b|^\s*(?:←|‹)", re.I)
RE_ZERA = re.compile(r"\bset[A-Z]\w*\(\s*(?:''|\"\"|null|undefined|\[\]|\{\})\s*\)|"
                     r"(?<![\w.$])[A-Za-z_]\w*\s*=\s*(?:''|\"\"|null|\[\])\s*(?:;|$|\))")
RE_PRESO = re.compile(r"if\s*\(\s*!\s*(\w*(?:[Aa]tual|[Aa]bert[oa]|[Cc]urrent|[Oo]pen)\w*)\s*\)\s*[\w$.]+\(")


def acusacao(classe, arquivo, linha, texto, locais=()):
    return {"classe": classe, "arquivo": arquivo, "linha": linha, "texto": texto,
            "locais": sorted({f"{arquivo}:{linha}", *locais})}


def elos(c):
    return [x.strip() for x in controles.evidencia(c).split("→")]


def auditar(raiz):
    acusa, conferir = [], []
    lt = controles.Leitor(raiz)
    lt.analisar()
    todo = lt.todo_js + "".join(t for a, t in lt.arquivos.items() if a.endswith(controles.EXTS_MARCA))
    tem_esc = bool(re.search(r"['\"]Escape['\"]|['\"]Esc['\"]|keyCode\s*===?\s*27", todo))
    for c in lt.controles:
        nome = controles.nome_ctl(c)
        campo = c["tag"].lower() in ("input", "textarea", "select")
        if c["classe"] == "SEM AÇÃO":
            (conferir if campo else acusa).append(acusacao(
                "CAMPO NINGUÉM LÊ" if campo else "SEM AÇÃO", c["arquivo"], c["linha"],
                f"{nome}: " + ("ninguém lê o que a pessoa digita" if campo else "ninguém escuta o clique")))
        elif c["classe"] == "VAZIO":
            acusa.append(acusacao("VAZIO", c["arquivo"], c["linha"], f"{nome}: a função do clique não faz nada", elos(c)))
        elif c["classe"] in ("SÓ VISUAL", "NINGUÉM LÊ", "não resolvido"):
            conferir.append(acusacao(c["classe"], c["arquivo"], c["linha"], nome, elos(c)))
        if c.get("sem_teclado") and c["classe"] not in controles.ACUSA | {"barreira", "fecha"}:
            fecha = any(re.search(r"fech|close|hidden|false\)", e["trecho"], re.I) for e in c["efeitos"])
            if tem_esc and fecha:
                conferir.append(acusacao("SEM TECLADO", c["arquivo"], c["linha"], f"{nome}: fundo que fecha; o Esc cobre?"))
            else:
                acusa.append(acusacao("SEM TECLADO", c["arquivo"], c["linha"], f"{nome}: abre com o mouse, o teclado não chega"))
        if RE_VOLTAR.search(c["rotulo"] or "") or re.search(r"voltar|back", c.get("id") or "", re.I):
            zera = [e for e in c["efeitos"] if e["tipo"] in ("estado", "repassa", "navega") and RE_ZERA.search(e["trecho"])]
            if zera and any(e["tipo"] in ("navega", "tela") for e in c["efeitos"]) or (zera and c["classe"] == "navega"):
                acusa.append(acusacao("VOLTAR PERDE", c["arquivo"], c["linha"],
                                      f"{nome}: o voltar apaga o que a pessoa tinha ({zera[0]['trecho'][:50]})",
                                      [f"{e['arquivo']}:{e['linha']}" for e in zera]))
    for r in lt.repetidas():
        lug = r["lugares"]
        acusa.append(acusacao("REPETIDA", lug[-1]["arquivo"], lug[-1]["linha"],
                              f"a escolha '{r['chave']}' é pedida em {len(lug)} lugares",
                              [f"{x['arquivo']}:{x['linha']}" for x in lug]))
    for n, a, l in lt.nunca_usados():
        conferir.append(acusacao("NUNCA USADO", a, l, f"{n}: nenhuma tela monta"))

    # telas órfãs: React pelo mapa; HTML pelas seções que nenhum texto do app cita
    mapa = mapa_telas.extrair(raiz)
    if mapa["telas"]:
        destino = conferir if mapa["confianca"]["nivel"] == "baixa" else acusa
        for tid, t in mapa["telas"].items():
            if not t["entradas"] and not t["inicial"] and not t.get("dinamica") and t["tipo"] != "dialogo":
                destino.append(acusacao("ÓRFÃ", t["arquivo"], t["linha"], f"{tid}: nada no app leva até ela"))
    else:
        telas = [(tid, t) for tid, t in lt.telas().items() if t["tipo"] == "tela"]
        for i, (tid, t) in enumerate(telas):
            txt = lt.arquivos[t["arquivo"]]
            decl = txt.splitlines()[t["linha"] - 1] if t["linha"] - 1 < txt.count("\n") + 1 else ""
            if i == 0 or re.search(r"class=[\"'][^\"']*\b(?:on|active|ativa)\b", decl):
                continue  # a primeira tela (ou a marcada ativa) é a de entrada
            nome = tid.split("-", 1)[-1]
            resto = todo.replace(decl, "", 1)
            if not re.search(r"['\"#/=]" + re.escape(nome) + r"\b|\b" + re.escape(tid) + r"\b", resto):
                acusa.append(acusacao("ÓRFÃ", t["arquivo"], t["linha"], f"{tid}: nenhum botão, link ou código leva até ela"))
    for arq, txt in lt.arquivos.items():
        for m in RE_PRESO.finditer(txt):
            conferir.append(acusacao("CONTEXTO PRESO", arq, controles.linha_de(txt, m.start()),
                                     f"só volta ao início se não há '{m.group(1)}' aberto: trocar de cliente ou contexto "
                                     "pode deixar o trabalho do anterior na tela"))
    return {"raiz": os.path.abspath(raiz), "acusa": acusa, "conferir": conferir,
            "controles": len(lt.controles), "telas": len(mapa["telas"]) or len(lt.telas())}


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("raiz")
    ap.add_argument("--json", default="")
    a = ap.parse_args(argv)
    if not os.path.isdir(a.raiz):
        print(f"ERRO: pasta não existe: {a.raiz}", file=sys.stderr)
        return 2
    r = auditar(a.raiz)
    if not r["controles"] and not r["telas"]:
        print("NADA LIDO: sem controle nem tela web nesta pasta. Faça o inventário à mão (modelos/relatorio.md).")
        return 3
    print(f"AUDITORIA {r['controles']} controles, {r['telas']} telas")
    print(f"ACUSA ({len(r['acusa'])}, certeza do código; cada uma vira teste de jornada que falha):")
    for x in r["acusa"]:
        print(f"  {x['classe']} {x['arquivo']}:{x['linha']} {x['texto']}")
    print(f"A CONFERIR ({len(r['conferir'])}, não é acusação; abra o código ou rode antes de afirmar):")
    for x in r["conferir"][:15]:
        print(f"  {x['classe']} {x['arquivo']}:{x['linha']} {x['texto']}")
    if a.json:
        with open(a.json, "w", encoding="utf-8") as fh:
            json.dump(r, fh, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
