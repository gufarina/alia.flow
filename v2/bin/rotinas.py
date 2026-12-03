#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""rotinas.py - rotinas semanais SEM modelo (TASK-1200, E13). Custo de token = 0, sempre.

  ficha-semanal    (sexta)   diferenca de cada ficha de nivel 1 contra o snapshot anterior; nada e reescrito
  relatorio        (segunda) numeros da semana (base_skill_first, frescor, licoes repetidas, sombra, rascunhos, custo)
  avaliacao-modelo (diario)  se o id do modelo mudou, roda skill_escolha_avaliar; sempre roda skill_chave avaliar (E14)
  agendar [--remover]        registra/remove as 3 tarefas no Agendador do Windows (prefixo Alia-)

Cada execucao grava no ledger o evento `rotina` {nome, inicio, segundos, tokens_modelo: 0, saida} e
o arquivo clients/alia-flow-lab/docs/rotinas/<data>-<nome>.md.
Id do modelo (avaliacao-modelo), em ordem: variavel ALIA_MODELO_ID; ultimo `"model":"claude-..."` das
mensagens do transcript mais recente em ~/.claude/projects/<projeto>/; chave `model` do settings.json.
So biblioteca padrao.
"""
from __future__ import annotations

import argparse
import difflib
import glob
import json
import os
import re
import subprocess
import sys
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "lib"))
import ledger  # noqa: E402
import paths  # noqa: E402

PASTA = os.path.join("clients", "alia-flow-lab", "docs", "rotinas")
TAREFAS = (("Alia-Ficha-Semanal", "ficha-semanal", ["/SC", "WEEKLY", "/D", "FRI", "/ST", "18:00"]),
           ("Alia-Relatorio-Semanal", "relatorio", ["/SC", "WEEKLY", "/D", "MON", "/ST", "08:00"]),
           ("Alia-Avaliacao-Modelo", "avaliacao-modelo", ["/SC", "DAILY", "/ST", "07:00"]))


def _ler(p: str) -> str:
    try:
        return open(p, encoding="utf-8").read()
    except OSError:
        return ""


def _run(args: list[str], raiz: str) -> tuple[int, str]:
    try:
        r = subprocess.run([sys.executable, *args], capture_output=True, text=True, encoding="utf-8",
                           errors="replace", cwd=raiz, timeout=300)
        return r.returncode, (r.stdout + r.stderr).strip()
    except Exception as exc:  # noqa: BLE001 - rotina nunca cai por medidor quebrado
        return 99, f"falha ao rodar {args[0]}: {exc}"


def _fichas(raiz: str) -> dict[str, str]:
    out = {}
    for f in sorted(glob.glob(os.path.join(raiz, "clients", "*", "squad", "knowledge", "ficha-nivel1.md"))):
        cid = os.path.relpath(f, os.path.join(raiz, "clients")).split(os.sep)[0]
        if cid != "_arquivo":
            out[cid] = _ler(f)
    return out


def ficha_semanal(raiz: str, hoje: str) -> tuple[str, str]:
    snaps = os.path.join(raiz, PASTA, "snapshots")
    mudou = 0
    linhas = [f"# Ficha semanal {hoje}", "", "Diferenca por Client contra o snapshot anterior. "
                     "Para aprovar: nada foi reescrito; so este relatorio e o snapshot novo foram gravados.", ""]
    for cid, texto in _fichas(raiz).items():
        d = os.path.join(snaps, cid)
        os.makedirs(d, exist_ok=True)
        antes = sorted(x for x in os.listdir(d) if x.endswith(".md") and x[:-3] < hoje)
        if not antes:
            linhas.append(f"- {cid}: primeira execucao, snapshot gravado, sem base para comparar")
        else:
            base = _ler(os.path.join(d, antes[-1]))
            dif = [x for x in difflib.unified_diff(base.splitlines(), texto.splitlines(), antes[-1][:-3], hoje, lineterm="", n=0)]
            if not dif:
                linhas.append(f"- {cid}: sem mudanca")
            else:
                mudou += 1
                linhas += [f"## {cid} (contra {antes[-1][:-3]})", "```diff", *dif, "```"]
        with open(os.path.join(d, hoje + ".md"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(texto)
    return "\n".join(linhas) + "\n", f"{mudou} Client(s) com mudanca de {len(_fichas(raiz))}"


def _licoes_repetidas(raiz: str) -> dict[str, int]:
    out: dict[str, int] = {}
    for cid in _fichas(raiz):
        base = os.path.join(raiz, "clients", cid, "squad", "knowledge")
        n = 0
        for nome in ("ficha-nivel1.md", "licoes-arquivo.md"):
            for l in _ler(os.path.join(base, nome)).splitlines():
                m = re.search(r"repeticao:\s*(\d+)", l)
                if m and int(m.group(1)) > 0:
                    n += 1
        out[cid] = n
    return out


def relatorio(raiz: str, hoje: str, led: str) -> tuple[str, str]:
    corte = time.time() - 7 * 86400
    ev = ledger.read_events(led)
    m = ["# Relatorio semanal " + hoje, ""]
    rc, out = _run([os.path.join(AQUI, "base_skill_first.py"), "--root", raiz], raiz)
    try:
        b = json.loads(out)
        m.append(f"- base_skill_first: texto repetido {b['2_texto_repetido']['fracao_chars_repetidos']:.1%} dos chars; "
                 f"delegacoes {b['3_delegacoes_por_dia']['media_por_dia_30d']}/dia (30d)")
    except Exception:  # noqa: BLE001
        m.append(f"- base_skill_first: indisponivel (saida {rc}: {out[-120:]})")
    rc, out = _run([os.path.join(AQUI, "frescor.py"), "--check", "--root", raiz], raiz)
    m.append(f"- frescor --check: {'em dia' if rc == 0 else 'VELHO/falha (saida %d)' % rc}")
    m += ["  " + x for x in out.splitlines()[:12]]
    rep = _licoes_repetidas(raiz)
    com = {k: v for k, v in rep.items() if v > 0}
    m.append("- licoes com repeticao > 0: " + (", ".join(f"{k}={v}" for k, v in com.items()) if com else "nenhuma"))
    som = [e for e in ev if e.get("event") == "skill_sombra" and e.get("ts", 0) >= corte]
    resc = [d for d in glob.glob(os.path.join(raiz, ".claude", "skills-rascunho", "*")) if os.path.isdir(d) and os.path.getmtime(d) >= corte]
    m.append(f"- skill_sombra na semana: {len(som)}; rascunhos criados na semana: {len(resc)}")
    custo: dict[str, list] = {}
    for e in ev:
        if e.get("event") == "rotina" and e.get("ts", 0) >= corte:
            c = custo.setdefault(e.get("nome", "?"), [0, 0.0, 0])
            c[0] += 1
            c[1] += float(e.get("segundos") or 0)
            c[2] += int(e.get("tokens_modelo") or 0)
    m.append("- custo das rotinas na semana: " + ("; ".join(f"{k}: {v[0]} exec, {v[1]:.1f}s, {v[2]} tokens de modelo" for k, v in custo.items()) or "sem execucao registrada"))
    return "\n".join(m) + "\n", f"frescor_rc={rc}, sombra={len(som)}, rascunhos={len(resc)}, licoes_repetidas={sum(rep.values())}"


def modelo_atual(raiz: str) -> str:
    if os.environ.get("ALIA_MODELO_ID"):
        return os.environ["ALIA_MODELO_ID"]
    pasta = os.path.join(os.path.expanduser("~"), ".claude", "projects", re.sub(r"[^A-Za-z0-9]", "-", raiz))
    ts = sorted(glob.glob(os.path.join(pasta, "*.jsonl")), key=os.path.getmtime)
    if ts:
        with open(ts[-1], "rb") as fh:
            fh.seek(0, 2)
            fh.seek(max(0, fh.tell() - 400000))
            achados = re.findall(r'"model":"(claude-[^"]+)"', fh.read().decode("utf-8", errors="replace"))
        if achados:
            return achados[-1]
    try:
        return str(json.loads(_ler(os.path.join(raiz, ".claude", "settings.json"))).get("model") or "desconhecido")
    except ValueError:
        return "desconhecido"


def _chave(raiz: str) -> str:
    """E14: toda execucao diaria reavalia a chave da escolha automatica de skill (sem modelo)."""
    rc, out = _run([os.path.join(AQUI, "skill_chave.py"), "avaliar"], raiz)
    _, am = _run([os.path.join(AQUI, "skill_chave.py"), "amostra"], raiz)
    return f"\n## Chave da skill (E14)\n\n```\n{out.strip()}\n```\n\nAmostra de revisao (E21): `{am.strip()}`\n"


def avaliacao_modelo(raiz: str, hoje: str) -> tuple[str, str]:
    c, s = _avaliacao_modelo(raiz, hoje)
    return c + _chave(raiz), s


def _avaliacao_modelo(raiz: str, hoje: str) -> tuple[str, str]:
    atual = modelo_atual(raiz)
    est = os.path.join(raiz, PASTA, "snapshots", "modelo.txt")
    antes = _ler(est).strip()
    if antes == atual:
        return f"# Avaliacao de modelo {hoje}\n\nsem modelo novo (modelo: {atual})\n", "sem modelo novo"
    rc, out = _run([os.path.join(AQUI, "skill_escolha_avaliar.py")], raiz)
    os.makedirs(os.path.dirname(est), exist_ok=True)
    with open(est, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(atual)
    corpo = f"# Avaliacao de modelo {hoje}\n\nmodelo: {atual} (anterior: {antes or 'nenhum registrado'})\n\n```\n{out}\n```\n"
    return corpo, f"modelo {atual}, avaliador saida {rc}"


def executar(nome: str, raiz: str, led: str | None = None, hoje: str | None = None) -> dict:
    hoje = hoje or time.strftime("%Y-%m-%d")
    led = led or paths.ledger_path()
    t0, ini = time.perf_counter(), time.time()
    if nome == "ficha-semanal":
        corpo, saida = ficha_semanal(raiz, hoje)
    elif nome == "relatorio":
        corpo, saida = relatorio(raiz, hoje, led)
    else:
        corpo, saida = avaliacao_modelo(raiz, hoje)
    arq = os.path.join(raiz, PASTA, f"{hoje}-{nome}.md")
    os.makedirs(os.path.dirname(arq), exist_ok=True)
    with open(arq, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(corpo)
    seg = round(time.perf_counter() - t0, 3)
    ev = ledger.append_event(led, {"event": "rotina", "nome": nome, "inicio": ini, "segundos": seg,
                                   "tokens_modelo": 0, "saida": saida, "arquivo": os.path.relpath(arq, raiz)})
    return ev


def agendar(remover: bool) -> int:
    py = sys.executable
    pw = os.path.join(os.path.dirname(py), "pythonw.exe")
    py = pw if os.path.isfile(pw) else py
    rc = 0
    for tn, sub, quando in TAREFAS:
        if remover:
            cmd = ["schtasks", "/Delete", "/TN", tn, "/F"]
        else:
            tr = f'"{py}" "{os.path.abspath(__file__)}" {sub}'
            cmd = ["schtasks", "/Create", "/TN", tn, "/TR", tr, *quando, "/RL", "LIMITED", "/F"]
        r = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
        print(tn, "->", (r.stdout + r.stderr).strip())
        rc = rc or r.returncode
    return rc


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["ficha-semanal", "relatorio", "avaliacao-modelo", "agendar"])
    ap.add_argument("--remover", action="store_true")
    ap.add_argument("--root", default=None)
    a = ap.parse_args(argv)
    if a.cmd == "agendar":
        return agendar(a.remover)
    raiz = a.root or paths.instance_root()
    ev = executar(a.cmd, raiz)
    print(json.dumps({k: ev[k] for k in ("nome", "segundos", "tokens_modelo", "saida", "arquivo")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
