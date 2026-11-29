# -*- coding: utf-8 -*-
"""Prova (TASK-1144, E3 e E8): portao de deploy de Production e conferencia pos-deploy. Fixtures temporarias,
sem rede (resposta da API em arquivo). Os casos 1 a 5 passam pelo despachante real (prova que esta LIGADO).
Cada regra se prova pelo negativo (quebrar a regra em lib/portao_deploy.py ou lib/maturidade.py faz FALHAR)."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import time
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.dirname(HERE)
LAB = os.path.dirname(V2)
sys.path.insert(0, os.path.join(V2, "lib"))
import maturidade as M  # noqa: E402
import portao_deploy as P  # noqa: E402

FAILS = []


def check(nome, cond, det=""):
    print(("PASS " if cond else "FAIL ") + nome + ((" | " + det) if (det and not cond) else ""))
    if not cond:
        FAILS.append(nome)


def escreve(p, txt):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(txt)


def parte(pid, nivel, exigido=4, exposta=True, pub=3):
    return ({"id": pid, "dono": "ephemeris", "bloqueia": True, "exigido": exigido, "exposta": exposta,
             "publicar_exige": pub, "provas": {}},
            {"parte": pid, "nivel": nivel, "exigido": exigido, "bloqueia": True, "provas": []})


def fixture(tmp, pares):
    root = os.path.join(tmp, "studio")
    code = os.path.join(root, "codigo")
    os.makedirs(os.path.join(code, ".vercel"), exist_ok=True)
    escreve(os.path.join(code, ".vercel", "project.json"), json.dumps({"projectId": "prj_1", "orgId": "team_1"}))
    escreve(os.path.join(root, "clients", "x", "client.md"), f"# x\n- **codePath:** `{code}`\n")
    escreve(os.path.join(root, "clients", "x", "squad", "agents", "ephemeris.yaml"), "id: ephemeris\n")
    docs = os.path.join(root, "clients", "x", "docs")
    escreve(os.path.join(docs, "maturidade.json"), json.dumps({"partes": [a for a, _ in pares], "blocos": {}}))
    med = {"versao_medidor": "1", "data": date.today().isoformat(), "nivel_produto": 0, "pior_parte": None,
           "bloqueiam": 0, "aceite_ceo": False, "partes": [b for _, b in pares]}
    escreve(os.path.join(docs, ".maturidade-medida.json"), json.dumps(med))
    return root, code


def dispatch(root, ledger, cmd, cwd, hook="PreToolUse"):
    ev = {"hook_event_name": hook, "tool_name": "Bash", "tool_input": {"command": cmd}, "cwd": cwd,
          "session_id": "s-portao"}
    env = dict(os.environ, CLAUDE_PROJECT_DIR=root, ALIA_LEDGER_PATH=ledger)
    p = subprocess.run([sys.executable, "-s", os.path.join(V2, "hooks", "dispatch.py")], input=json.dumps(ev).encode(),
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, timeout=60)
    try:
        return json.loads(p.stdout.decode("utf-8") or "{}")
    except ValueError:
        return {"_erro": p.stdout.decode("utf-8", "replace") + p.stderr.decode("utf-8", "replace")}


def negou(r):
    return (r.get("hookSpecificOutput") or {}).get("permissionDecision") == "deny"


def motivo(r):
    return (r.get("hookSpecificOutput") or {}).get("permissionDecisionReason", "")


def eventos(ledger, nome):
    if not os.path.isfile(ledger):
        return []
    return [e for e in (json.loads(l) for l in open(ledger, encoding="utf-8") if l.strip()) if e.get("event") == nome]


with tempfile.TemporaryDirectory() as tmp:
    # --- (1) parte exposta abaixo do exigido: NEGADO, com Client, pior parte e comando de rearme
    root, code = fixture(os.path.join(tmp, "a"), [parte("motor", 2, pub=3)])
    led = os.path.join(tmp, "a", "led.jsonl")
    r = dispatch(root, led, "vercel --prod", code)
    check("1 vercel --prod com parte exposta abaixo do exigido e NEGADO", negou(r), json.dumps(r)[:300])
    check("1b mensagem cita o Client, a pior parte e o comando do medidor",
          "x" in motivo(r) and "motor 2/3" in motivo(r) and "python v2/bin/prontidao.py --client x" in motivo(r), motivo(r))
    check("1c negado registra deploy_negado no ledger", len(eventos(led, "deploy_negado")) == 1)
    for cmd in ("vercel deploy --prod", "vercel promote https://x.vercel.app", "vercel redeploy dpl_1",
                "gcloud run deploy api --region us-central1", "gcloud run services update-traffic api --to-latest",
                f'cd "{code}" && vercel --prod'):
        outro = tempfile.gettempdir() if cmd.startswith("cd") else code
        check(f"1d negado: {cmd[:46]}", negou(dispatch(root, led, cmd, outro)))
    check("1e redeploy --target preview passa", not negou(dispatch(root, led, "vercel redeploy dpl_1 --target preview", code)))

    # --- (2) tudo no nivel: passa e registra deploy_aprovado normalizado, sem segredo
    root, code = fixture(os.path.join(tmp, "b"), [parte("motor", 3, pub=3)])
    led = os.path.join(tmp, "b", "led.jsonl")
    r = dispatch(root, led, "vercel --prod --token abc123SEGREDO", code)
    check("2 tudo no nivel passa", not negou(r), json.dumps(r)[:300])
    ev = eventos(led, "deploy_aprovado")
    check("2b passou registra deploy_aprovado com client e data", len(ev) == 1 and ev[0]["client"] == "x"
          and ev[0]["data"] == date.today().isoformat())
    check("2c comando gravado sem segredo", ev and "SEGREDO" not in ev[0]["comando"] and "***" in ev[0]["comando"])

    # --- (3) Preview passa e nao registra
    led3 = os.path.join(tmp, "b", "led3.jsonl")
    root3, code3 = fixture(os.path.join(tmp, "c"), [parte("motor", 0, pub=3)])
    for cmd in ("vercel", "vercel --target preview", "vercel deploy", "vercel ls"):
        check(f"3 sem --prod passa: {cmd}", not negou(dispatch(root3, led3, cmd, code3)))
    check("3b Preview nao registra evento", not os.path.isfile(led3))

    # --- (4) parte nova exposta=false nao bloqueia (e a exposta no nivel sustenta)
    root, code = fixture(os.path.join(tmp, "d"), [parte("motor", 3, pub=3), parte("nova", 0, exposta=False, pub=3)])
    check("4 parte nova exposta=false nao bloqueia", not negou(dispatch(root, os.path.join(tmp, "d", "l.jsonl"), "vercel --prod", code)))
    root, code = fixture(os.path.join(tmp, "d2"), [parte("motor", 3, pub=3), parte("nova", 0, exposta=True, pub=3)])
    check("4b a mesma parte com exposta=true bloqueia", negou(dispatch(root, os.path.join(tmp, "d2", "l.jsonl"), "vercel --prod", code)))

    # --- (5) cwd fora de qualquer codePath passa
    root, code = fixture(os.path.join(tmp, "e"), [parte("motor", 0, pub=3)])
    fora = os.path.join(tmp, "e", "outra-pasta")
    os.makedirs(fora)
    check("5 cwd fora de codePath passa", not negou(dispatch(root, os.path.join(tmp, "e", "l.jsonl"), "vercel --prod", fora)))
    # medicao ausente (exit 2) tambem nega: sem medida nao se publica
    os.remove(os.path.join(root, "clients", "x", "docs", ".maturidade-medida.json"))
    check("5b sem medicao o deploy e negado", negou(dispatch(root, os.path.join(tmp, "e", "l.jsonl"), "vercel --prod", code)))

    # --- (6) pos-deploy: implantacao de Production sem portao
    root, code = fixture(os.path.join(tmp, "f"), [parte("motor", 3, pub=3)])
    led = os.path.join(tmp, "f", "led.jsonl")
    agora = time.time()
    resp = os.path.join(tmp, "f", "resposta.json")  # fixture da API (formato v6/deployments)
    escreve(resp, json.dumps({"deployments": [
        {"uid": "dpl_velha", "target": "production", "state": "READY", "created": int((agora - 86400) * 1000)},
        {"uid": "dpl_nova", "target": "production", "state": "READY", "created": int((agora - 600) * 1000)}]}))
    fetch = lambda pid, org, tok: json.load(open(resp, encoding="utf-8"))  # noqa: E731
    env = {"VERCEL_TOKEN_RO": "tok-ro"}
    import ledger as L
    L.append_event(led, {"event": "deploy_aprovado", "client": "x", "ts": agora - 86400 - 5})
    r6 = M.pos_deploy(root, "x", env=env, fetch=fetch, ledger_path=led)
    check("6 implantacao mais nova que o ultimo deploy_aprovado: PRODUCAO SEM PORTAO exit 1",
          r6["exit"] == 1 and r6["linha"].startswith("[PRODUÇÃO SEM PORTÃO] x: implantação de ")
          and r6["linha"].endswith("não passou pelo portão"), json.dumps(r6, ensure_ascii=False))
    L.append_event(led, {"event": "deploy_aprovado", "client": "x", "ts": agora - 610})
    check("6b com deploy_aprovado logo antes da implantacao fica coberta (exit 0)",
          M.pos_deploy(root, "x", env=env, fetch=fetch, ledger_path=led)["exit"] == 0)
    # --- (7) sem token: inexecutavel, nunca passou
    r7 = M.pos_deploy(root, "x", env={}, fetch=fetch, ledger_path=led)
    check("7 sem token: PROVA INEXECUTAVEL exit 3", r7["exit"] == 3 and "INEXECUTAVEL" in r7["linha"], r7["linha"])
    # CLI: --pos-deploy sem token sai 3 e nao imprime segredo
    cli = subprocess.run([sys.executable, "-s", os.path.join(V2, "bin", "prontidao.py"), "--client", "x", "--pos-deploy",
                          "--studio-root", root], stdout=subprocess.PIPE, env={k: v for k, v in os.environ.items()
                                                                              if k != "VERCEL_TOKEN_RO"})
    check("7b CLI --pos-deploy sem token sai 3", cli.returncode == 3, str(cli.returncode))
    # PostToolUse do mesmo comando: sem portao vira aviso no contexto
    L.append_event(led, {"event": "deploy_aprovado", "client": "x", "ts": agora - 999999})
    os.remove(led)
    aviso = P.avaliar_pos(root, "vercel --prod", code, led)
    check("7c PostToolUse de deploy sem token avisa (nao cala)", aviso is not None and "INEXECUTAVEL" in aviso, str(aviso))

# --- LIGADO: o settings chama o despachante em PreToolUse e PostToolUse de Bash, e o despachante chama o portao
cfg = json.load(open(os.path.join(LAB, ".claude", "settings.json"), encoding="utf-8"))
for fase in ("PreToolUse", "PostToolUse"):
    ok = any("Bash" in g.get("matcher", "").split("|") and any("v2/hooks/dispatch.py" in h.get("command", "")
             for h in g.get("hooks", [])) for g in cfg["hooks"].get(fase, []))
    check(f"L {fase} de Bash esta LIGADO ao despachante no settings.json", ok)
fonte = open(os.path.join(V2, "hooks", "dispatch.py"), encoding="utf-8").read()
check("L despachante chama avaliar_pre e avaliar_pos do portao", "avaliar_pre(" in fonte and "avaliar_pos(" in fonte)

# E10 (CIPHER): prefixos, env, lancadores e vercel@versao nao escondem o deploy; token mascarado no ledger
for cmd in ("VERCEL_ORG_ID=abc vercel --prod", "FOO=1 BAR=2 vercel deploy --prod", "env VERCEL_TOKEN=zzz vercel --prod",
            "env -i FOO=1 vercel --prod", "npx vercel@latest --prod", "pnpm dlx vercel@39.1.0 --prod",
            "bunx vercel --prod", "npx -y vercel@latest deploy --prod"):
    check("E10 deploy detectado: " + cmd, P.eh_deploy_prod(cmd))
check("E10 preview com prefixo nao e deploy de Production", not P.eh_deploy_prod("FOO=1 npx vercel@latest"))
n1 = P.normalizar("vercel --prod -t SEGREDO1 ")
n2 = P.normalizar("vercel --prod -t=SEGREDO2")
n3 = P.normalizar("VERCEL_TOKEN=SEGREDO3 MY_TOKEN_X=SEGREDO4 vercel --prod --token=SEGREDO5")
check("E10 -t, -t=, *TOKEN*= e --token= mascarados no ledger",
      "SEGREDO" not in n1 + n2 + n3 and "-t ***" in n1 and "-t=***" in n2 and "VERCEL_TOKEN=***" in n3, n1 + n2 + n3)
_src = open(os.path.join(V2, "lib", "portao_deploy.py"), encoding="utf-8").read()
check("E10 maturidade e claims so sao importados depois de eh_deploy_prod verdadeiro",
      "\nimport maturidade" not in _src and "\nimport claims_prontidao" not in _src)

print("\nFALHAS:" if FAILS else "\nTUDO PASS", FAILS if FAILS else "")
sys.exit(1 if FAILS else 0)
