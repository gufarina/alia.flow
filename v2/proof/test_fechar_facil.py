# -*- coding: utf-8 -*-
"""TASK-1273: fechar Task sem descobrir recusa por recusa. Recusa lista TUDO com exemplo; open devolve
proximos_passos; revisor independente tem caminho (gate.py --modelo); macro-* nao e "de outro Client".
Cada prova tem mutante (prova pelo negativo). Uso: python test_fechar_facil.py (sai 1 se algo falhar)."""
from __future__ import annotations

import importlib.util
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.dirname(HERE)
for _d in ("flow", "lib", "bin"):
    sys.path.insert(0, os.path.join(V2, _d))
import espinha  # noqa: E402
import gate  # noqa: E402
import ledger  # noqa: E402
import task as task_cli  # noqa: E402
import task_model  # noqa: E402

FAILS: list[str] = []


def check(nome: str, cond: bool) -> None:
    print(("PASS " if cond else "FAIL ") + nome)
    if not cond:
        FAILS.append(nome)


def todos(mod, fn, *a, **k):
    try:
        fn(*a, **k)
    except mod.TaskError as e:
        return e
    return None


# 1. open: tres problemas de uma vez, com exemplo
brief_ruim = {"client": "x", "project": "p", "objetivo": "o", "paths": ["a"], "consumidor": "c", "destino": "so-eu",
              "exemplo_falha": "f", "type": "qualquer"}
e = todos(task_model, task_model.abrir, brief_ruim, ["acme"], {"acme": ["p"]})
regras = {p.get("regra") for p in (e.extra.get("todos_problemas") or [])} if e else set()
check("open: recusa lista paths-lista, type e client juntos", e is not None and len(e.extra.get("todos_problemas", [])) >= 3)
check("open: destino invalido listado com os validos", e is not None and any(p.get("destinos_validos") for p in e.extra["todos_problemas"]))
check("open: recusa traz exemplo_brief pronto", e is not None and "exemplo_brief" in e.extra)

# 2. close: tudo de uma vez, com o caminho do revisor
tk = {"id": "TASK-X", "status": "open", "type": "construcao"}
e = todos(task_model, task_model.fechar, dict(tk), "", "", [], licao="")
rs = {p.get("regra") for p in e.extra["todos_problemas"]} if e else set()
check("close: recusa lista artifact, veredito, evidencia e licao de uma vez",
      {"fechar_sem_artifact", "fechar_sem_veredito", "licao_ausente"} <= rs and any("gate.py" in str(p.get("como_resolver", "")) for p in e.extra["todos_problemas"]))
check("close: recusa traz o comando de close pronto", e is not None and "task close" in e.extra.get("exemplo", ""))

# 3. validate: todos os criterios nao avaliados + exemplo no formato certo
t2 = {"id": "TASK-X", "criterios": [{"id": "c1", "criterio": "a"}, {"id": "c2", "criterio": "b"}]}
e = todos(task_model, task_model.validar_veredito, t2, [])
check("validate: lista c1 e c2 juntos com exemplo {id,veredito,evidencia}",
      e is not None and len(e.extra["todos_problemas"]) == 2 and '"evidencia"' in e.extra.get("exemplo", ""))

# 4. proximos_passos: gateway antes do specialist, revisor com gate.py, close por ultimo
st = {"clients": [{"id": "acme", "squad": {"gateway": "gw", "specialists": ["dev"]}}]}
pp = task_cli.proximos_passos(st, "TASK-9", "acme", "S1")
txt = "\n".join(pp)
check("proximos_passos: gateway, specialist, criterios, gate.py, validate, close em ordem",
      len(pp) == 6 and txt.index("acme-gw") < txt.index("acme-dev") < txt.index("--para plan") < txt.index("gate.py --task TASK-9")
      < txt.index("validate") < txt.index("task close") and "--session S1" in txt)

# 5. molde do revisor e um parecer valido
_cru = gate.validar_parecer(gate.modelo())["problemas"]
check("gate: molde CRU (placeholders <...>) e recusado com mensagem clara",
      len(_cru) >= 7 and all("placeholder" in x for x in _cru if "evidencia" in x))
_pronto = gate.modelo().replace("`<comando que reproduz>` ou caminho/existente.md:10", "`python v2/proof/check.py`").replace("<prova em uma linha>", "rodei e passou")
check("gate: molde editado com prova real e aceito", gate.validar_parecer(_pronto)["problemas"] == [])

# 6. macro-prova nao e recusado como specialist de outro Client
tmp = tempfile.mkdtemp(prefix="alia-fechar-facil-")
sp = os.path.join(tmp, "state.json")
json.dump({"clients": [{"id": "acme", "status": "inactive", "projects": ["p"], "squad": {"gateway": "gw", "specialists": ["dev"]}},
                       {"id": "macro", "projects": ["p"], "squad": {"gateway": "gw", "specialists": ["prova"]}}],
           "tasks": [{"id": "TASK-1", "client": "acme", "project": "p", "status": "open"}]}, open(sp, "w", encoding="utf-8"))
try:
    r = espinha.task_dispatch(sp, ledger, os.path.join(tmp, "l.jsonl"), "TASK-1", "macro-prova")
    ok_macro = r.get("ok") is True
except espinha.Recusa:
    ok_macro = False
check("dispatch: macro-prova passa em Task de outro Client", ok_macro)


# --- NEGATIVO: cada mutante tem que derrubar a prova correspondente
def muta(arq, velho, novo, nome):
    src = open(os.path.join(V2, arq), encoding="utf-8", newline="").read()
    assert velho in src, f"ponto de mutacao sumiu: {velho}"
    d = tempfile.mkdtemp(prefix="alia-ff-mut-")
    p = os.path.join(d, nome + ".py")
    open(p, "w", encoding="utf-8", newline="").write(src.replace(velho, novo, 1))
    spec = importlib.util.spec_from_file_location(nome, p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


m = muta("lib/task_model.py", 'raise TaskError(primeiro.msg, **{**primeiro.extra, "todos_problemas": todos, **extra})',
         "raise primeiro", "tm_mut_juntar")
e = todos(m, m.fechar, dict(tk), "", "", [], licao="")
check("NEGATIVO: mutante que volta a recusar so o primeiro erro e pego (sem todos_problemas)", e is not None and "todos_problemas" not in e.extra)
m = muta("bin/gate.py", '"funciona: PASS"' if False else 'f"evidencia: {ev}"', 'f"evidencia: x"', "gate_mut_modelo")
check("NEGATIVO: molde sem ponteiro verificavel e reprovado pelo gate", m.validar_parecer(m.modelo())["problemas"] != [])
m = muta("bin/gate.py", "if _PLACEHOLDER_RE.search(evidencia):", "if False:", "gate_mut_placeholder")
check("NEGATIVO: sem a checagem de placeholder o molde cru passa (mutante pego)",
      m.validar_parecer(m.modelo())["problemas"] == [])
src = open(os.path.join(V2, "lib", "espinha.py"), encoding="utf-8", newline="").read()
assert 'specialist.startswith("macro-")' in src
d = tempfile.mkdtemp(prefix="alia-ff-mut-")
os.makedirs(os.path.join(d, "lib"))
mp = os.path.join(d, "espinha_mut.py")
open(mp, "w", encoding="utf-8", newline="").write(src.replace('specialist.startswith("macro-")', "False", 1))
spec = importlib.util.spec_from_file_location("espinha_mut", mp)
em = importlib.util.module_from_spec(spec)
spec.loader.exec_module(em)
sp2 = os.path.join(tmp, "state2.json")
json.dump({"clients": [{"id": "macro", "projects": ["p"], "squad": {"gateway": "gw", "specialists": ["prova"]}},
                       {"id": "outro", "projects": ["p"], "squad": {"gateway": "gw"}}],
           "tasks": [{"id": "TASK-1", "client": "outro", "project": "p", "status": "open"}]}, open(sp2, "w", encoding="utf-8"))
r_ok = espinha.task_dispatch(sp2, ledger, os.path.join(tmp, "l.jsonl"), "TASK-1", "macro-prova")
try:
    em.task_dispatch(sp2, ledger, os.path.join(tmp, "l.jsonl"), "TASK-1", "macro-prova")
    caiu = False
except em.Recusa as ex:
    caiu = ex.regra == "specialist_de_outro_client"
check("dispatch: macro-prova de squad alheio passa (real) e o mutante recusa (NEGATIVO)", r_ok.get("ok") is True and caiu)

print("FALHOU: " + str(FAILS) if FAILS else "OK")
raise SystemExit(1 if FAILS else 0)
