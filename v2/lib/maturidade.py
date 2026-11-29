#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""maturidade.py - medidor de PRONTIDAO do produto de cada Client (TASK-1144, E2; desenho em
artifacts/prontidao-2026-11-28/lattice-mecanismo.md, secoes 2 e 3).

O nivel (0 a 4) e CALCULADO rodando a prova de cada parte, nunca digitado. Prova que nao rodou nao
passou; exit 0 sem evidencia nao sobe nivel. So biblioteca padrao, UTF-8 explicito.

Formato: registro e aceites em JSON (o motor nao tem leitor de yaml em v2/lib, e escrever um subconjunto
de yaml a mao seria superficie de erro numa trava de seguranca; JSON e lido pela stdlib sem ambiguidade).

Arquivos (clients/<id>/docs/): maturidade.json (fonte), aceites-ceo.json (aceites e dispensas, leitura
apenas aqui), .maturidade-medida.json (resultado, campos FECHADOS), .maturidade-base.json (catraca).
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import urllib.request
import urllib.error
from datetime import date, datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frescor as _fr  # noqa: E402  (so para ler o codePath do client.md: mesmo gatilho do frescor)
import aceite_ceo as _ac  # noqa: E402  (L100: aceite so vale com citacao conferida no transcript)
import prontidao_blocos as _pb  # noqa: E402  (E7a: executores de banco e isolamento, bloco 7)

VERSAO_MEDIDOR = "1"
DIAS_MEDICAO_VELHA = 7
NIVEL_MAX = 4
EXIGIDO_BLOQUEANTE = 4
EXIGIDO_NAO_BLOQUEANTE = 2
BLOCOS = ("b1", "b2", "b3", "b4", "b5", "b6", "b7")  # 2.8: os 7 blocos padrao
TIMEOUT_PROVA = 120
ARQ_REGISTRO, ARQ_ACEITES = "maturidade.json", "aceites-ceo.json"
ARQ_MEDIDA, ARQ_BASE = ".maturidade-medida.json", ".maturidade-base.json"
ID_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,63}$")

# lista FECHADA de campos do resultado (3.3): nada fora daqui entra no JSON gravado
CAMPOS_RAIZ = ("versao_medidor", "data", "nivel_produto", "pior_parte", "bloqueiam", "aceite_ceo", "partes")
CAMPOS_PARTE = ("parte", "nivel", "exigido", "bloqueia", "provas")
CAMPOS_PROVA = ("nivel", "veredito", "http_status", "testes_executados", "testes_falhos", "commit",
                "bancos_distintos", "tabelas_sem_rls", "codigo", "rotas_sem_parte", "promessas_sem_nivel4")
VEREDITOS_PROVA = ("passou", "falhou", "inexecutavel")

TIPOS_ACEITE = ("lancamento", "mudanca_bloqueio", "dispensa_bloco")


class RegistroInvalido(Exception):
    pass


# ---------------------------------------------------------------- executores de prova
# PONTO DE EXTENSAO (E7): cada tipo de prova mapeia para um executor `f(prova, cwd) -> dict de evidencia`
# com a chave "ok" (bool). Tipo fora deste dicionario, ou executor que levanta Inexecutavel, vira
# veredito "inexecutavel" (exit 3). Os tipos de banco (bloco 3 e 4), credencial e jornada entram aqui na E7.
class Inexecutavel(Exception):
    pass


def _parse_testes(out: str) -> tuple[int, int]:
    """(executados, falhos) lidos da saida do runner; (0, 0) se nao reconhece o formato."""
    m = re.search(r"Ran (\d+) tests?", out)
    if m:
        falhos = 0
        f = re.search(r"FAILED \(([^)]*)\)", out)
        if f:
            falhos = sum(int(n) for n in re.findall(r"=(\d+)", f.group(1)))
        return int(m.group(1)), falhos
    m = re.search(r"Tests:\s+(?:(\d+) failed, )?(?:\d+ skipped, )?(?:(\d+) passed, )?(\d+) total", out)
    if m:
        return int(m.group(3)), int(m.group(1) or 0)
    passou = re.search(r"(\d+) passed", out)
    falhou = re.search(r"(\d+) failed", out)
    erro = re.search(r"(\d+) errors?\b", out)
    p, f, e = (int(x.group(1)) if x else 0 for x in (passou, falhou, erro))
    return p + f + e, f + e


def _exec_teste(prova: dict, cwd: str) -> dict:
    cmd = prova.get("cmd")
    if not isinstance(cmd, str) or not cmd.strip():
        raise Inexecutavel("cmd ausente")
    if not cwd or not os.path.isdir(cwd):
        raise Inexecutavel("cwd inexistente")
    try:
        proc = subprocess.run(cmd, shell=True, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              timeout=int(prova.get("timeout", TIMEOUT_PROVA)))
    except (subprocess.TimeoutExpired, OSError, ValueError):
        raise Inexecutavel("nao rodou")
    ex, falhos = _parse_testes(proc.stdout.decode("utf-8", "replace"))
    # 2.5: exit 0 sem evidencia (0 testes) NAO sobe nivel
    return {"ok": proc.returncode == 0 and ex > 0 and falhos == 0,
            "testes_executados": ex, "testes_falhos": falhos}


def _exec_http(prova: dict, cwd: str) -> dict:
    metodo = str(prova.get("metodo", "GET")).upper()
    url = prova.get("url")
    if metodo not in ("GET", "HEAD") or not isinstance(url, str) or not url.startswith(("http://", "https://")):
        raise Inexecutavel("verbo ou url fora da lista fechada")
    esperado = int(prova.get("status", 200))
    try:
        req = urllib.request.Request(url, method=metodo)
        with urllib.request.urlopen(req, timeout=int(prova.get("timeout", 20))) as resp:
            status, corpo = resp.status, resp.read(1) if metodo == "GET" else b"x"
    except urllib.error.HTTPError as e:
        status, corpo = e.code, b""
    except (urllib.error.URLError, OSError, ValueError):
        raise Inexecutavel("sem resposta")
    return {"ok": status == esperado and len(corpo) > 0, "http_status": status}


EXECUTORES = {"teste": _exec_teste, "http": _exec_http}
EXECUTORES.update(_pb.executores())  # E7a: banco (bloco 3) e isolamento (bloco 4); driver atras do adaptador


# ---------------------------------------------------------------- leitura
def _json(path: str):
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def _docs(root: str, client: str) -> str:
    return os.path.join(root, "clients", client, "docs")


def ler_aceites_detalhe(docs: str) -> tuple[list[dict], int, list[str]]:
    """(validos, n_ignorados, datas 'verificado na escrita'). Valido = bem formado (tipo conhecido, alvo,
    citacao, data) E conferido de novo contra o transcript da sessao (L100). Sem session/sha256, ou citacao
    que nao esta mais no transcript: INVALIDO, ignorado. Transcript apagado: vale, marcado 'escrita'."""
    p = os.path.join(docs, ARQ_ACEITES)
    if not os.path.isfile(p):
        return [], 0, []
    try:
        brutos = _json(p).get("aceites", [])
    except (OSError, ValueError, AttributeError):
        return [], 0, []
    ok, ignorados, na_escrita = [], 0, []
    for a in brutos if isinstance(brutos, list) else []:
        if not (isinstance(a, dict) and a.get("tipo") in TIPOS_ACEITE and str(a.get("alvo", "")).strip()
                and str(a.get("citacao", "")).strip() and str(a.get("data", "")).strip()):
            continue  # mal formado: ja era ignorado antes
        v = _ac.verificar(a)
        if v == "invalido":
            ignorados += 1
            continue
        if v == "escrita":
            na_escrita.append(str(a["data"]))
        ok.append(a)
    return ok, ignorados, na_escrita


def ler_aceites(docs: str) -> list[dict]:
    return ler_aceites_detalhe(docs)[0]


def info_aceites(docs: str) -> str:
    _, ign, esc = ler_aceites_detalhe(docs)
    partes = []
    if ign:
        partes.append(f"{ign} aceite(s) ignorado(s) por citação não conferida")
    if esc:
        partes.append("aceite verificado na escrita em " + ", ".join(sorted(set(esc))) + " (transcript indisponível)")
    return " | ".join(partes)


def registrar_aceite(root: str, client: str, tipo: str, alvo: str, motivo: str, citacao: str, session: str,
                     base: str | None = None) -> tuple[bool, str]:
    """Porta unica de escrita de aceite. So grava se a citacao esta num texto digitado pelo operador."""
    if not ID_RE.match(client or "") or tipo not in TIPOS_ACEITE:
        return False, "client ou tipo invalido (tipos: " + ", ".join(TIPOS_ACEITE) + ")"
    if not all(str(x or "").strip() for x in (alvo, motivo, citacao)):
        return False, "alvo, motivo e citacao sao obrigatorios"
    path = _ac.transcript_da_sessao(session, base)
    if path is None:
        return False, "transcript da sessao nao encontrado: aceite nao gravado"
    shas = _ac.achar_citacao(path, citacao)
    if not shas:
        return False, "citacao nao aparece literalmente numa mensagem digitada pelo operador: aceite nao gravado"
    docs = _docs(root, client)
    p = os.path.join(docs, ARQ_ACEITES)
    try:
        atual = _json(p).get("aceites", []) if os.path.isfile(p) else []
    except (OSError, ValueError, AttributeError):
        return False, "aceites-ceo.json ilegivel: aceite nao gravado"
    atual = atual if isinstance(atual, list) else []
    atual.append({"tipo": tipo, "alvo": alvo.strip(), "motivo": motivo.strip(), "citacao": citacao.strip(),
                  "data": date.today().isoformat(), "session": session, "sha256": shas[0]})
    os.makedirs(docs, exist_ok=True)
    _grava(p, {"aceites": atual})
    import ledger as _led
    import paths as _pa
    _led.append_event(_pa.ledger_path(), {"event": "aceite_registrado", "client": client, "tipo": tipo,
                                          "alvo": alvo.strip(), "session": session, "sha256": shas[0]})
    return True, f"aceite {tipo}/{alvo.strip()} gravado (sha256 {shas[0][:12]})"


def _aceitou(aceites: list[dict], tipo: str, alvo: str) -> bool:
    return any(a["tipo"] == tipo and a["alvo"] == alvo for a in aceites)


def _agente_existe(root: str, client: str, dono: str) -> bool:
    base = os.path.join(root, "clients", client, "squad", "agents", dono)
    return os.path.isfile(base + ".yaml") or os.path.isfile(base + ".md")


def validar_registro(root: str, client: str, reg) -> list[dict]:
    """Normaliza as partes ou levanta RegistroInvalido (campo faltando, dono inexistente, id duplicado)."""
    if not isinstance(reg, dict) or not isinstance(reg.get("partes"), list) or not reg["partes"]:
        raise RegistroInvalido("sem lista de partes")
    vistos, partes = set(), []
    for p in reg["partes"]:
        if not isinstance(p, dict):
            raise RegistroInvalido("parte mal formada")
        pid = p.get("id")
        if not isinstance(pid, str) or not ID_RE.match(pid) or pid in vistos:
            raise RegistroInvalido("id de parte invalido ou repetido")
        vistos.add(pid)
        dono = p.get("dono")
        if not isinstance(dono, str) or not ID_RE.match(dono) or not _agente_existe(root, client, dono):
            raise RegistroInvalido(f"dono inexistente na parte {pid}")
        if not isinstance(p.get("bloqueia"), bool):
            raise RegistroInvalido(f"campo bloqueia faltando na parte {pid}")
        exigido = p.get("exigido", EXIGIDO_BLOQUEANTE if p["bloqueia"] else EXIGIDO_NAO_BLOQUEANTE)
        if not isinstance(exigido, int) or isinstance(exigido, bool) or not 0 <= exigido <= NIVEL_MAX:
            raise RegistroInvalido(f"exigido invalido na parte {pid}")
        provas = p.get("provas")
        if not isinstance(provas, dict):
            raise RegistroInvalido(f"provas faltando na parte {pid}")
        # 2.7: portao de deploy. exposta (default true) e publicar_exige (default = exigido)
        exposta = p.get("exposta", True)
        pub = p.get("publicar_exige", exigido)
        if not isinstance(exposta, bool) or not isinstance(pub, int) or isinstance(pub, bool) \
                or not 0 <= pub <= NIVEL_MAX:
            raise RegistroInvalido(f"exposta ou publicar_exige invalido na parte {pid}")
        apoio = p.get("apoio", [])
        if not isinstance(apoio, list) or any(not isinstance(a, str) or not ID_RE.match(a) or a == dono
                                              or not _agente_existe(root, client, a) for a in apoio):
            raise RegistroInvalido(f"apoio invalido na parte {pid}")
        desde = p.get("bloqueio_desde")
        if desde is not None:
            try:
                datetime.strptime(str(desde), "%Y-%m-%d")
            except ValueError:
                raise RegistroInvalido(f"bloqueio_desde invalido na parte {pid}")
        partes.append({"id": pid, "dono": dono, "bloqueia": p["bloqueia"], "exigido": exigido, "provas": provas,
                       "exposta": exposta, "publicar_exige": pub, "apoio": apoio, "bloqueio_desde": desde})
    return partes


# ---------------------------------------------------------------- prova e calculo
def _commit(cwd: str) -> str | None:
    try:
        out = subprocess.run(["git", "rev-parse", "HEAD"], cwd=cwd, stdout=subprocess.PIPE,
                             stderr=subprocess.DEVNULL, timeout=10).stdout.decode("ascii", "ignore").strip()
    except (OSError, subprocess.TimeoutExpired):
        return None
    return out if re.fullmatch(r"[0-9a-f]{40}", out) else None


def _rodar_prova(prova, cwd: str) -> dict:
    """Uma prova -> registro fechado de evidencia (CAMPOS_PROVA sem 'nivel')."""
    ev = {"veredito": "inexecutavel"}
    tipo = prova.get("tipo") if isinstance(prova, dict) else None
    exec_ = EXECUTORES.get(tipo)
    if exec_ is None:
        return ev
    try:
        r = exec_(prova, cwd)
    except _pb.ErroProva as e:  # erro bruto ja virou codigo; nada de texto livre
        ev["codigo"] = e.args[0]
        return ev
    except Inexecutavel:
        return ev
    ev["veredito"] = "passou" if r.get("ok") else "falhou"
    for k in ("http_status", "testes_executados", "testes_falhos", "bancos_distintos", "tabelas_sem_rls",
              "rotas_sem_parte", "promessas_sem_nivel4"):
        if k in r:
            ev[k] = r[k]
    if r.get("codigo") in _pb.CODIGOS:
        ev["codigo"] = r["codigo"]
    return ev


def _lista(v) -> list:
    return v if isinstance(v, list) else [v]


def medir_parte(parte: dict, cwd: str) -> dict:
    """Nivel = maior N com provas 1..N todas passando. Para na primeira que nao passa."""
    nivel, provas_out = 0, []
    for n in range(1, NIVEL_MAX + 1):
        defs = parte["provas"].get(str(n))
        if defs is None:
            break  # sem prova registrada para o nivel: nao sobe
        ok_nivel = True
        for d in _lista(defs):
            ev = _rodar_prova(d, cwd)
            ev["nivel"] = n
            provas_out.append(ev)
            if ev["veredito"] != "passou":
                ok_nivel = False
                break
        if not ok_nivel:
            break
        nivel = n
    return {"parte": parte["id"], "nivel": nivel, "exigido": parte["exigido"], "bloqueia": parte["bloqueia"],
            "provas": provas_out}


def _bloco_out(bid: str, nivel: int, provas: list) -> dict:
    return {"parte": "bloco-" + bid, "nivel": nivel, "exigido": NIVEL_MAX, "bloqueia": True, "provas": provas}


def medir_bloco(bid: str, reg_blocos, aceites: list[dict], cwd: str, anteriores: dict | None = None,
                ids_partes: set | None = None, niveis: dict | None = None) -> dict | None:
    """Bloco padrao: passa (nivel 4) ou nao (0). Dispensa so vale com aceite; senao e ignorada.
    Devolve None se dispensado COM aceite (fora da conta). Sem prova registrada: PROVA INEXECUTAVEL
    (nenhum bloco passa sem evidencia). b4 depende do b3, se medido, ter passado (`anteriores`; b3 dispensado com aceite nao entra); b7 mede rotas e promessas."""
    b = reg_blocos.get(bid) if isinstance(reg_blocos, dict) else None
    b = b if isinstance(b, dict) else {}
    if b.get("dispensado") is True and _aceitou(aceites, "dispensa_bloco", bid):
        return None
    if bid == "b4" and "b3" in (anteriores or {}) and anteriores["b3"]["nivel"] != NIVEL_MAX:
        # sem banco separado provado, o teste de isolamento seria teste em Production (cipher F4)
        return _bloco_out(bid, 0, [{"nivel": NIVEL_MAX, "veredito": "falhou", "codigo": "depende_bloco_3"}])
    if bid == "b7" and b.get("prova") is None:
        ev = {"nivel": NIVEL_MAX, "veredito": "inexecutavel"}
        try:
            r = _pb.medir_superficie(b, ids_partes or set(), niveis or {})
            ev["veredito"] = "passou" if r["ok"] else "falhou"
            ev.update({k: r[k] for k in ("rotas_sem_parte", "promessas_sem_nivel4")})
            if r["codigo"]:
                ev["codigo"] = r["codigo"]
        except _pb.ErroProva as e:
            ev["codigo"] = e.args[0]
        return _bloco_out(bid, NIVEL_MAX if ev["veredito"] == "passou" else 0, [ev])
    prova = b.get("prova")
    if prova is None:
        return _bloco_out(bid, 0, [{"nivel": NIVEL_MAX, "veredito": "inexecutavel", "codigo": "prova_ausente"}])
    provas, ok = [], True
    for d in _lista(prova):
        ev = _rodar_prova(d, cwd)
        ev["nivel"] = NIVEL_MAX
        provas.append(ev)
        if ev["veredito"] != "passou":
            ok = False
            break
    return {"parte": "bloco-" + bid, "nivel": NIVEL_MAX if ok else 0, "exigido": NIVEL_MAX, "bloqueia": True,
            "provas": provas}


def _bloqueia_aberto(p: dict) -> bool:
    return p["bloqueia"] and p["nivel"] < p["exigido"]


def sintetizar(medidas: list[dict], blocos_falham: bool, aceites: list[dict]) -> dict:
    """Resultado fechado (3.3). Produto = pior parte que bloqueia; bloco falho limita o produto a 3."""
    bloq = [m for m in medidas if m["bloqueia"]]
    pior = min(bloq, key=lambda m: m["nivel"]) if bloq else None
    nivel = pior["nivel"] if pior else 0
    if blocos_falham:
        nivel = min(nivel, NIVEL_MAX - 1)
    abertas = [m for m in medidas if _bloqueia_aberto(m)]
    pior_aberta = min(abertas, key=lambda m: m["nivel"]) if abertas else pior
    return {"versao_medidor": VERSAO_MEDIDOR, "data": date.today().isoformat(), "nivel_produto": nivel,
            "pior_parte": pior_aberta["parte"] if pior_aberta else None, "bloqueiam": len(abertas),
            "aceite_ceo": any(a["tipo"] == "lancamento" for a in aceites), "partes": medidas}


def so_campos_fechados(res: dict) -> dict:
    """Filtro final de gravacao: descarta qualquer chave fora das listas fechadas."""
    partes = []
    for p in res["partes"]:
        provas = [{k: pr[k] for k in CAMPOS_PROVA if k in pr} for pr in p["provas"]]
        partes.append({**{k: p[k] for k in CAMPOS_PARTE if k in p and k != "provas"}, "provas": provas})
    return {**{k: res[k] for k in CAMPOS_RAIZ if k in res and k != "partes"}, "partes": partes}


# ---------------------------------------------------------------- catraca (.maturidade-base.json)
def violacoes_de_base(base, partes: list[dict], aceites: list[dict]) -> list[str]:
    """Mudanca de bloqueio sem aceite (2.6): true->false, exigido que baixa, parte bloqueante apagada,
    contagem de partes bloqueantes que cai. Cada uma pede aceite tipo mudanca_bloqueio com alvo = id."""
    if not isinstance(base, dict) or not isinstance(base.get("bloqueantes"), dict):
        return []
    atual = {p["id"]: p for p in partes}
    out = []
    for pid, b in base["bloqueantes"].items():
        p = atual.get(pid)
        if p is None:
            quebra = "parte bloqueante apagada"
        elif not p["bloqueia"]:
            quebra = "bloqueia true->false"
        elif isinstance(b, dict) and p["exigido"] < b.get("exigido", 0):
            quebra = "exigido baixou"
        else:
            continue
        if not _aceitou(aceites, "mudanca_bloqueio", pid):
            out.append(f"{quebra}: {pid}")
    n_atual = sum(1 for p in partes if p["bloqueia"])
    if n_atual < len(base["bloqueantes"]) and not out and not all(
            _aceitou(aceites, "mudanca_bloqueio", pid) for pid in base["bloqueantes"] if pid not in atual):
        out.append("contagem de partes bloqueantes caiu")
    return out


def _nova_base(partes: list[dict]) -> dict:
    return {"bloqueantes": {p["id"]: {"exigido": p["exigido"]} for p in partes if p["bloqueia"]}}


def _grava(path: str, obj) -> None:
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(obj, fh, ensure_ascii=False, indent=2)
        fh.write("\n")


# ---------------------------------------------------------------- por Client
def _saida(exit_: int, veredito: str, linha: str, resultado: dict | None = None) -> dict:
    return {"exit": exit_, "veredito": veredito, "linha": linha, "resultado": resultado}


def medida_idade_dias(medida: dict) -> int | None:
    try:
        return (date.today() - datetime.strptime(medida["data"], "%Y-%m-%d").date()).days
    except (KeyError, ValueError, TypeError):
        return None


def linha_humana(client: str, r: dict) -> str:
    n = r["nivel_produto"]
    if r["bloqueiam"]:
        nb = sum(1 for p in r["partes"] if _bloqueia_aberto(p) and str(p["parte"]).startswith("bloco-"))
        cont = (f"{r['bloqueiam'] - nb} partes + {nb} blocos bloqueiam" if nb else f"{r['bloqueiam']} bloqueiam")
        ni = sum(1 for p in r["partes"] for pr in p.get("provas", []) if pr.get("veredito") == "inexecutavel")
        if ni:  # exit 3 nao esconde os bloqueios reais: nivel, pior parte, contagens e provas que nao rodaram
            cont += f" | {ni} provas inexecutáveis"
        return (f"[PRODUTO COM BLOQUEIO] {client}: {n}/4 | pior: {r['pior_parte']} | {cont} | "
                f"medido {r['data']} | aceite CEO: {'sim' if r['aceite_ceo'] else 'não'}")
    return f"OK {client}: {n}/4 | medido {r['data']}"


def _veredito_de(r: dict) -> int:
    """Exit pelo conteudo medido: 3 (inexecutavel) > 1 (bloqueio aberto) > 0."""
    if any(pr["veredito"] == "inexecutavel" for p in r["partes"] for pr in p["provas"]):
        return 3
    return 1 if r["bloqueiam"] else 0


def _saida_medida(client: str, r: dict) -> dict:
    """Saida de uma medida: exit 3 distingue CREDENCIAL COM ESCRITA de PROVA INEXECUTAVEL (codigos fechados)."""
    ex = _veredito_de(r)
    if ex == 3:
        escrita = any(pr.get("codigo") == "credencial_com_escrita" for p in r["partes"] for pr in p["provas"])
        nome = "CREDENCIAL COM ESCRITA" if escrita else "PROVA INEXECUTAVEL"
        if not escrita and r["bloqueiam"]:
            return _saida(3, nome, linha_humana(client, r), r)
        return _saida(3, nome, f"[{nome}] {client}: " + ("papel de prontidao com privilegio de escrita"
                      if escrita else "prova nao rodou (sem credencial, driver ou prova), nao conta como passou"), r)
    return _saida(ex, "MEDIDO", linha_humana(client, r), r)


def _sonda_credenciais(partes_reg: dict, env=None, adaptador=None) -> bool:
    """--check: com credencial no ambiente, sonda de novo o catalogo (so leitura) e devolve True se algum papel
    tem privilegio de escrita. Sem variavel injetada, nada a sondar (vale a medida gravada)."""
    env = os.environ if env is None else env
    blocos = partes_reg.get("blocos", {}) if isinstance(partes_reg, dict) else {}
    for b in blocos.values():
        for d in _lista(b.get("prova")) if isinstance(b, dict) and b.get("prova") is not None else []:
            if not (isinstance(d, dict) and d.get("tipo") in ("banco", "isolamento")):
                continue
            for chave in ("env_prod", "env_preview"):
                nome = d.get(chave)
                if isinstance(nome, str) and _pb.NOME_CRED_RE.match(nome) and (env.get(nome) or "").strip():
                    try:
                        _pb.sondar_escrita(adaptador or _pb.ADAPTADOR, env[nome].strip())
                    except _pb.ErroProva as e:
                        if e.args[0] == "credencial_com_escrita":
                            return True
    return False


def avaliar_client(root: str, client: str, check: bool = False) -> dict:
    """check=False: roda as provas, grava .maturidade-medida.json. check=True: nao roda prova nenhuma, valida
    o registro e a catraca e le a medida gravada (2 se ausente ou velha)."""
    cdir = os.path.join(root, "clients", client)
    cp = _fr._codepath(os.path.join(cdir, "client.md"))
    if not cp:
        return _saida(0, "SEM_CODIGO", f"SEM_CODIGO {client}: sem codePath, prontidao nao se aplica")
    docs = _docs(root, client)
    try:
        reg = _json(os.path.join(docs, ARQ_REGISTRO))
        partes = validar_registro(root, client, reg)
    except (OSError, ValueError):
        return _saida(2, "REGISTRO INVALIDO", f"[REGISTRO INVALIDO] {client}: {ARQ_REGISTRO} ausente ou ilegivel")
    except RegistroInvalido as e:
        return _saida(2, "REGISTRO INVALIDO", f"[REGISTRO INVALIDO] {client}: {e}")
    if not any(p["bloqueia"] for p in partes):
        return _saida(2, "REGISTRO INVALIDO", f"[REGISTRO INVALIDO] {client}: nenhuma parte bloqueante")

    aceites = ler_aceites(docs)
    info = info_aceites(docs)

    def _fim(saida: dict) -> dict:
        if info:
            saida["linha"] += " | " + info
        return saida
    base_p = os.path.join(docs, ARQ_BASE)
    try:
        base = _json(base_p) if os.path.isfile(base_p) else None
    except (OSError, ValueError):
        base = None
    viol = violacoes_de_base(base, partes, aceites)
    if viol:
        return _fim(_saida(2, "MUDANCA DE BLOQUEIO SEM ACEITE",
                           f"[MUDANCA DE BLOQUEIO SEM ACEITE] {client}: {viol[0]}"))

    med_p = os.path.join(docs, ARQ_MEDIDA)
    if check:
        try:
            r = _json(med_p)
        except (OSError, ValueError):
            return _saida(2, "NAO MEDIDO", f"[NAO MEDIDO] {client}: sem medicao, rode prontidao.py --client {client}")
        idade = medida_idade_dias(r)
        if idade is None or idade > DIAS_MEDICAO_VELHA:
            return _saida(2, "NAO MEDIDO", f"[NAO MEDIDO] {client}: medicao velha ou ilegivel, refaca")
        r["aceite_ceo"] = any(a["tipo"] == "lancamento" for a in aceites)
        r["bloqueiam"] = sum(1 for p in r["partes"] if p["bloqueia"] and p["nivel"] < p["exigido"])
        if _sonda_credenciais(reg):
            return _fim(_saida(3, "CREDENCIAL COM ESCRITA",
                               f"[CREDENCIAL COM ESCRITA] {client}: papel de prontidao com privilegio de escrita", r))
        return _fim(_saida_medida(client, r))

    medidas = [medir_parte(p, cp if os.path.isabs(cp) else os.path.join(cdir, cp)) for p in partes]
    cwd = cp if os.path.isabs(cp) else os.path.join(cdir, cp)
    blocos_reg = reg.get("blocos", {}) if isinstance(reg, dict) else {}
    blocos, anteriores = [], {}
    ids = {p["id"] for p in partes}
    niveis = {m["parte"]: m["nivel"] for m in medidas}
    for bid in BLOCOS:
        b = medir_bloco(bid, blocos_reg, aceites, cwd, anteriores, ids, niveis)
        if b is not None:
            blocos.append(b)
            anteriores[bid] = b
    res = sintetizar(medidas + blocos, any(b["nivel"] < NIVEL_MAX for b in blocos), aceites)
    res = so_campos_fechados(res)
    c = _commit(cwd)
    for p in res["partes"]:
        if c and p["provas"]:
            p["provas"][-1]["commit"] = c
    os.makedirs(docs, exist_ok=True)
    _grava(med_p, res)
    _grava(base_p, _nova_base(partes))  # catraca: so chega aqui sem violacao nao aceita
    return _fim(_saida_medida(client, res))


# ---------------------------------------------------------------- E8: producao sem portao
TOKEN_ENV = "VERCEL_TOKEN_RO"  # token SOMENTE LEITURA, injetado pelo cofre (scripts/secret.ps1 -Use); nunca impresso
JANELA_PORTAO_S = 1800  # a implantacao sobe logo depois da aprovacao: ate 30 min conta como a mesma
API_VERCEL = "https://api.vercel.com/v6/deployments"


def _fetch_vercel(project_id: str, org_id: str | None, token: str) -> dict:
    """Unico acesso ao provedor: GET na API. Qualquer falha vira Inexecutavel."""
    url = f"{API_VERCEL}?projectId={project_id}&target=production&limit=20"
    if org_id and org_id.startswith("team_"):
        url += f"&teamId={org_id}"
    req = urllib.request.Request(url, method="GET", headers={"Authorization": "Bearer " + token})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, OSError, ValueError):
        raise Inexecutavel("sem resposta do provedor")


def pos_deploy(root: str, client: str, env: dict | None = None, fetch=None, ledger_path: str | None = None) -> dict:
    """Ultima implantacao de Production do provedor x deploy_aprovado do ledger. 0 coberta, 1 PRODUCAO SEM
    PORTAO, 3 prova inexecutavel (sem token, sem project.json, sem resposta). `fetch(project_id, org_id,
    token) -> dict` e injetavel (provas, sem rede)."""
    env = os.environ if env is None else env
    cp = _fr._codepath(os.path.join(root, "clients", client, "client.md"))
    if not cp:
        return _saida(0, "SEM_CODIGO", f"SEM_CODIGO {client}: sem codePath, pos-deploy nao se aplica")
    cp = cp if os.path.isabs(cp) else os.path.join(root, "clients", client, cp)
    inexec = _saida(3, "PROVA INEXECUTAVEL", f"[PROVA INEXECUTAVEL] {client}: pos-deploy nao rodou, producao nao conferida")
    token = (env.get(TOKEN_ENV) or "").strip()
    if not token:
        return inexec
    try:
        proj = _json(os.path.join(cp, ".vercel", "project.json"))
        pid, org = str(proj["projectId"]), proj.get("orgId")
        dados = (fetch or _fetch_vercel)(pid, org, token)
        deps = [d for d in dados["deployments"] if d.get("target") == "production"
                and d.get("state", d.get("readyState", "READY")) == "READY"]
        ultimo = max(deps, key=lambda d: d["created"]) if deps else None
    except (OSError, ValueError, KeyError, TypeError, Inexecutavel):
        return inexec
    if ultimo is None:
        return _saida(0, "SEM_IMPLANTACAO", f"OK {client}: sem implantacao de Production")
    criada = ultimo["created"] / 1000.0
    import ledger as _ledger
    import paths as _paths
    aprov = [e["ts"] for e in _ledger.read_events(ledger_path or _paths.ledger_path())
             if e.get("event") == "deploy_aprovado" and e.get("client") == client and isinstance(e.get("ts"), (int, float))]
    if any(t - 60 <= criada <= t + JANELA_PORTAO_S for t in aprov):
        return _saida(0, "COBERTA", f"OK {client}: ultima producao passou pelo portao")
    dia = datetime.fromtimestamp(criada).strftime("%Y-%m-%d")
    return _saida(1, "PRODUCAO SEM PORTAO",
                  f"[PRODUÇÃO SEM PORTÃO] {client}: implantação de {dia} não passou pelo portão")


# ---------------------------------------------------------------- E7a: aviso de abertura (L4) e fechamento (L1)
DIAS_BLOQUEIO_SEM_DONO = 1  # bloqueio aberto ha mais que isso sem dono do prazo vira alerta


def _dias_desde(valor, hoje: date) -> int | None:
    try:
        return (hoje - datetime.strptime(str(valor), "%Y-%m-%d").date()).days
    except (ValueError, TypeError):
        return None


def aviso_abertura(root: str, env: dict | None = None, fetch=None, hoje: date | None = None,
                   ledger_path: str | None = None) -> str:
    """Aviso do SessionStart. Barato: so le registro e medida GRAVADA, nunca roda prova. Por Client com
    docs/maturidade.json: bloqueio aberto, medida ausente/velha, alerta de bloqueio com mais de 1 dia (campo
    bloqueio_desde) e, se ha VERCEL_TOKEN_RO no ambiente, o resultado de pos_deploy. Tudo em dia = ''."""
    env = os.environ if env is None else env
    hoje = hoje or date.today()
    base = os.path.join(root, "clients")
    try:
        nomes = sorted(os.listdir(base))
    except OSError:
        return ""
    saida = []
    for cid in nomes:
        docs = _docs(root, cid)
        if cid.startswith("_") or not ID_RE.match(cid) or not os.path.isfile(os.path.join(docs, ARQ_REGISTRO)):
            continue
        try:
            reg = _json(os.path.join(docs, ARQ_REGISTRO))
        except (OSError, ValueError):
            saida.append(f"[PRODUTO COM BLOQUEIO] {cid}: registro de prontidão ilegível")
            continue
        try:
            medida = _json(os.path.join(docs, ARQ_MEDIDA))
            idade = _dias_desde(medida["data"], hoje)
            abertas = [p for p in medida["partes"] if p["bloqueia"] and p["nivel"] < p["exigido"]]
        except (OSError, ValueError, KeyError, TypeError):
            medida, idade, abertas = None, None, []
        if medida is None or idade is None or idade > DIAS_MEDICAO_VELHA:
            saida.append(f"[PRODUTO COM BLOQUEIO] {cid}: NÃO MEDIDO ("
                         + ("sem medição" if idade is None else f"medição de {idade} dias") + ")")
        elif abertas:
            r = dict(medida, bloqueiam=len(abertas))
            saida.append(linha_humana(cid, r) + f" | medição de {idade} dia(s)")
        try:
            donos = {p["id"]: p for p in reg["partes"] if isinstance(p, dict)}
            for p in abertas:
                if p["parte"] not in donos:
                    continue  # bloco padrao: sem bloqueio_desde proprio
                dias = _dias_desde(donos[p["parte"]].get("bloqueio_desde"), hoje)
                if dias is None:
                    saida.append(f"  ALERTA {cid}: bloqueio de {p['parte']} sem bloqueio_desde (sem prazo nem dono do prazo)")
                elif dias > DIAS_BLOQUEIO_SEM_DONO:
                    saida.append(f"  ALERTA {cid}: {p['parte']} bloqueada há {dias} dias (dono {donos[p['parte']].get('dono')})")
        except (KeyError, TypeError, AttributeError):
            pass
        if (env.get(TOKEN_ENV) or "").strip():
            try:
                pd = pos_deploy(root, cid, env, fetch, ledger_path)
                if pd["exit"] != 0:
                    saida.append(pd["linha"])
            except Exception:  # noqa: BLE001 - aviso nunca prende a sessao
                pass
    return "\n".join(saida)


def gate_fechamento(root: str, client: str) -> dict:
    """L1: Client com docs/maturidade.json roda --check e --claims no fechamento. exit 2 ou 3 do --check impede
    o PASS (`bloqueia` True); exit 1 (ou claim LANCADO sem mapa) deixa fechar e devolve a linha. Client sem
    registro ou sem codePath: aplica False (sem mudanca)."""
    if not os.path.isfile(os.path.join(_docs(root, client), ARQ_REGISTRO)):
        return {"aplica": False, "bloqueia": False, "exit": 0, "linhas": []}
    r = avaliar_client(root, client, check=True)
    if r["veredito"] == "SEM_CODIGO":
        return {"aplica": False, "bloqueia": False, "exit": 0, "linhas": []}
    linhas = [r["linha"]] if r["exit"] != 0 else []
    import claims_prontidao
    for f, m in claims_prontidao.features_lancadas_sem_mapa(root, client):
        linhas.append(f"[LANCADO SEM MAPA] {client}: {f}: {m}")
    return {"aplica": True, "bloqueia": r["exit"] in (2, 3), "exit": r["exit"], "linhas": linhas}
