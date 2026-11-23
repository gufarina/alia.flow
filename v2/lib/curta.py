"""curta.py - `alia task curta` (L95): faixa curta para mudanca PEQUENA de TEXTO.

Abre a Task (faixa "curta"), aplica a insercao/troca, CONFERE MECANICAMENTE, grava o veredito no ledger
(ator `script:curta`) e fecha. A sessao nunca aprova o proprio trabalho: nao existe --veredito, o
veredito sai so da conferencia. Se a conferencia falha, o original e restaurado e o comando sai 1.
So biblioteca padrao; reaproveita a validacao do open (task.cmd_open) e o _is_kernel_path do dispatch.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os

import espinha
import ledger
import paths

EXT_TEXTO = (".md", ".txt")  # lista BRANCA: o resto e codigo, dado ou desconhecido
MAX_LINHAS = 20
ATOR = "script:curta"


def _e_kernel(caminho: str) -> bool:
    spec = importlib.util.spec_from_file_location("dispatch_curta", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hooks", "dispatch.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)  # type: ignore[union-attr]
    return bool(mod.is_kernel_path(caminho, paths.studio_root()))


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _planejar(original: str, depois_de: str, troca: str, novo: str) -> tuple[str, str, str]:
    """(texto_final, ancora, modo). Recusa se a ancora nao aparece exatamente 1 vez."""
    ancora = troca or depois_de
    n = original.count(ancora)
    if n != 1:
        raise espinha.Recusa("ancora_nao_unica", f"a ancora/trecho precisa aparecer exatamente 1 vez (apareceu {n})", ocorrencias=n)
    if troca:
        if len(troca.splitlines()) > MAX_LINHAS:
            raise espinha.Recusa("troca_longa", f"trecho trocado com mais de {MAX_LINHAS} linhas: use o caminho completo")
        return original.replace(troca, novo, 1), ancora, "troca"
    i = original.index(ancora) + len(ancora)
    nl = "\r\n" if "\r\n" in original else "\n"
    # insere o texto novo em linha propria logo depois da linha ancora
    resto = original[i:]
    if resto.startswith(nl):
        i += len(nl)
        return original[:i] + novo.rstrip("\r\n") + nl + original[i:], ancora, "depois_de"
    if resto == "":
        return original + nl + novo.rstrip("\r\n") + nl, ancora, "depois_de"
    return original[:i] + nl + novo.rstrip("\r\n") + original[i:], ancora, "depois_de"


def conferir(original: str, final: str, ancora: str, novo: str, modo: str) -> str | None:
    """Conferencia mecanica. Devolve o motivo da falha ou None. O texto novo aparece 1 vez no lugar certo e
    todo o resto do arquivo e byte a byte o original."""
    novo_c = novo.rstrip("\r\n") if modo == "depois_de" else novo
    if final.count(novo_c) != original.count(novo_c) + 1:
        return "texto novo nao entrou exatamente 1 vez no arquivo final"
    i = original.index(ancora)
    if modo == "troca":
        if final != original[:i] + novo + original[i + len(ancora):]:
            return "o resto do arquivo difere do original"
        return None
    j = i + len(ancora)
    if not final.startswith(original[:j]):
        return "o inicio do arquivo difere do original"
    cauda = original[j:]
    if not final.endswith(cauda):
        return "o fim do arquivo difere do original"
    meio = final[j:len(final) - len(cauda)] if cauda else final[j:]
    if meio.strip("\r\n") != novo_c:
        return "o texto novo nao esta logo depois da ancora"
    return None


def curta(a: argparse.Namespace, state: str, led: str) -> dict:
    import task as task_cli  # bin/task.py (open/close: uma so regra)

    caminho = os.path.abspath(a.arquivo)
    if not os.path.isfile(caminho):
        raise espinha.Recusa("arquivo_inexistente", "arquivo nao existe", arquivo=a.arquivo)
    if os.path.splitext(caminho)[1].lower() not in EXT_TEXTO:
        raise espinha.Recusa("curta_so_texto", "so .md e .txt na faixa curta: use o caminho completo (5 passos)", arquivo=a.arquivo)
    if bool(a.depois_de) == bool(a.troca):
        raise espinha.Recusa("uso_invalido", "informe exatamente um entre --depois-de e --troca")
    if _e_kernel(caminho):
        raise espinha.Recusa("kernel_protegido", "caminho de kernel protegido: use o caminho completo", arquivo=a.arquivo)
    with open(a.texto_arquivo, "r", encoding="utf-8-sig") as fh:
        novo = fh.read()
    if not novo.strip():
        raise espinha.Recusa("texto_vazio", "texto novo vazio")
    if len(novo.rstrip("\r\n").splitlines()) > MAX_LINHAS:
        raise espinha.Recusa("texto_longo", f"texto novo com mais de {MAX_LINHAS} linhas: use o caminho completo")
    if not (a.motivo or "").strip():
        raise espinha.Recusa("uso_invalido", "--motivo e obrigatorio")
    with open(caminho, "rb") as fh:
        bruto = fh.read()
    original = bruto.decode("utf-8")
    final, ancora, modo = _planejar(original, a.depois_de, a.troca, novo)

    brief = {"client": a.client, "project": a.project, "objetivo": a.motivo.strip(), "paths": a.arquivo,
             "consumidor": "operador (texto ditado)", "destino": "interno",
             "exemplo_falha": "texto aplicado no lugar errado ou arquivo alterado alem do pedido"}
    r = task_cli.cmd_open(argparse.Namespace(state=state, brief=json.dumps(brief, ensure_ascii=False), session=a.session,
                                             ledger=led, studio_root=""))
    if not r.get("ok"):
        raise espinha.Recusa(r.get("regra", "brief_invalido"), r.get("error", "open recusado"),
                             **{k: v for k, v in r.items() if k not in ("ok", "regra", "error")})
    tid = r["task"]["id"]
    task_cli.cmd_faixa(argparse.Namespace(state=state, id=tid, faixa="curta", ledger=led))

    def _desfazer(motivo: str, regra: str, veredito_gravado: bool = False) -> None:
        with open(caminho, "wb") as fh:
            fh.write(bruto)
        if veredito_gravado:  # o PASS gravado nao pode ficar orfao
            ledger.append_event(led, {"event": "curta_desfeito", "task_id": tid, "ator": ATOR, "motivo": motivo})
        task_cli.cmd_retire(argparse.Namespace(state=state, id=tid, motivo="abandonada", nota=motivo))
        raise espinha.Recusa(regra, motivo, task=tid)

    with open(caminho, "wb") as fh:
        fh.write(final.encode("utf-8"))
    with open(caminho, "rb") as fh:
        depois = fh.read()
    falha = conferir(original, depois.decode("utf-8"), ancora, novo, modo)
    if falha:
        _desfazer(falha, "conferencia_falhou")
    ledger.append_event(led, {"event": "curta_veredito", "task_id": tid, "veredito": "PASS", "ator": ATOR,
                         "arquivo": caminho, "hash_antes": _sha(bruto), "hash_depois": _sha(depois), "modo_aplicacao": modo})
    ator_anterior = ledger.ATOR_CORRENTE
    ledger.ATOR_CORRENTE = ATOR
    try:
        c = task_cli.cmd_close(argparse.Namespace(state=state, id=tid, artifact=caminho, veredito="PASS", root_cause="",
                                                  criterio_reprovado="", ledger=led, studio_root="", licao=a.licao))
    finally:
        ledger.ATOR_CORRENTE = ator_anterior
    if not c.get("ok"):
        _desfazer(f"close recusado: {c.get('error')}", c.get("regra", "close_recusado"), veredito_gravado=True)
    return {"ok": True, "task": tid, "arquivo": caminho, "veredito": "PASS", "ator": ATOR,
            "hash_antes": _sha(bruto), "hash_depois": _sha(depois)}
