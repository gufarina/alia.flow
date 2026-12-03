"""check_regras.py - confere a fonte unica das regras comuns (E8, TASK-1195). Stdlib, so leitura.
1) toda regra que saiu do corpo dos agentes (LEGADO) existe por extenso em regras-comuns.md;
2) a fonte tem os blocos curtos;
3) todo agente gerado em .claude/agents carrega os blocos curtos LITERAIS (le, folha ou folha-sem-task, brief nos macro).
`--fonte <arquivo>` e `--agentes <pasta>` servem a prova pelo negativo. Exit 1 se algo falhar."""
from __future__ import annotations
import argparse, glob, os, re, sys

LEGADO = {
    "R1 indice": "Nunca um doc inteiro sem achar a linha dele.",
    "R2 assinatura": "Ache a assinatura (titulo + primeiro paragrafo) antes de abrir o corpo.",
    "R3 fatia": "Abra so a fatia (secao) que responde a pergunta.",
    "R4 client.md": "Antes de QUALQUER afirmacao sobre este Client, leia client.md. Nao afirme por lembranca ou nome parecido.",
    "R5 grafo": "Se existir graphify-out/GRAPH_REPORT.md, leia God Nodes antes de Grep/Glob cego.",
    "R6 orcamento": "Estourou, pare e entregue o que tem.",
    "R7 rotulo": "Afirmacao sem marca nao entra.",
    "R8 autoridade": "escala para quem o yaml declara",
    "R8b padrao decide": "as decisoes dentro do dominio deste Specialist",
    "R8c padrao escala": "o Gateway do squad, quando sai do dominio",
    "R9 folha": "Nao re-delegue e nao acione outro agente. Ao concluir, devolva Artifact (arquivo, path ou URL) e um resumo objetivo para quem acionou este agente.",
    "R10 leitor": "Voce pode acionar apenas o leitor em massa (Explore em Haiku, molde em skills/leitura-em-massa/SKILL.md), no maximo 3 vezes; qualquer outra delegacao e bloqueada pelo motor.",
    "R11 macro": "Voce nao carrega conhecimento de Client: nao afirme nada fora do brief e dos arquivos citados.",
}


def main():
    raiz = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
    ap = argparse.ArgumentParser()
    ap.add_argument("--fonte", default=os.path.join(raiz, "v2", "squad", "regras-comuns.md"))
    ap.add_argument("--agentes", default=os.path.join(raiz, ".claude", "agents"))
    a = ap.parse_args()
    txt = open(a.fonte, encoding="utf-8").read()
    erros = []
    for k, frase in LEGADO.items():
        if frase not in txt:
            erros.append(f"fonte sem a regra {k}: {frase[:70]}")
    blocos = dict(re.findall(r"<!-- bloco:([\w-]+) -->\r?\n([^\r\n]+)", txt))
    for b in ("le", "brief", "folha", "folha-sem-task", "autoridade-padrao"):
        if b not in blocos:
            erros.append(f"fonte sem bloco curto '{b}'")
    n = 0
    if not erros:
        for f in sorted(glob.glob(os.path.join(a.agentes, "*.md"))):
            if ".context-load" in f:
                continue
            n += 1
            nome = os.path.basename(f)
            c = open(f, encoding="utf-8").read()
            if nome.startswith("macro-"):
                if blocos["brief"].strip() not in c:
                    erros.append(f"{nome}: falta bloco 'brief'")
            elif blocos["le"].strip() not in c:
                erros.append(f"{nome}: falta bloco 'le'")
            if re.search(r"^Teto: \d+ chamadas", c, re.M):
                if blocos["folha"].strip() not in c and blocos["folha-sem-task"].strip() not in c:
                    erros.append(f"{nome}: falta bloco de folha")
    for e in erros:
        print("FAIL", e)
    if erros:
        sys.exit(1)
    print(f"OK: {len(LEGADO)} regras na fonte, {n} agentes com os blocos literais")


if __name__ == "__main__":
    main()
