"""licao_repetida.py - E18: causa repetida 2+ vezes no mesmo Client (meta zero). Stdlib, so leitura.
Fonte: state.json tasks[] com `licao` ou `root_cause` (+ <ledger>.licoes.json). Causa = root_cause se houver, senao licao.
"Parecida" (mecanico): mesmo Client; texto sem acento/minusculo, tokens [a-z0-9]{4,} sem stopwords;
Jaccard dos conjuntos >= --limiar (padrao 0.5); agrupamento por componente conexo. Saida traz tambem a variante `texto_identico_colapsado` (textos de mesmo conjunto de tokens contam 1: separa
recorrencia real de licao copiada entre fatias da mesma Task)."""
from __future__ import annotations
import argparse, collections, json, os, re, sys, unicodedata

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import paths  # noqa: E402

STOP = set("para como mais menos sobre entre desde quando onde qual quais ainda todo toda todos todas sempre nunca dever deve fazer feito sendo apenas tambem porque pelo pela pelos pelas esta este essa esse isso isto contra depois antes cada outro outra vale serve vira fica ficou".split())


def toks(t):
    t = unicodedata.normalize("NFD", t.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return {w for w in re.findall(r"[a-z0-9]{4,}", t) if w not in STOP}


def grupos(itens, lim):
    pai = list(range(len(itens)))
    def f(i):
        while pai[i] != i:
            pai[i] = pai[pai[i]]; i = pai[i]
        return i
    for i in range(len(itens)):
        for j in range(i + 1, len(itens)):
            a, b = itens[i]["t"], itens[j]["t"]
            if a and b and len(a & b) / len(a | b) >= lim:
                pai[f(i)] = f(j)
    g = collections.defaultdict(list)
    for i in range(len(itens)):
        g[f(i)].append(itens[i])
    return [v for v in g.values() if len(v) >= 2]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=paths.studio_root())
    ap.add_argument("--corte", default="2026-12-01T20:24:31Z", help="E6 (TASK-1193 closed_at)")
    ap.add_argument("--limiar", type=float, default=0.5)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    s = json.load(open(os.path.join(a.root, "state.json"), encoding="utf-8"))
    it = []
    for t in s["tasks"]:
        txt = t.get("root_cause") or t.get("licao")
        if txt:
            it.append({"id": t["id"], "client": t["client"], "quando": t.get("closed_at") or t.get("created") or "", "txt": txt, "t": toks(txt)})
    out = {"comando": "python v2/bin/licao_repetida.py", "limiar_jaccard": a.limiar, "corte_E6": a.corte, "licoes_total": len(it)}
    for nome, sel in (("antes_E6", lambda x: x["quando"] < a.corte), ("desde_E6", lambda x: x["quando"] >= a.corte)):
        sub = [x for x in it if sel(x)]
        porc = collections.defaultdict(list)
        for x in sub:
            porc[x["client"]].append(x)
        res = {}
        for c, v in porc.items():
            gs = grupos(v, a.limiar)
            if gs:
                res[c] = [{"n": len(g), "tasks": [x["id"] for x in g], "exemplo": g[0]["txt"][:90]} for g in gs]
        # variante: texto identico (mesma causa copiada) colapsado para 1
        pc2 = {}
        for c, v in porc.items():
            u = {}
            for x in v:
                u.setdefault(" ".join(sorted(x["t"])), x)
            gs = grupos(list(u.values()), a.limiar)
            if gs:
                pc2[c] = len(gs)
        out[nome] = {"licoes": len(sub), "clients_com_licao": len(porc), "causas_repetidas_2plus": sum(len(v) for v in res.values()),
                     "causas_repetidas_2plus_texto_identico_colapsado": sum(pc2.values()),
                     "por_client": {c: len(v) for c, v in res.items()}, "grupos": res}
    if a.json:
        print(json.dumps(out, ensure_ascii=False, indent=1)); return
    for k in ("antes_E6", "desde_E6"):
        o = out[k]; print(k, {x: o[x] for x in ("licoes", "clients_com_licao", "causas_repetidas_2plus", "causas_repetidas_2plus_texto_identico_colapsado", "por_client")})


if __name__ == "__main__":
    main()
