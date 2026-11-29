#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""prontidao_blocos.py - executores dos blocos 3, 4 e 7 do medidor de prontidao (TASK-1144, E7a;
lattice-mecanismo.md 2.8 e 3.2; cipher-revisao.md F1 a F5). So biblioteca padrao.

- `banco` (bloco 3): Preview e Production sao o MESMO banco? Compara IDENTIDADE (current_database +
  system_identifier, mais project_ref opcional do registro) e um marcador canario; nunca so hash de host.
- `isolamento` (bloco 4, depende do 3 - quem decide e o medidor): RLS ligado em toda tabela e view exposta;
  politica com predicado `true` em tabela com coluna de dono reprova.
- bloco 7 (`medir_superficie`): rota publica sem parte registrada reprova; promessa so vale com parte nivel 4.

Credencial: so por variavel de ambiente `<CLIENT>_PRONTIDAO_RO_PROD` / `_PREVIEW`, injetada pelo cofre
(`scripts/secret.ps1 -Use`). Nunca lida de arquivo, nunca impressa, nunca gravada; o NOME da variavel vem do
registro e e validado por regex. `-Get` do cofre e proibido ao medidor.

Seguranca: lista fechada de verbos (SELECT/catalogo). Papel com qualquer privilegio de escrita = CREDENCIAL COM
ESCRITA (exit 3). Erro bruto do driver e DESCARTADO e vira codigo da lista fechada CODIGOS.

DRIVER: o acesso real a Postgres precisa de driver que NAO e da biblioteca padrao (psycopg). Por isso a execucao
real fica atras do ADAPTADOR (`AdaptadorPostgres`, import tardio; sem o pacote = codigo `sem_driver`, exit 3).
As provas usam um adaptador falso; a ponte real nao foi exercitada contra banco vivo.
"""
from __future__ import annotations

import os
import re

NOME_CRED_RE = re.compile(r"^[A-Z][A-Z0-9_]{0,62}_PRONTIDAO_RO_(PROD|PREVIEW)$")
CODIGOS = ("sem_credencial", "sem_driver", "credencial_com_escrita", "verbo_fora_da_lista", "erro_consulta",
           "identidade_ilegivel", "banco_nao_distinto", "depende_bloco_3", "prova_ausente", "rota_sem_parte",
           "promessa_sem_nivel_4", "rls_ausente")
_PROIBIDO = re.compile(r"\b(insert|update|delete|drop|alter|create|grant|revoke|truncate|into|copy|call|do|"
                       r"set|reset|vacuum|lock|merge|execute|prepare|listen|notify)\b", re.I)

SQL_ESCRITA = (
    "SELECT (SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
    "WHERE c.relkind IN ('r','v','m','p') AND n.nspname NOT IN ('pg_catalog','information_schema') "
    "AND (has_table_privilege(c.oid,'INSERT') OR has_table_privilege(c.oid,'UPDATE') "
    "OR has_table_privilege(c.oid,'DELETE') OR has_table_privilege(c.oid,'TRUNCATE'))) "
    "+ (SELECT count(*) FROM pg_roles WHERE rolname = current_user AND (rolsuper OR rolcreaterole OR rolcreatedb)) "
    "+ (SELECT count(*) FROM pg_namespace n WHERE n.nspname NOT LIKE 'pg\\_%' "
    "AND n.nspname <> 'information_schema' AND has_schema_privilege(n.oid,'CREATE'))"
)
SQL_IDENTIDADE = ("SELECT current_database(), COALESCE((SELECT system_identifier::text FROM pg_control_system()), '')")
SQL_CANARIO = "SELECT valor FROM _prontidao_marcador LIMIT 1"
SQL_SEM_RLS = (
    "SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace WHERE n.nspname = 'public' "
    "AND ((c.relkind IN ('r','p') AND NOT c.relrowsecurity) "
    "OR (c.relkind = 'v' AND NOT ('security_invoker=true' = ANY(COALESCE(c.reloptions, '{}'::text[])))))"
)
SQL_POLITICA_TRUE = (
    "SELECT count(*) FROM pg_policies p WHERE p.schemaname = 'public' "
    "AND (lower(btrim(p.qual)) IN ('true','(true)') OR lower(btrim(p.with_check)) IN ('true','(true)')) "
    "AND EXISTS (SELECT 1 FROM information_schema.columns k WHERE k.table_schema = p.schemaname "
    "AND k.table_name = p.tablename AND k.column_name IN ('user_id','owner_id','tenant_id','account_id','org_id','created_by'))"
)


class ErroProva(Exception):
    """Prova que nao pode rodar. args[0] e SEMPRE um codigo de CODIGOS (texto livre nunca sai daqui)."""

    def __init__(self, codigo: str):
        super().__init__(codigo if codigo in CODIGOS else "erro_consulta")


class AdaptadorPostgres:
    """Ponte real (psycopg, fora da stdlib). Sessao read-only. Qualquer erro do driver vira codigo."""

    def consultar(self, cred: str, sql: str) -> list:
        try:
            import psycopg  # type: ignore
        except ImportError:
            raise ErroProva("sem_driver")
        try:
            with psycopg.connect(cred, connect_timeout=15, options="-c default_transaction_read_only=on") as con:
                con.read_only = True
                with con.cursor() as cur:
                    cur.execute(sql)
                    return [tuple(r) for r in cur.fetchall()]
        except Exception:  # noqa: BLE001 - descartado de proposito: a mensagem carrega host, usuario e senha
            raise ErroProva("erro_consulta")


ADAPTADOR = AdaptadorPostgres()  # trocavel nas provas


def sql_permitido(sql: str) -> bool:
    """Lista fechada: so SELECT, sem segundo comando e sem verbo de escrita (catalogo e SELECT)."""
    s = re.sub(r"'[^']*'", "''", sql).strip().rstrip(";").strip()  # literais de texto nao contam como verbo
    return bool(re.match(r"select\b", s, re.I)) and ";" not in s and not _PROIBIDO.search(s)


def _consultar(adaptador, cred: str, sql: str) -> list:
    if not sql_permitido(sql):
        raise ErroProva("verbo_fora_da_lista")
    try:
        return adaptador.consultar(cred, sql)
    except ErroProva:
        raise
    except Exception:  # noqa: BLE001 - erro bruto descartado
        raise ErroProva("erro_consulta")


def _cred(prova: dict, chave: str, env) -> str:
    nome = prova.get(chave)
    if not isinstance(nome, str) or not NOME_CRED_RE.match(nome):
        raise ErroProva("sem_credencial")
    valor = (env.get(nome) or "").strip()
    if not valor:
        raise ErroProva("sem_credencial")
    return valor


def sondar_escrita(adaptador, cred: str) -> None:
    """Prova pelo negativo da credencial (F1): lê o catalogo; qualquer privilegio de escrita levanta."""
    r = _consultar(adaptador, cred, SQL_ESCRITA)
    try:
        n = int(r[0][0])
    except (IndexError, TypeError, ValueError):
        raise ErroProva("erro_consulta")
    if n > 0:
        raise ErroProva("credencial_com_escrita")


def _identidade(adaptador, cred: str, ref) -> tuple:
    r = _consultar(adaptador, cred, SQL_IDENTIDADE)
    try:
        db, sid = str(r[0][0]), str(r[0][1])
    except (IndexError, TypeError):
        raise ErroProva("identidade_ilegivel")
    if not db:
        raise ErroProva("identidade_ilegivel")
    return (db, sid, str(ref or ""))


def _canario(adaptador, cred: str):
    r = _consultar(adaptador, cred, SQL_CANARIO)
    return str(r[0][0]) if r and r[0] and r[0][0] not in (None, "") else None


def exec_banco(prova: dict, cwd: str, env=None, adaptador=None) -> dict:
    env = os.environ if env is None else env
    adaptador = adaptador or ADAPTADOR
    cp, cv = _cred(prova, "env_prod", env), _cred(prova, "env_preview", env)
    sondar_escrita(adaptador, cp)
    sondar_escrita(adaptador, cv)
    ip, iv = _identidade(adaptador, cp, prova.get("ref_prod")), _identidade(adaptador, cv, prova.get("ref_preview"))
    kp, kv = _canario(adaptador, cp), _canario(adaptador, cv)
    dif_id = ip[:2] != iv[:2] and (ip[2] != iv[2] if ip[2] and iv[2] else True)  # project_ref so entra se os dois existem
    distintos = bool(dif_id and kp and kv and kp != kv)  # sem canario nos dois lados: nao prova
    return {"ok": distintos, "bancos_distintos": distintos, "codigo": None if distintos else "banco_nao_distinto"}


def exec_isolamento(prova: dict, cwd: str, env=None, adaptador=None) -> dict:
    env = os.environ if env is None else env
    adaptador = adaptador or ADAPTADOR
    cp = _cred(prova, "env_prod", env)
    sondar_escrita(adaptador, cp)
    try:
        sem_rls = int(_consultar(adaptador, cp, SQL_SEM_RLS)[0][0])
        perm = int(_consultar(adaptador, cp, SQL_POLITICA_TRUE)[0][0])
    except (IndexError, TypeError, ValueError):
        raise ErroProva("erro_consulta")
    falhas = sem_rls + perm
    return {"ok": falhas == 0, "tabelas_sem_rls": falhas, "codigo": None if falhas == 0 else "rls_ausente"}


# ---------------------------------------------------------------- bloco 7: superficie publica
def medir_superficie(b7, ids_partes: set, niveis: dict) -> dict:
    """Evidencia do bloco 7. `rotas`: [{rota, parte}] (toda rota publica aponta para parte registrada);
    `promessas`: [{feature, partes:[ids]}] (cada promessa so vale com as partes em nivel 4). Sem rotas
    declaradas nao ha evidencia: prova_ausente."""
    rotas = b7.get("rotas") if isinstance(b7, dict) else None
    if not isinstance(rotas, list) or not rotas:
        raise ErroProva("prova_ausente")
    sem_parte = sum(1 for r in rotas if not (isinstance(r, dict) and r.get("parte") in ids_partes))
    promessas = b7.get("promessas") if isinstance(b7.get("promessas"), list) else []
    sem4 = 0
    for p in promessas:
        ids = p.get("partes") if isinstance(p, dict) else None
        if not isinstance(ids, list) or not ids or any(niveis.get(i, -1) < 4 for i in ids):
            sem4 += 1
    ok = sem_parte == 0 and sem4 == 0
    return {"ok": ok, "rotas_sem_parte": sem_parte, "promessas_sem_nivel4": sem4,
            "codigo": None if ok else ("rota_sem_parte" if sem_parte else "promessa_sem_nivel_4")}


def executores() -> dict:
    return {"banco": exec_banco, "isolamento": exec_isolamento}
