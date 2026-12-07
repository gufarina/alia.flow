#!/usr/bin/env python3
"""task.py - CLI open/close/context do modulo flow+kernel (I2, TASK-801 E5; TASK-804 E7).

Contrato: `artifacts/alia-2.0-2026-09-22/e4-arquitetura-v2.md`, secao 3 (passos 2 e 6) e
secao 7 (I2). Opera SEMPRE sobre o `--state` que o chamador passar - nunca resolve um
caminho padrao, nunca toca `state.json` real por conta propria. Quem prova (proof/) e
quem opera de verdade decide qual copia usar.

Camada anticorrupcao (TASK-804): abrir e fechar Task delegam a lib/task_model.py (a
entidade Task), que absorveu flow/risk.py e a logica solta que morava aqui.

open:    exige o checklist de brief de 6 campos (client, project, objetivo, paths,
         consumidor, destino, exemplo_falha), destino valido, e (se declarada) fatia de
         contexto que resolve no disco. Erro (campo faltando ou client invalido) lista
         Clients, Projects e ids de squad validos, nunca so "invalido". Grava a Task
         aberta como a Task corrente da sessao (lib/paths.py) - e o que hooks/dispatch.py
         le no lugar do ALIA_TASK_ID que nunca era definido.
close:   exige --artifact (o que resolve o criterio de aceite), --veredito
         (PASS/FAIL/CONCERN) E evidencia de veredito no ledger (evento review_verdict ou
         gate_check para este task_id) - o texto digitado sozinho nao fecha mais. Soma
         custo pelo ledger (eventos post_agent com este task_id). Task type == "correcao"
         sem --root-cause e erro. Task done nao reabre por cima.
phase:   (F1, TASK-956) avanca a fase da Task em ordem; recibo vem do evento do ledger. Sombra por
         padrao (so registra phase_shadow), --estrito recusa fora de ordem.
validate: (F4, TASK-956) veredito critério a critério por ator DIFERENTE do executor; sombra por padrao.
context: le a Task pelo id e devolve o registro (a continuidade) sem mutar nada.

So biblioteca padrao. UTF-8 explicito. Saida sempre 1 objeto JSON em stdout; exit 0 em
sucesso, 1 em erro de validacao (nunca stack trace crua).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(V2, "flow"))
sys.path.insert(0, os.path.join(V2, "lib"))
import ledger  # noqa: E402  (v2/lib/ledger.py)
import frescor  # noqa: E402  (v2/lib/frescor.py, recibo de conhecimento)
import espinha  # noqa: E402  (v2/lib/espinha.py - trava, gravar atomico, Recusa)
import trava  # noqa: E402  (v2/lib/trava.py - sidecar da Task que o gancho le)
import pacote  # noqa: E402  (v2/lib/pacote.py - codePath do Client)
import paths  # noqa: E402  (v2/lib/paths.py - resolvedor unico de ledger/Task corrente)
import licao_destino  # noqa: E402  (v2/lib/licao_destino.py - TASK-1193, destino da licao)
import licoes  # noqa: E402  (v2/lib/licoes.py - F5, licoes por Client)
import task_model  # noqa: E402  (v2/lib/task_model.py - a entidade Task)
import slice as slice_mod  # noqa: E402  (v2/flow/slice.py - fatiar tarefa grande, TASK-812 B)


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _load_state(state_path: str) -> dict:
    return espinha.carregar(state_path)  # ilegivel = Recusa state_corrompido (nega)


def _save_state(state_path: str, state: dict) -> None:
    espinha.gravar(state_path, state)  # atomico; o chamador segura espinha.com_trava


def _valid_values(state: dict) -> tuple[list[str], dict[str, list[str]], dict[str, list[str]]]:
    """Clients, projects ja usados por Client (dica, nao enum fechado) e ids de squad
    (agente completo `{client}-{papel}`, gateway incluso) por Client."""
    clients = sorted(c.get("id") for c in state.get("clients", []) if c.get("id"))
    squad_by_client: dict[str, list[str]] = {}
    for c in state.get("clients", []):
        cid = c.get("id")
        if not cid:
            continue
        squad = c.get("squad") or {}
        ids = []
        gw = squad.get("gateway")
        if gw:
            ids.append(f"{cid}-{gw}")
        for s in squad.get("specialists") or []:
            ids.append(f"{cid}-{s}")
        squad_by_client[cid] = ids
    projects_by_client: dict[str, set[str]] = {}
    for t in state.get("tasks", []):
        cid, proj = t.get("client"), t.get("project")
        if cid and proj:
            projects_by_client.setdefault(cid, set()).add(proj)
    projects_by_client_sorted = {k: sorted(v) for k, v in projects_by_client.items()}
    return clients, projects_by_client_sorted, squad_by_client


def cadastro_de_projetos(state: dict) -> dict[str, list[str]]:
    """Projetos CADASTRADOS por Client (client.projects[]) - o enum que `open` exige."""
    return {c["id"]: list(c.get("projects") or []) for c in state.get("clients", []) if c.get("id")}


def _next_task_id(state: dict) -> str:
    nums = []
    for t in state.get("tasks", []):
        tid = str(t.get("id") or "")
        if tid.startswith("TASK-"):
            try:
                nums.append(int(tid.split("-", 1)[1]))
            except ValueError:
                continue
    return f"TASK-{(max(nums) + 1) if nums else 1:03d}"


def _err(msg: str, regra: str = "task_invalida", **extra) -> dict:
    return {"ok": False, "regra": regra, "error": msg, **extra}


def _ok(**extra) -> dict:
    return {"ok": True, **extra}


def cmd_open(args: argparse.Namespace) -> dict:
    with espinha.com_trava(args.state):  # C1: carregar + proximo id + gravar + Task corrente, tudo sob a trava
        return _open(args)


def _open(args: argparse.Namespace) -> dict:
    state = _load_state(args.state)
    try:
        brief = json.loads(args.brief)
    except json.JSONDecodeError as exc:
        return _err(f"brief nao e JSON valido: {exc}", regra="brief_invalido", exemplo_brief=task_model.EXEMPLO_BRIEF)
    if not isinstance(brief, dict):
        return _err("brief precisa ser um objeto JSON", regra="brief_invalido")

    clients, projects_by_client, squad_by_client = _valid_values(state)
    try:
        task_fields = task_model.abrir(brief, clients, cadastro_de_projetos(state), [_raiz_do_recibo(args)])
    except task_model.TaskError as exc:
        extra = dict(exc.extra)
        extra.setdefault("regra", "brief_invalido")
        extra["clients_validos"] = clients
        if "client_recebido" in extra:
            extra["projects_validos"] = projects_by_client
            extra["squad_valido"] = squad_by_client
        return _err(exc.msg, **extra)

    # TASK-812 item B (Shopify 02, flow/slice.py): tarefa grande nao abre 1 Task so - fatia
    # em pedacos com criterio de aceite proprio, cada fatia (exceto a 1a) so comeca depois do
    # Gate da anterior passar (slice.pode_comecar_fatia, checado por bin/brief.py).
    avaliacao = slice_mod.is_tarefa_grande(brief)
    if avaliacao["grande"]:
        fatias = slice_mod.fatiar(brief)
        primeiro_num = int(_next_task_id(state).split("-", 1)[1])
        grupo_id = f"TASK-{primeiro_num:03d}"
        novas_tasks = []
        for i, fatia in enumerate(fatias):
            campos_fatia = dict(task_fields)
            campos_fatia["title"] = fatia["objetivo"]
            campos_fatia["criterio_aceite"] = fatia["criterio_aceite"]
            campos_fatia["fatia_id"] = fatia["id"]
            campos_fatia["depende_da_anterior"] = fatia["depende_da_anterior"]
            campos_fatia["fatia_de"] = grupo_id
            nova = {"id": f"TASK-{primeiro_num + i:03d}", "created": _now(), **campos_fatia}
            novas_tasks.append(nova)
        for nova in novas_tasks:
            erros = espinha.validar_task_nova(nova)
            if erros:
                return _err("task nova fora do schema", regra="schema_invalido", erros=erros)
        state.setdefault("tasks", []).extend(novas_tasks)
        _save_state(args.state, state)
        paths.write_current_task(novas_tasks[0]["id"], session_id=args.session or None)
        return _ok(tasks=novas_tasks, fatiada=True, motivos=avaliacao["motivos"],
                   proximos_passos=proximos_passos(state, novas_tasks[0]["id"], novas_tasks[0].get("client") or "", args.session))

    task_id = _next_task_id(state)
    new_task = {"id": task_id, "created": _now(), **task_fields}
    erros = espinha.validar_task_nova(new_task)  # C4: o schema da Task nova roda em producao, nao so no teste
    if erros:
        return _err("task nova fora do schema", regra="schema_invalido", erros=erros)
    lic = _licoes_no_open(new_task, args)  # F5: ANALYZE carrega as licoes abertas do Client (recibo de analyze)
    if lic.get("licoes_abertas"):
        new_task["recibos"][0]["licoes"] = [l["id"] for l in lic["licoes_abertas"]]
    state.setdefault("tasks", []).append(new_task)
    _save_state(args.state, state)
    # Task corrente da sessao (lib/paths.py): o que hooks/dispatch.py le no lugar do
    # ALIA_TASK_ID que nunca era definido (achado da revisao independente).
    paths.write_current_task(task_id, session_id=args.session or None)
    return _ok(task=new_task, proximos_passos=proximos_passos(state, task_id, new_task.get("client") or "", args.session), **lic)


def proximos_passos(state: dict, task_id: str, client: str, session: str = "") -> list[str]:
    """TASK-1273: os comandos exatos, em ordem, do open ao close (o que antes custava 9 recusas descobertas uma a uma)."""
    alia = "python v2/bin/alia.py task"
    sess = f" --session {session}" if session else " --session <session_id>"
    squad = (next((c for c in state.get("clients", []) if c.get("id") == client), {}).get("squad")) or {}
    gw = f"{client}-{squad['gateway']}" if squad.get("gateway") else f"{client}-<gateway>"
    specs = squad.get("specialists") or []
    sp = f"{client}-{specs[0]}" if specs else f"{client}-<papel>"
    return [
        f"1 gateway (so Read/Glob/Grep; grava o gateway_ack, nao veredito): {alia} dispatch --id {task_id}{sess} --specialist {gw}",
        f"2 specialist (so depois do gateway): {alia} dispatch --id {task_id}{sess} --specialist {sp}",
        f"3 criterios (so como_provar e criterio): {alia} phase --id {task_id} --para plan --criterios '{task_model.EXEMPLO_CRITERIOS}'",
        "4 veredito (revisor independente, nao quem executou; use agente com Bash, ex. macro-prova): ele escreve o parecer "
        f"(molde: python v2/bin/gate.py --modelo) e roda: python v2/bin/gate.py --task {task_id} --parecer <parecer.md>",
        f"5 validar: {alia} validate --id {task_id} --ator <revisor> --criterios '[{{\"id\":\"c1\",\"veredito\":\"PASS\",\"evidencia\":\"<prova>\"}}]'",
        f"6 fechar: {alia} close --id {task_id} --artifact <caminho> --veredito <o mesmo do gate> --licao \"<15 a 400 caracteres>\"",
    ]


def _licoes_no_open(task: dict, args: argparse.Namespace) -> dict:
    try:
        ab = licoes.resumo(licoes.abertas(getattr(args, "ledger", "") or paths.ledger_path(), task.get("client") or ""))
    except Exception:
        ab = []
    return {"licoes_abertas": ab} if ab else {}


def _raiz_do_recibo(args: argparse.Namespace) -> str:
    """Onde procurar o conhecimento do Client: --studio-root explicito; senao a pasta do --state,
    se ela for um estudio (tem clients/); senao a raiz do estudio da sessao (lib/paths.py)."""
    if getattr(args, "studio_root", ""):
        return args.studio_root
    pasta_state = os.path.dirname(os.path.abspath(args.state))
    if os.path.isdir(os.path.join(pasta_state, "clients")):
        return pasta_state
    return paths.studio_root()


def bases_de_artifact(args: argparse.Namespace) -> list[str]:
    """Onde procurar um artifact relativo: cwd, raiz do estudio e a pasta que o contem (repos irmaos)."""
    raiz = _raiz_do_recibo(args)
    return [os.getcwd(), raiz, os.path.dirname(os.path.abspath(raiz))]


def cmd_retire(args: argparse.Namespace) -> dict:
    """open/review -> retired com motivo. Reversivel por desenho: nao apaga a Task."""
    with espinha.com_trava(args.state):
        state = _load_state(args.state)
        tasks = state.get("tasks", [])
        task = next((t for t in tasks if t.get("id") == args.id), None)
        if task is None:
            return _err("Task nao encontrada", regra="task_inexistente", id_recebido=args.id)
        try:
            nova = task_model.retirar(task, args.motivo, args.nota)
        except task_model.TaskError as exc:
            return _err(exc.msg, **{"regra": "task_invalida", **exc.extra})
        nova["retired_at"] = _now()
        tasks[tasks.index(task)] = nova
        _save_state(args.state, state)
        return _ok(task=nova)


def cmd_faixa(args: argparse.Namespace) -> dict:
    """Marca a faixa da Task (campo `faixa`, L95) sob a trava e deixa o evento `faixa_marcada` no ledger."""
    with espinha.com_trava(args.state):
        state = _load_state(args.state)
        tasks = state.get("tasks", [])
        task = next((t for t in tasks if t.get("id") == args.id), None)
        if task is None:
            return _err("Task nao encontrada", regra="task_inexistente", id_recebido=args.id)
        try:
            nova = task_model.marcar_faixa(task, args.faixa)
        except task_model.TaskError as exc:
            return _err(exc.msg, **{"regra": "task_invalida", **exc.extra})
        tasks[tasks.index(task)] = nova
        _save_state(args.state, state)
    ledger.append_event(args.ledger or paths.ledger_path(), {"event": "faixa_marcada", "task_id": args.id, "faixa": args.faixa})
    return _ok(task=nova)


def cmd_close(args: argparse.Namespace) -> dict:
    with espinha.com_trava(args.state):
        return _close(args)


def _close(args: argparse.Namespace) -> dict:
    state = _load_state(args.state)
    tasks = state.get("tasks", [])
    task = next((t for t in tasks if t.get("id") == args.id), None)
    if task is None:
        return _err("Task nao encontrada", regra="task_inexistente", id_recebido=args.id,
                     ids_abertos=[t.get("id") for t in tasks if t.get("status") == "open"])

    ledger_path = args.ledger or paths.ledger_path()
    events = ledger.read_events(ledger_path) if os.path.exists(ledger_path) else []

    try:
        task_fechada = task_model.fechar(
            task, args.veredito, args.artifact, events,
            root_cause=args.root_cause, criterio_reprovado=args.criterio_reprovado,
            bases=bases_de_artifact(args), licao=getattr(args, "licao", ""),
        )
    except task_model.TaskError as exc:
        return _err(exc.msg, **{"regra": "task_invalida", **exc.extra})

    cost = 0
    for ev in events:
        if ev.get("event") == "post_agent" and ev.get("task_id") == args.id:
            tt = ev.get("tokens_total")
            if isinstance(tt, (int, float)):
                cost += tt

    # Recibo de conhecimento: entrega (PASS) de um Client so fecha com o conhecimento dele
    # registrado e em dia. Sem isso o mapa envelheceu 45 dias enquanto as Tasks fechavam.
    if task_fechada.get("status") == "done" and task.get("client"):
        raiz_estudio = _raiz_do_recibo(args)
        rec = frescor.recibo_de_fechamento(raiz_estudio, task["client"])
        if not rec["ok"]:
            return _err("close recusado: entrega sem recibo de conhecimento em dia", regra="recibo_conhecimento",
                        client=task["client"], falta=rec["falta"],
                        como_resolver="o fechamento refaz o indice (kb-index) e o mapa de codigo (graphify update) sozinho e so fecha "
                                      "com o Client em dia (mapas autenticos e novos, indice, codePath). Faca o que falta e feche de novo: "
                                      + "; ".join(rec.get("como") or ["corrigir a causa da falta"]))
        if rec["recibo"] is not None:
            task_fechada["recibo_conhecimento"] = dict(rec["recibo"], quando=_now())
        else:
            # Client sem pasta na raiz achada: nao bloqueia, mas fica gravado (auditavel depois)
            task_fechada["recibo_conhecimento"] = {"veredito": "SEM_PASTA", "raiz": raiz_estudio, "quando": _now()}

    linha_produto = []
    if task_fechada.get("status") == "done" and task.get("client"):
        # L1 (E7a): Client com mapa de prontidao. --check/--claims exit 2 ou 3 impede o PASS; exit 1 deixa fechar
        # e a linha [PRODUTO COM BLOQUEIO] entra no resultado. Client sem registro: nada muda.
        import maturidade
        g = maturidade.gate_fechamento(_raiz_do_recibo(args), task["client"])
        if g["bloqueia"]:
            return _err("close recusado: prontidao do produto nao medida ou inexecutavel", regra="prontidao_produto",
                        client=task["client"], linhas=g["linhas"],
                        como_resolver="rode python v2/bin/prontidao.py --client <id> (e resolva o registro, a catraca ou a credencial)")
        linha_produto = g["linhas"]

    if not task.get("validacao"):  # F4: close sem recibo de validate. SOMBRA: registra, nao recusa
        ledger.append_event(ledger_path, {"event": "fechou_sem_veredito", "task_id": args.id,
                                          "veredito_digitado": args.veredito})
        task_fechada["fechou_sem_veredito"] = True
    task_fechada["closed_at"] = _now()
    task_fechada["tokens"] = cost
    task_fechada["tokens_source"] = "ledger"

    erros = espinha.validar_task_nova(task_fechada, so_status=True)  # C4: done exige artifact + PASS, no schema
    if erros:
        return _err("Task fechada fora do schema do status", regra="schema_invalido", erros=erros)
    idx = tasks.index(task)
    tasks[idx] = task_fechada
    _save_state(args.state, state)
    _espelhar(ledger_path, task_fechada)
    _licao_para_rsi(_raiz_do_recibo(args), task_fechada)
    criadas = licoes.registrar(ledger_path, task_fechada, events)  # F5: o REPORT fecha o loop
    try:  # TASK-1193: a licao tem destino (skill ou ficha do Client); falha aqui nunca desfaz o fechamento
        destino = licao_destino.gravar(_raiz_do_recibo(args), task_fechada, task_fechada.get("licao") or "",
                                       getattr(args, "skill", "") or "", getattr(args, "parar", "") or "")
    except OSError as e:
        destino = {"destino": "erro", "motivo": str(e)}
    return _ok(task=task_fechada, licao_destino=destino, licoes_registradas=[l["id"] for l in criadas], custo_somado_do_ledger=cost,
               **({"produto": linha_produto} if linha_produto else {}))


def _licao_para_rsi(raiz: str, task: dict) -> None:
    """L90: a licao da Task cai na caixa do RSI (memory/_proposals/licoes-tasks.jsonl), uma linha por
    Task. So grava se a pasta ja existe (nunca cria estrutura em raiz errada); falha de escrita nao
    desfaz o fechamento, a licao continua gravada na propria Task."""
    pasta = os.path.join(raiz, "memory", "_proposals")
    if not os.path.isdir(pasta):
        return
    linha = {"task": task.get("id"), "client": task.get("client"), "veredito": task.get("gate_verdict"),
             "licao": task.get("licao"), "quando": task.get("closed_at")}
    try:
        with open(os.path.join(pasta, "licoes-tasks.jsonl"), "a", encoding="utf-8") as fh:
            fh.write(json.dumps(linha, ensure_ascii=False) + "\n")
    except OSError:
        pass


def _espelhar(ledger_path: str, task: dict) -> None:
    """F4: o gancho (dispatch.py) NAO le o state.json; le este sidecar, que a CLI da espinha grava a cada mudanca
    da Task: fase, aberta, Client, codePath e teto. Falha de escrita nunca desfaz a transicao."""
    try:
        cli = task.get("client") or ""
        cp = pacote._codepath(os.path.join(paths.studio_root(), "clients", cli, "client.md")) if cli else ""
        p = ledger_path + ".tarefas.json"
        with trava.trava(p):
            try:
                with open(p, "r", encoding="utf-8") as fh:
                    d = json.load(fh)
                d = d if isinstance(d, dict) else {}
            except (OSError, json.JSONDecodeError):
                d = {}
            d[task.get("id")] = {"fase": task.get("fase"), "aberta": task.get("status") in ("open", "review"),
                                 "client": cli, "codepath": cp, "teto_tokens": task.get("teto_tokens"),
                                 "title": str(task.get("title") or "")[:300]}
            trava.gravar_atomico(p, json.dumps(d))
    except Exception:
        pass


def cmd_phase(args: argparse.Namespace) -> dict:
    """F1 (TASK-956): avanca a fase da Task. O recibo nasce AQUI, do evento que o motor grava no
    ledger (phase_transition), nunca de texto do agente. Padrao = SOMBRA: nada bloqueia, a violacao
    vira evento phase_shadow. --estrito (ou ALIA_FASE_MODO=estrito) recusa fora de ordem."""
    estrito = bool(args.estrito) or os.environ.get("ALIA_FASE_MODO") == "estrito"
    ledger_path = args.ledger or paths.ledger_path()
    with espinha.com_trava(args.state):
        state = _load_state(args.state)
        tasks = state.get("tasks", [])
        task = next((t for t in tasks if t.get("id") == args.id), None)
        if task is None:
            return _err("Task nao encontrada", regra="task_inexistente", id_recebido=args.id)
        if task.get("status") not in ("open", "review"):
            return _err("fase so avanca em Task open/review", regra="fase_task_fechada", status=task.get("status"))
        motivo = task_model.checar_ordem(task, args.para, atalho=args.atalho)
        base = {"task_id": args.id, "de": task.get("fase"), "para": args.para}
        # F4 (PLAN): a transicao para plan grava criterios + teto no recibo. R1 (atalho) gera 1 criterio do objetivo.
        vai_plan = args.para == "plan" or (args.atalho and not motivo)
        criterios, teto = None, None
        if vai_plan:
            try:
                bruto = getattr(args, "criterios", "") or ""
                if bruto:
                    criterios = task_model.normalizar_criterios(json.loads(bruto))
                elif args.atalho:
                    criterios = task_model.criterios_do_objetivo(task.get("title") or "")
                teto = task_model.normalizar_teto(getattr(args, "teto_tokens", None))
            except json.JSONDecodeError as exc:
                return _err(f"--criterios nao e JSON valido: {exc}", regra="criterios_invalidos", exemplo=task_model.EXEMPLO_CRITERIOS)
            except task_model.TaskError as exc:
                return _err(exc.msg, **{"regra": "task_invalida", **exc.extra})
            if criterios is None and not task.get("criterios"):  # SOMBRA: so registra (F1 estrito segue valendo igual)
                ledger.append_event(ledger_path, {"event": "plan_sem_criterios", **base})
        if motivo and estrito:
            ledger.append_event(ledger_path, {"event": "phase_refused", **base, "motivo": motivo})
            return _err("fase recusada: " + motivo, regra="fase_fora_de_ordem", **base)
        if motivo:
            ledger.append_event(ledger_path, {"event": "phase_shadow", **base, "motivo": motivo, "teria_recusado": True})
        nova = dict(task)
        recibos = list(task.get("recibos") or [])
        seq = [args.para]
        if args.atalho and not motivo:  # risco baixo: plan e assemble viram recibo de uma linha, gerado em codigo
            seq = ["plan", "assemble", args.para]
        if vai_plan and task.get("client"):  # F5: plan que nao cita nenhuma licao aberta do Client. SOMBRA: so registra
            ab = licoes.abertas(ledger_path, task["client"], exceto_task=args.id)
            if ab and not licoes.citadas(ab, getattr(args, "criterios", "") or "", getattr(args, "plano", "") or ""):
                ledger.append_event(ledger_path, {"event": "licao_ignorada", **base, "licoes_abertas": [l["id"] for l in ab],
                                                  "modo": "sombra"})
        if criterios:
            nova["criterios"] = criterios
        if teto:
            nova["teto_tokens"] = teto
        for fase in seq:
            origem = "motor" if fase == args.para else "codigo_atalho_r1"
            extra = {"criterios": len(nova.get("criterios") or []), "teto_tokens": nova.get("teto_tokens")} if fase == "plan" else {}
            ev = ledger.append_event(ledger_path, {"event": "phase_transition", **base, "fase": fase, "origem": origem, **extra})
            recibos.append({"fase": fase, "origem": origem, "ledger_ts": ev["ts"], "quando": _now(),
                            **extra, **({"fora_de_ordem": True} if motivo else {})})
        nova["fase"] = args.para
        nova["recibos"] = recibos
        tasks[tasks.index(task)] = nova
        _save_state(args.state, state)
        _espelhar(ledger_path, nova)
        criadas = []
        if args.para == "report":  # F5: licao estruturada se houve FAIL no validate, teto, orquestradora ou recusa de trava
            criadas = licoes.registrar(ledger_path, nova, ledger.read_events(ledger_path) if os.path.exists(ledger_path) else [])
        return _ok(task=nova, modo="estrito" if estrito else "sombra", teria_recusado=bool(motivo),
                   licoes_registradas=[l["id"] for l in criadas])


def cmd_validate(args: argparse.Namespace) -> dict:
    """F4 (TASK-956): VALIDATE, passo proprio antes do FECHA. O validador (`--ator`, padrao o ator do processo ou
    `principal`) tem que ser DIFERENTE de quem executou (atores do post_agent da Task + a sessao principal se ela
    editou no dominio). SOMBRA: igual so registra `validador_igual_executor`; --estrito (ou ALIA_FASE_MODO=estrito)
    recusa. O veredito e gravado criterio a criterio; criterio sem evidencia recusa."""
    estrito = bool(getattr(args, "estrito", False)) or os.environ.get("ALIA_FASE_MODO") == "estrito"
    ledger_path = args.ledger or paths.ledger_path()
    ator = getattr(args, "ator", "") or ledger.ATOR_CORRENTE or ledger.ATOR_PRINCIPAL
    try:
        avaliados = json.loads(args.criterios or "[]")
    except json.JSONDecodeError as exc:
        return _err(f"--criterios nao e JSON valido: {exc}", regra="validate_formato",
                     exemplo='[{"id":"c1","veredito":"PASS","evidencia":"<comando ou arquivo:linha>"}]')
    with espinha.com_trava(args.state):
        state = _load_state(args.state)
        tasks = state.get("tasks", [])
        task = next((t for t in tasks if t.get("id") == args.id), None)
        if task is None:
            return _err("Task nao encontrada", regra="task_inexistente", id_recebido=args.id)
        if task.get("status") not in ("open", "review"):
            return _err("validate so vale em Task open/review", regra="validate_task_fechada", status=task.get("status"))
        events = ledger.read_events(ledger_path) if os.path.exists(ledger_path) else []
        executores = task_model.executores_da_tarefa(args.id, events)
        igual = ator in executores
        if igual:
            ledger.append_event(ledger_path, {"event": "validador_igual_executor", "task_id": args.id,
                                              "validador": ator, "modo": "estrito" if estrito else "sombra"})
            if estrito:
                return _err("validador igual ao executor: o veredito precisa vir de outro ator",
                            regra="validador_igual_executor", validador=ator, executores=sorted(executores))
        n_orq = sum(1 for e in events if e.get("event") == "orquestradora_no_dominio" and e.get("task_id") == args.id)
        try:
            val = task_model.validar_veredito(task, avaliados, n_orq)
        except task_model.TaskError as exc:
            return _err(exc.msg, **{"regra": "task_invalida", **exc.extra})
        val.update({"ator": ator, "validador_igual_executor": igual, "quando": _now()})
        ev = ledger.append_event(ledger_path, {"event": "validate_verdict", "task_id": args.id, "ator": ator,
                                               "veredito": val["veredito"], "criterios": val["criterios"]})
        nova = dict(task)
        nova["validacao"] = val
        nova["recibos"] = list(task.get("recibos") or []) + [{"fase": "validate", "origem": "motor", "ledger_ts": ev["ts"],
                                                              "quando": _now(), "ator": ator}]
        if task.get("fase") == "execute":
            nova["fase"] = "validate"
        tasks[tasks.index(task)] = nova
        _save_state(args.state, state)
        _espelhar(ledger_path, nova)
        return _ok(task=nova, modo="estrito" if estrito else "sombra", validador_igual_executor=igual)


def cmd_licao_fechar(args: argparse.Namespace) -> dict:
    """F5: fecha uma licao do Client; exige --evidencia (o nome da prova ou trava que a cobre)."""
    return licoes.fechar(args.ledger or paths.ledger_path(), args.client, args.id, args.evidencia)


def cmd_context(args: argparse.Namespace) -> dict:
    state = _load_state(args.state)
    task = next((t for t in state.get("tasks", []) if t.get("id") == args.id), None)
    if task is None:
        return _err("Task nao encontrada", regra="task_inexistente", id_recebido=args.id)
    return _ok(task=task)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="task.py")
    p.add_argument("--state", required=True, help="caminho da COPIA do state.json (nunca o original)")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_open = sub.add_parser("open")
    p_open.add_argument("--brief", required=True, help="JSON com os 6 campos do checklist")
    p_open.add_argument("--session", default="", help="session_id do host, se conhecido (Task corrente por sessao)")
    p_open.set_defaults(func=cmd_open)

    p_close = sub.add_parser("close")
    p_close.add_argument("--id", required=True)
    p_close.add_argument("--artifact", default="")
    p_close.add_argument("--veredito", default="")
    p_close.add_argument("--root-cause", dest="root_cause", default="")
    p_close.add_argument("--criterio-reprovado", dest="criterio_reprovado", default="",
                          help="criterio do gate que reprovou (exigido quando veredito != PASS)")
    p_close.add_argument("--licao", default="",
                          help="o que aprender com o erro OU o acerto desta Task (15 a 400 caracteres; alimenta o RSI)")
    p_close.add_argument("--skill", default="", help="manda a licao para .claude/skills/<nome>/LICOES.md (sem a flag: ficha do Client)")
    p_close.add_argument("--parar", default="", help="o que parar de fazer (vai na linha da ficha)")
    p_close.add_argument("--ledger", default="")
    p_close.add_argument("--studio-root", dest="studio_root", default="",
                         help="raiz do estudio para o recibo de conhecimento (padrao: pasta do --state se tiver clients/, senao a raiz do estudio da sessao)")
    p_close.set_defaults(func=cmd_close)

    p_retire = sub.add_parser("retire")
    p_retire.add_argument("--id", required=True)
    p_retire.add_argument("--motivo", default="", help="superada|abandonada")
    p_retire.add_argument("--nota", default="")
    p_retire.set_defaults(func=cmd_retire)

    p_phase = sub.add_parser("phase")
    p_phase.add_argument("--id", required=True)
    p_phase.add_argument("--para", required=True, help="analyze|plan|assemble|delegate|execute|validate|report")
    p_phase.add_argument("--atalho", action="store_true", help="risco R1: analyze -> delegate com plan/assemble de uma linha")
    p_phase.add_argument("--estrito", action="store_true", help="recusa fora de ordem (padrao: sombra, so registra)")
    p_phase.add_argument("--criterios", default="", help='plan: JSON [{"criterio":..., "como_provar":...}]')
    p_phase.add_argument("--plano", default="", help="plan: texto do plano (citar ids de licao aberta, ex. LIC-001)")
    p_phase.add_argument("--teto-tokens", dest="teto_tokens", default=None, help="plan: teto de tokens da tarefa")
    p_phase.add_argument("--ledger", default="")
    p_phase.set_defaults(func=cmd_phase)

    p_lf = sub.add_parser("licao-fechar")
    p_lf.add_argument("--client", required=True)
    p_lf.add_argument("--id", required=True, help="id da licao (LIC-001)")
    p_lf.add_argument("--evidencia", default="", help="o nome da prova ou trava que cobre a licao")
    p_lf.add_argument("--ledger", default="")
    p_lf.set_defaults(func=cmd_licao_fechar)

    p_val = sub.add_parser("validate")
    p_val.add_argument("--id", required=True)
    p_val.add_argument("--criterios", default="", help='JSON [{"id":"c1","veredito":"PASS|FAIL","evidencia":"..."}]')
    p_val.add_argument("--ator", default="", help="quem valida (padrao: ator do processo ou principal)")
    p_val.add_argument("--estrito", action="store_true", help="recusa validador igual ao executor (padrao: sombra)")
    p_val.add_argument("--ledger", default="")
    p_val.set_defaults(func=cmd_validate)

    p_context = sub.add_parser("context")
    p_context.add_argument("--id", required=True)
    p_context.set_defaults(func=cmd_context)

    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        result = args.func(args)
    except espinha.Recusa as exc:
        result = exc.como_json()
    except Exception as exc:  # noqa: BLE001 - fronteira: nunca deixa crua
        result = _err(f"erro interno: {exc}", regra="erro_interno")
    sys.stdout.write(json.dumps(result, ensure_ascii=False))
    sys.stdout.write("\n")
    return 0 if result.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
