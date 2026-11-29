#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""prontidao.py (CLI, medidor em lib/maturidade.py) - prontidao do produto por Client (TASK-1144, E2).

Uso:
  python prontidao.py --client <id> [--check] [--json] [--studio-root <dir>]
  python prontidao.py --client <id> --registrar-aceite --tipo <t> --alvo <a> --motivo "<m>" --citacao "<texto do CEO>" --session <id>

Sem --check: roda as provas do registro, grava clients/<id>/docs/.maturidade-medida.json e imprime.
Com --check: nao roda prova; valida registro e catraca e le a medicao gravada.
Com --pos-deploy: compara a ultima implantacao de Production (API GET, token VERCEL_TOKEN_RO do cofre) com
o ledger; 1 PRODUCAO SEM PORTAO, 3 sem token/resposta.
Exit: 0 tudo no nivel exigido e medicao de ate 7 dias (ou SEM_CODIGO); 1 bloqueio aberto;
2 medicao ausente/velha, registro invalido ou mudanca de bloqueio sem aceite; 3 prova inexecutavel.
So biblioteca padrao.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(V2, "lib"))
import maturidade  # noqa: E402
import paths as _paths  # noqa: E402


def main() -> int:
    p = argparse.ArgumentParser(prog="prontidao.py")
    p.add_argument("--client", required=True)
    p.add_argument("--check", action="store_true", help="le a medicao gravada, sem rodar prova")
    p.add_argument("--json", action="store_true")
    p.add_argument("--pos-deploy", action="store_true", help="E8: ultima producao do provedor x ledger (GET so leitura)")
    p.add_argument("--studio-root", default=None, help="raiz do studio (default: sobe do cwd/CLAUDE_PROJECT_DIR)")
    p.add_argument("--claims", action="store_true", help="L101: features LANCADO em CLAIMS.md que o mapa nao sustenta (exit 1)")
    p.add_argument("--registrar-aceite", action="store_true", help="L100: porta unica de aceite do CEO")
    for k in ("tipo", "alvo", "motivo", "citacao", "session"):
        p.add_argument("--" + k)
    a = p.parse_args()
    root = a.studio_root or _paths.studio_root()
    if a.registrar_aceite:
        ok, msg = maturidade.registrar_aceite(root, a.client, a.tipo, a.alvo, a.motivo, a.citacao, a.session)
        print(("OK " if ok else "RECUSADO ") + msg)
        return 0 if ok else 2
    if a.claims:
        import claims_prontidao
        if not os.path.isfile(os.path.join(root, "clients", a.client, "docs", "CLAIMS.md")):
            print(f"SEM CLAIMS {a.client}: docs/CLAIMS.md ausente, nada a conferir (isto nao e OK)")
            return 0
        fora = claims_prontidao.features_lancadas_sem_mapa(root, a.client)
        for f, m in fora:
            print(f"[LANCADO SEM MAPA] {a.client}: {f}: {m}")
        if not fora:
            print(f"OK {a.client}: claims LANCADO sustentados pelo mapa")
        return 1 if fora else 0
    r = (maturidade.pos_deploy(root, a.client) if a.pos_deploy
         else maturidade.avaliar_client(root, a.client, check=a.check))
    if a.json:
        sys.stdout.write(json.dumps({"exit": r["exit"], "veredito": r["veredito"], "resultado": r["resultado"]},
                                    ensure_ascii=False) + "\n")
    else:
        print(r["linha"])
    return r["exit"]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
