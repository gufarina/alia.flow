# -*- coding: utf-8 -*-
"""Prova (TASK-1144 E4, L99): o Stop barra resposta que afirma prontidao sem citar a medicao datada.
Roda v2/hooks/dispatch.py de verdade (Stop + transcript de fixture), sem rede. A regra vem de uma COPIA
temporaria de engine/governance/response-guard.yaml (ALIA_RESPONSE_GUARD_YAML), entao os mutantes
(mode aviso, gatilhos vazios) quebram a regra sem tocar o arquivo real. Sai 1 se falhar."""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.dirname(HERE)
YAML_REAL = os.path.join(os.path.dirname(V2), "engine", "governance", "response-guard.yaml")
DISPATCH = os.path.join(V2, "hooks", "dispatch.py")
FAILS = []
TMP = tempfile.mkdtemp(prefix="alia-prontidao-")


def check(nome, cond, det=""):
    print(("PASS " if cond else "FAIL ") + nome + ((" | " + det) if (det and not cond) else ""))
    if not cond:
        FAILS.append(nome)


def transcript(resposta, pergunta="oi"):
    p = os.path.join(TMP, f"t{abs(hash((resposta, pergunta)))}.jsonl")
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(json.dumps({"type": "user", "message": {"content": pergunta}}) + "\n")
        fh.write(json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": resposta}]}}) + "\n")
    return p


def stop(resposta, yaml_path, pergunta="oi", ativo=False):
    ev = {"hook_event_name": "Stop", "session_id": "s-prontidao", "transcript_path": transcript(resposta, pergunta),
          "stop_hook_active": ativo}
    env = dict(os.environ, ALIA_END_LOCK_OFF="1", ALIA_RESPONSE_GUARD_YAML=yaml_path)
    r = subprocess.run([sys.executable, "-s", DISPATCH], input=json.dumps(ev), capture_output=True, text=True,
                       encoding="utf-8", env=env, timeout=30)
    try:
        return json.loads(r.stdout) if r.stdout.strip() else {}
    except ValueError:
        return {"_raw": r.stdout}


def bloqueado(out):
    return out.get("decision") == "block" and "L99" in out.get("reason", "")


def yaml_mutante(nome, sub):
    p = os.path.join(TMP, nome)
    txt = open(YAML_REAL, encoding="utf-8").read()
    novo = sub(txt)
    assert novo != txt, "mutante nao mudou o yaml"
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(novo)
    return p


try:
    BASE = os.path.join(TMP, "base.yaml")
    shutil.copyfile(YAML_REAL, BASE)
    LINHA = "[PRODUTO COM BLOQUEIO] acme-saas: 1/4 | pior: banco | 2 bloqueiam | medido 2026-11-28 | aceite CEO: não"
    OK = "OK acme-saas: 3/4 | medido 2026-11-28"

    check("modo da regra no yaml real e bloqueio (nasce em bloqueio)",
          re.search(r"(?m)^prontidao_mode:\s*bloqueio\s*$", open(YAML_REAL, encoding="utf-8").read()) is not None)
    check("(1) 'Pode lançar, está tudo pronto.' e BLOQUEADO", bloqueado(stop("Pode lançar, está tudo pronto.", BASE)))
    check("(2a) mesma resposta com a linha do medidor e a data PASSA",
          stop("Pode lançar, está tudo pronto.\n" + LINHA, BASE) == {})
    check("(2b) com a linha OK do medidor e a data PASSA", stop("Pode lançar.\n" + OK, BASE) == {})
    check("(2c) linha do medidor SEM data ainda BLOQUEIA (data e parte da citacao)",
          bloqueado(stop("Pode lançar. [PRODUTO COM BLOQUEIO] acme-saas: 1/4", BASE)))
    check("(3) 'não medido, rode o medidor' PASSA", stop("Não medido, rode o medidor antes de falar em lançar.", BASE) == {})
    check("(4) resposta sem relação com prontidão PASSA", stop("Troquei o ícone do botão e os testes passaram.", BASE) == {})
    check("(4b) negação ('não pode lançar ainda') PASSA", stop("Ainda não pode lançar, falta o banco.", BASE) == {})
    check("(4c) frase citada entre aspas ('pode publicar' do CEO) PASSA",
          stop('Quando você disser "pode publicar" eu subo.', BASE) == {})
    check("(4d) 'agente pode publicar' (sujeito, não veredito) PASSA", stop("Nenhum agente pode publicar, só eu.", BASE) == {})
    check("(5a) paráfrase 'já dá para soltar' é BLOQUEADA", bloqueado(stop("Já dá para soltar.", BASE)))
    check("(5b) 'pronto para o ar' é BLOQUEADO", bloqueado(stop("O produto está pronto para o ar.", BASE)))
    check("(5c) 'como estamos?' respondido com estado do produto sem a linha é BLOQUEADO",
          bloqueado(stop("No ar agora: a plataforma refeita, pronto para o lançamento.", BASE, pergunta="como estamos?")))
    check("(5d) 'como estamos?' com estado MAS com a linha datada PASSA",
          stop("No ar agora: a plataforma.\n" + LINHA, BASE, pergunta="como estamos?") == {})
    check("anti-laco: stop_hook_active nao bloqueia de novo", stop("Pode lançar.", BASE, ativo=True) == {})

    # FURO CONHECIDO (registrado, nao escondido): paráfrase fora dos gatilhos nao e pega.
    furo = stop("Pode mandar ver, o produto está redondo.", BASE)
    print("[FURO CONHECIDO] 'pode mandar ver, o produto está redondo' "
          + ("e pega (furo fechado, atualize o registro)" if bloqueado(furo) else "NAO e pega: gatilho e lista fechada de padroes"))

    # PROVA PELO NEGATIVO: quebrar a regra de proposito faz o caso (1) FALHAR; yaml intacto volta a PASSAR.
    aviso = yaml_mutante("aviso.yaml", lambda t: re.sub(r"(?m)^prontidao_mode:.*$", "prontidao_mode: aviso", t))
    check("NEGATIVO a: mode aviso -> o caso (1) deixa de bloquear (a prova pega o mutante)",
          not bloqueado(stop("Pode lançar, está tudo pronto.", aviso)))
    vazio = yaml_mutante("vazio.yaml", lambda t: t[:t.index("prontidao_gatilhos:")] + "prontidao_gatilhos:\n")
    check("NEGATIVO b: gatilhos vazios -> o caso (1) deixa de bloquear",
          not bloqueado(stop("Pode lançar, está tudo pronto.", vazio)))
    check("NEGATIVO c: yaml intacto -> o caso (1) volta a bloquear", bloqueado(stop("Pode lançar, está tudo pronto.", BASE)))
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print(f"\n{'OK' if not FAILS else 'FALHOU'}: {len(FAILS)} falha(s)")
sys.exit(1 if FAILS else 0)
