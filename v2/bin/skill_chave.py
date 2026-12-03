#!/usr/bin/env python3
"""skill_chave.py - chave da escolha automatica de skill (TASK-1201, E14). Sem modelo e sem opcao de forcar.
  amostra   (so LIGADA) sorteia 10 de cada 50 skill_sombra p/ revisao; `amostra --registrar ID --certa SKILL|nenhuma`.
  avaliar   le os dados ja gravados e decide LIGADA/DESLIGADA, gravando v2/lib/skill_chave.json.
Liga SO se: >=100 eventos skill_sombra; acerto >=85% com piso IC95 >=75% (validacao cruzada do gabarito E3,
mesmo calculo de skill_escolha_avaliar); skill errada oferecida <=5%; piloto E11 sem tarefa pior.
Desliga sozinha se o acerto cair 5 pontos ou mais contra o ultimo_acerto com que ligou."""
from __future__ import annotations

import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "v2", "lib"))
CHAVE = os.path.join(ROOT, "v2", "lib", "skill_chave.json")
MIN_SOMBRAS, ACERTO, PISO, ERRADA, QUEDA = 100, 0.85, 0.75, 0.05, 0.05


def ler(p: str = CHAVE) -> dict:
    try:
        with open(p, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {"estado": "DESLIGADA"}


def ligada(p: str | None = None) -> bool:
    return ler(p or os.environ.get("ALIA_SKILL_CHAVE") or CHAVE).get("estado") == "LIGADA"


def medir_gabarito() -> dict:
    """Validacao cruzada 2-fold do gabarito E3 (mesmas funcoes do skill_escolha_avaliar)."""
    sys.path.append(os.path.join(ROOT, "v2", "bin"))
    import skill_escolha_avaliar as av
    g = av.gabarito()
    A, B = g[0::2], g[1::2]
    lim, alfa = av.ajustar(A)
    ok, err, n = av.medir(B, lim, alfa)
    l2, a2 = av.ajustar(B)
    ok2, err2, n2 = av.medir(A, l2, a2)
    lo, _ = av.wilson(ok + ok2, n + n2)
    return {"acerto": (ok + ok2) / (n + n2), "piso": lo, "errada": (err + err2) / (n + n2)}


def contar_sombras(ledger_path: str) -> int:
    import ledger
    return sum(1 for e in ledger.read_events(ledger_path) if e.get("event") == "skill_sombra")


BLOCO, POR_BLOCO, MIN_REVISADAS, SEMENTE = 50, 10, 10, 1219


def amostra_path(ledger_path: str) -> str:
    import ledger
    return ledger.sidecar_path(os.path.abspath(ledger_path), "amostra")


def _ler_amostra(p: str) -> list:
    try:
        with open(p, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return []


def _gravar_amostra(p: str, itens: list) -> None:
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(itens, fh, ensure_ascii=False, indent=2)
        fh.write("\n")


def amostra(ledger_path: str, chave_path: str = CHAVE, semente: int = SEMENTE) -> dict:
    """Revisao fora da tarefa: de cada bloco COMPLETO de 50 skill_sombra sorteia 10 (semente fixa por bloco).
    SO com a chave LIGADA. A fila guarda tarefa e skill escolhida, nunca a resposta certa (campo `certa` nasce nulo)."""
    if ler(chave_path).get("estado") != "LIGADA":
        return {"sorteadas": 0, "motivo": "chave DESLIGADA"}
    import random
    import ledger
    ev = [e for e in ledger.read_events(ledger_path) if e.get("event") == "skill_sombra"]
    p = amostra_path(ledger_path)
    fila = _ler_amostra(p)
    feitos = {i["bloco"] for i in fila}
    novas = 0
    for b in range(len(ev) // BLOCO):
        if b in feitos:
            continue
        for k in sorted(random.Random(semente * 1000 + b).sample(range(BLOCO), POR_BLOCO)):
            e = ev[b * BLOCO + k]
            fila.append({"id": f"b{b}-{k}", "bloco": b, "task_id": e.get("task_id"),
                         "tarefa": e.get("tarefa") or e.get("task_id"), "escolhida": e.get("escolhida"), "certa": None})
            novas += 1
    if novas:
        _gravar_amostra(p, fila)
    return {"sorteadas": novas, "fila": len(fila)}


def registrar(ledger_path: str, id_: str, certa: str) -> dict:
    p = amostra_path(ledger_path)
    fila = _ler_amostra(p)
    for i in fila:
        if i["id"] == id_:
            i["certa"] = certa
            _gravar_amostra(p, fila)
            return {"registrado": id_, "certa": certa}
    return {"erro": f"id {id_} nao esta na fila"}


def acerto_amostra(ledger_path: str) -> tuple[float | None, int]:
    rev = [i for i in _ler_amostra(amostra_path(ledger_path)) if i.get("certa") is not None]
    if len(rev) < MIN_REVISADAS:
        return None, len(rev)
    ok = sum(1 for i in rev if (i.get("escolhida") or "nenhuma") == i["certa"])
    return ok / len(rev), len(rev)


def avaliar(ledger_path: str, chave_path: str = CHAVE, medida: dict | None = None) -> dict:
    est = ler(chave_path)
    m = medida or medir_gabarito()
    som = contar_sombras(ledger_path)
    novo = dict(est)
    if est.get("estado") == "LIGADA":
        base = est.get("ultimo_acerto")
        ac_am, _n = acerto_amostra(ledger_path)
        if ac_am is not None:  # acerto real das amostras revisadas vence o do gabarito
            m = {**m, "acerto": ac_am}
        if base is not None and m["acerto"] <= base - QUEDA + 1e-9:
            novo.update(estado="DESLIGADA", motivo=f"acerto caiu de {base:.1%} para {m['acerto']:.1%} (queda >= 5 pontos)")
    else:
        falta = []
        if som < MIN_SOMBRAS:
            falta.append(f"sombras {som}<{MIN_SOMBRAS}")
        if m["acerto"] < ACERTO:
            falta.append(f"acerto {m['acerto']:.1%}<85%")
        if m["piso"] < PISO:
            falta.append(f"piso IC95 {m['piso']:.1%}<75%")
        if m["errada"] > ERRADA:
            falta.append(f"errada oferecida {m['errada']:.1%}>5%")
        if est.get("piloto_e11") != "aprovou":
            falta.append("piloto E11 nao aprovou")
        if falta:
            novo.update(estado="DESLIGADA", motivo="; ".join(falta))
        else:
            novo.update(estado="LIGADA", motivo="todos os criterios batem", ultimo_acerto=round(m["acerto"], 4))
    if novo != est:
        novo["data"] = time.strftime("%Y-%m-%d")
        with open(chave_path, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(novo, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
    return {"estado": novo["estado"], "motivo": novo.get("motivo"), "sombras": som, **{k: round(v, 4) for k, v in m.items()}}


def main(argv: list[str]) -> int:
    if argv[:1] not in (["avaliar"], ["amostra"]):
        print(__doc__)
        return 2
    import paths
    if argv[0] == "amostra":
        if argv[1:2] == ["--registrar"] and len(argv) == 5 and argv[3] == "--certa":
            r = registrar(paths.ledger_path(), argv[2], argv[4])
        else:
            r = amostra(paths.ledger_path())
        print(json.dumps(r, ensure_ascii=False))
        return 0
    print(json.dumps(avaliar(paths.ledger_path()), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
