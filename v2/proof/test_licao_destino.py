# -*- coding: utf-8 -*-
"""Provas da TASK-1193: a licao do close grava origem e destino (ficha do Client ou skill), mantem 5 linhas,
arquiva sem apagar, marca errada/velha e conta repeticao. Sandbox em tempdir. Sai 1 se algo falhar."""
from __future__ import annotations

import os
import sys
import tempfile

V2 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(V2, "lib"))
import licao_destino as ld  # noqa: E402
FAILS: list[str] = []


def check(nome: str, cond: bool) -> None:
    print(("PASS " if cond else "FAIL ") + nome)
    if not cond:
        FAILS.append(nome)


sys.path.insert(0, os.path.join(V2, "bin"))
import ficha_nivel1  # noqa: E402,F811
# TASK-1209 (tempo): cada gravar na ficha refaz o indice (powershell, ~1 s). So a prova "refaz o indice" precisa do
# real; as demais provam o texto da ficha. Aqui o refazer e neutro e o real volta antes da prova que o exige.
_orig = ld._refazer_indice
ld._refazer_indice = lambda *a: (True, "")

R = tempfile.mkdtemp(prefix="alia-licdest-")
K = os.path.join(R, "clients", "acme", "squad", "knowledge")
os.makedirs(K)
FICHA = os.path.join(K, "ficha-nivel1.md")
ARQ = os.path.join(K, "licoes-arquivo.md")
with open(FICHA, "w", encoding="utf-8") as fh:
    fh.write("# F\n\n## Linguagem do dominio\n- a\n\n## Vetos\n- b\n\n## Decisoes\n- c\n\n## Últimos erros\n- (sem erros ativos)\n\n## Fim\n- z\n")


def t(i, n=0):
    return {"id": f"TASK-{i}", "client": "acme", "closed_at": f"2026-12-{(n % 28) + 1:02d}T10:00:00"}


def ler(p):
    return open(p, encoding="utf-8").read() if os.path.exists(p) else ""


r = ld.gravar(R, t(1, 0), "nunca confiar em print de pagina inteira", parar="julgar so por print")
f = ler(FICHA)
check("close grava na ficha com origem (TASK, data, parar)", r["destino"] == "ficha" and "- 2026-12-01 TASK-1: nunca confiar em print de pagina inteira | parar de fazer: julgar so por print" in f)
check("placeholder some e secao seguinte preservada", "(sem erros ativos)" not in f and "## Fim\n- z" in f)
for i in range(2, 7):
    ld.gravar(R, t(i, i), f"licao distinta numero {i} sobre coisa {i * 7}")
f = ler(FICHA)
sec = f.split("## Últimos erros")[1].split("## Fim")[0]
check("sexta licao: ficha fica com 5 linhas", sum(1 for l in sec.splitlines() if l.startswith("- ")) == 5)
check("a mais velha foi para o arquivo, nao apagada", "TASK-1:" in ler(ARQ) and "TASK-1:" not in f)
check("ficha continua valida (4 secoes, teto 4000)", ficha_nivel1.problemas_ficha(f) == [])
r = ld.gravar(R, t(7, 7), "Licao DISTINTA numero 6, sobre coisa 42!")
check("licao repetida (texto normalizado) conta 1", r["repeticao"] == 1 and "repeticao: 1" in ler(FICHA))
r = ld.gravar(R, t(8, 8), "x" * 399)
check("teto de 4000 respeitado com licao grande", len(ler(FICHA)) <= 4000 and ficha_nivel1.problemas_ficha(ler(FICHA)) == [])
m = ld.marcar(R, "acme", "TASK-7", "errada")
check("marcar errada tira da ficha e leva ao arquivo com marca", m["ok"] and "TASK-7:" not in ler(FICHA) and "- [errada] 2026-12-08 TASK-7:" in ler(ARQ))
m = ld.marcar(R, "acme", "TASK-1", "velha")
check("marcar velha no que ja esta no arquivo so troca a marca", m["ok"] and "- [velha]" in ler(ARQ) and ler(ARQ).count("TASK-1:") == 1)
check("marcar Task sem licao falha", not ld.marcar(R, "acme", "TASK-99", "errada")["ok"])
r = ld.gravar(R, t(9, 9), "licao de skill", skill="web-clone")
sk = ler(os.path.join(R, ".claude", "skills", "web-clone", "LICOES.md"))
check("--skill cria LICOES.md com origem e nao toca a ficha", r["destino"] == "skill" and "TASK-9 (acme): licao de skill" in sk and "TASK-9" not in ler(FICHA))
check("skill com nome invalido e recusada", ld.gravar(R, t(9), "x", skill="../x")["destino"] == "recusado")
import time  # noqa: E402
_ed = os.path.join(K, "edges.json")
ld._refazer_indice = _orig
if os.path.exists(_ed):
    os.remove(_ed)
r = ld.gravar(R, t(10, 10), "licao que deve refazer o indice do Client")
check("gravar na ficha refaz o indice do Client (edges.json existe e e novo)",
      r.get("indice_refeito") is True and os.path.isfile(_ed) and time.time() - os.path.getmtime(_ed) < 120)
ld._refazer_indice = lambda *a: (True, "")  # NEGATIVO: mutante que nao refaz
os.remove(_ed)
ld.gravar(R, t(11, 11), "outra licao sem refazer indice")
check("NEGATIVO: sem a chamada, o indice nao reaparece (a prova acima pegaria)", not os.path.isfile(_ed))
ld._refazer_indice = _orig
if FAILS:
    print("FALHAS: " + ", ".join(FAILS))
    sys.exit(1)
print("OK test_licao_destino")
