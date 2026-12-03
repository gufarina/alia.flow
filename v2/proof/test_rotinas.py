# -*- coding: utf-8 -*-
"""Prova (TASK-1200, E13): rotinas.py. Fixture em disco temporario; cada rotina grava evento `rotina` com
segundos e tokens_modelo 0 e o arquivo do dia; ficha-semanal sem mudanca escreve "sem mudanca" e com mudanca
mostra a diferenca (negativo: a ficha nunca e reescrita); avaliacao-modelo so avalia quando o id muda."""
import os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "bin"))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import ledger, rotinas

falhas = []
def check(nome, ok, det=""):
    print(("PASS " if ok else "FAIL ") + nome + ("" if ok else " :: " + det))
    if not ok:
        falhas.append(nome)

raiz = tempfile.mkdtemp(prefix="rot_")
led = os.path.join(raiz, "activity.jsonl")
ficha = os.path.join(raiz, "clients", "acme", "squad", "knowledge", "ficha-nivel1.md")
os.makedirs(os.path.dirname(ficha))
orig = "# Ficha\n## Vetos\n- nunca X\n"
open(ficha, "w", encoding="utf-8").write(orig)
rel = lambda d, n: open(os.path.join(raiz, rotinas.PASTA, f"{d}-{n}.md"), encoding="utf-8").read()

e1 = rotinas.executar("ficha-semanal", raiz, led, "2026-12-04")
check("ficha-semanal 1a vez: sem base, snapshot gravado", "primeira execucao" in rel("2026-12-04", "ficha-semanal"))
e2 = rotinas.executar("ficha-semanal", raiz, led, "2026-12-11")
check("ficha-semanal sem mudanca escreve 'sem mudanca'", "- acme: sem mudanca" in rel("2026-12-11", "ficha-semanal"))
open(ficha, "w", encoding="utf-8").write(orig + "- nunca Y\n")
e3 = rotinas.executar("ficha-semanal", raiz, led, "2026-12-18")
r3 = rel("2026-12-18", "ficha-semanal")
check("NEGATIVO ficha-semanal com mudanca: mostra a diferenca e nao diz 'sem mudanca'", "+- nunca Y" in r3 and "sem mudanca" not in r3, r3)
check("NEGATIVO ficha nunca reescrita pela rotina", open(ficha, encoding="utf-8").read() == orig + "- nunca Y\n")

os.environ["ALIA_MODELO_ID"] = "claude-teste-1"
e4 = rotinas.executar("avaliacao-modelo", raiz, led, "2026-12-01")
_r4 = rel("2026-12-01", "avaliacao-modelo")
# confere o que a rotina garante (reavaliou e rodou o avaliador), nunca o "acerto" do gabarito privado do estudio
check("avaliacao-modelo com id novo avalia", "modelo: claude-teste-1 (anterior:" in _r4 and e4.get("saida", "").startswith("modelo claude-teste-1, avaliador saida"), _r4)
e5 = rotinas.executar("avaliacao-modelo", raiz, led, "2026-12-02")
check("avaliacao-modelo sem mudanca registra 'sem modelo novo'", "sem modelo novo" in rel("2026-12-02", "avaliacao-modelo"))
os.environ["ALIA_MODELO_ID"] = "claude-teste-2"
e6 = rotinas.executar("avaliacao-modelo", raiz, led, "2026-12-03")
check("NEGATIVO modelo trocado volta a avaliar", "sem modelo novo" not in rel("2026-12-03", "avaliacao-modelo"))

# NEGATIVO: sem gabarito (dado privado do estudio), o avaliador sai limpo, sem traceback
import shutil, subprocess
_sem = tempfile.mkdtemp(prefix="rot_sem_gab_")
shutil.copytree(os.path.join(HERE, "..", "lib"), os.path.join(_sem, "v2", "lib"), ignore=shutil.ignore_patterns("__pycache__"))
os.makedirs(os.path.join(_sem, "v2", "bin"))
shutil.copy(os.path.join(HERE, "..", "bin", "skill_escolha_avaliar.py"), os.path.join(_sem, "v2", "bin"))
_p = subprocess.run([sys.executable, os.path.join(_sem, "v2", "bin", "skill_escolha_avaliar.py")], capture_output=True, text=True, encoding="utf-8", errors="replace")
check("NEGATIVO sem gabarito o avaliador sai 0, com [SKIP] claro e sem traceback",
      _p.returncode == 0 and "[SKIP] gabarito ausente" in _p.stdout and "Traceback" not in _p.stderr + _p.stdout, _p.stdout + _p.stderr)

e7 = rotinas.executar("relatorio", raiz, led, "2026-12-07")
check("relatorio gera arquivo com custo das rotinas", "custo das rotinas na semana" in rel("2026-12-07", "relatorio"))

evs = [e for e in ledger.read_events(led) if e.get("event") == "rotina"]
check("ledger: 7 eventos rotina", len(evs) == 7, str(len(evs)))
check("todo evento tem segundos numerico, tokens_modelo 0 e nome", all(isinstance(e.get("segundos"), (int, float)) and e.get("tokens_modelo") == 0 and e.get("nome") for e in evs))
sys.exit(1 if falhas else 0)
