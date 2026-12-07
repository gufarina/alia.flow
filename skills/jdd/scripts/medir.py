#!/usr/bin/env python3
"""medir.py - a nota da skill: roda a auditoria em toda a bateria com gabarito e conta acertos e falsos.

Para cada app da bateria (pasta <app>/ com <app>.gabarito.json ao lado):
  acerto        defeito do gabarito que a skill ACUSA (mesma classe, mesmo arquivo, linha a 1 de distância)
  perdido       defeito que a skill não acusa (diz se ao menos apareceu em A CONFERIR)
  falso         acusação que não bate com defeito nenhum (armadilha que caiu aparece com o nome)
  a conferir    o que a skill pôs em dúvida (não conta como acusação)

Uso: python medir.py [pasta da bateria] [--extra gabarito.json ...] [--json saida.json] [--respostas r.json]
  --respostas: mede outro auditor no lugar da skill ({"app": [{"classe", "arquivo", "linha"}]}).
  --extra: gabarito de app fora da bateria, com o campo "codigo" (pasta do app).
Exit 0 se a meta bate (90% dos defeitos acusados, no máximo 1 falso por app); 1 se não.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import auditar  # noqa: E402

BATERIA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "testes", "bateria")


def bate(item, classe, arquivo, linha):
    if item["classe"] != classe:
        return False
    for loc in item["locais"]:
        a, _, l = loc.rpartition(":")
        if a == arquivo and l.isdigit() and abs(int(l) - linha) <= 1:
            return True
    return False


def medir_app(gab, raiz, respostas=None):
    if respostas is not None:  # acusações de outro auditor (ex.: agente lendo a seco, sem a skill)
        r = {"acusa": [dict(x, locais=[f"{x['arquivo']}:{x['linha']}"], texto="") for x in respostas], "conferir": []}
    else:
        r = auditar.auditar(raiz)
    usados, acertos, perdidos = set(), [], []
    for d in gab["defeitos"]:
        i = next((i for i, x in enumerate(r["acusa"]) if bate(x, d["classe"], d["arquivo"], d["linha"])), None)
        if i is not None:
            usados.add(i)
            acertos.append(d)
        else:
            em_duvida = any(bate(x, d["classe"], d["arquivo"], d["linha"]) or
                            any(loc == f"{d['arquivo']}:{d['linha']}" for loc in x["locais"]) for x in r["conferir"])
            perdidos.append(dict(d, em_conferir=em_duvida))
    falsos = []
    for i, x in enumerate(r["acusa"]):
        if i in usados or any(bate(x, d["classe"], d["arquivo"], d["linha"]) for d in gab["defeitos"]):
            continue  # a mesma causa acusada de novo (REPETIDA pelos dois lados) não é falso
        arm = next((a["descricao"] for a in gab.get("armadilhas", [])
                    if any(loc.rpartition(":")[0] == a["arquivo"] and abs(int(loc.rpartition(":")[2]) - a["linha"]) <= 1
                           for loc in x["locais"])), "")
        falsos.append(dict(x, armadilha=arm))
    return {"app": gab["app"], "defeitos": len(gab["defeitos"]), "acertos": len(acertos), "perdidos": perdidos,
            "falsos": falsos, "conferir": r["conferir"]}


def carregar(bateria, extras):
    itens = []
    for g in sorted(glob.glob(os.path.join(bateria, "*.gabarito.json"))):
        with open(g, encoding="utf-8") as fh:
            gab = json.load(fh)
        itens.append((gab, os.path.join(bateria, gab["app"])))
    for g in extras:
        with open(g, encoding="utf-8") as fh:
            gab = json.load(fh)
        itens.append((gab, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(g)), gab["codigo"]))))
    return itens


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("bateria", nargs="?", default=BATERIA)
    ap.add_argument("--extra", action="append", default=[])
    ap.add_argument("--json", default="")
    ap.add_argument("--respostas", default="")
    a = ap.parse_args(argv)
    outro = None
    if a.respostas:
        with open(a.respostas, encoding="utf-8") as fh:
            outro = json.load(fh)
    res = [medir_app(g, raiz, None if outro is None else outro.get(g["app"], [])) for g, raiz in carregar(a.bateria, a.extra)]
    print("app | defeitos | acertos | falsos | a conferir")
    for r in res:
        print(f"{r['app']} | {r['defeitos']} | {r['acertos']} | {len(r['falsos'])} | {len(r['conferir'])}")
        for p in r["perdidos"]:
            print(f"   perdido: {p['classe']} {p['arquivo']}:{p['linha']}" + (" (está em A CONFERIR)" if p["em_conferir"] else ""))
        for f in r["falsos"]:
            print(f"   falso: {f['classe']} {f['arquivo']}:{f['linha']} {f['texto'][:60]}"
                  + (f" [armadilha: {f['armadilha']}]" if f["armadilha"] else ""))
        for c in r["conferir"][:4]:
            print(f"   a conferir: {c['classe']} {c['arquivo']}:{c['linha']}")
    d = sum(r["defeitos"] for r in res)
    ac = sum(r["acertos"] for r in res)
    fa = sum(len(r["falsos"]) for r in res)
    pior = max((len(r["falsos"]) for r in res), default=0)
    pct = 100 * ac / d if d else 0
    print(f"TOTAL: {ac} de {d} defeitos acusados ({pct:.0f}%), {fa} acusações falsas "
          f"(pior app: {pior}), {sum(len(r['conferir']) for r in res)} a conferir")
    ok = pct >= 90 and pior <= 1
    print("META BATIDA" if ok else "META NÃO BATIDA (90% acusados e no máximo 1 falso por app)")
    if a.json:
        with open(a.json, "w", encoding="utf-8") as fh:
            json.dump({"apps": res, "acertos": ac, "defeitos": d, "falsos": fa}, fh, ensure_ascii=False, indent=1)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
