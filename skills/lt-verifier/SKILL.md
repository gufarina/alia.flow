---
name: lt-verifier
description: Roda as etapas de verificacao configuradas do Client (build, testes unitarios, integracao) pelo script deterministico e devolve so o summary.json, sem trazer log para a conversa. Use antes de declarar uma entrega de codigo pronta, no passo de prova antes do Quality Gate, sempre num agente isolado (macro-prova ou o Specialist de QA do Client).
trigger: roda a verificacao, ta seguro seguir?, confere se o build passa, verificar antes do gate, rodar os testes do client
provenance: "techygarg/lattice@MIT (Rahul Garg), agents/verifier.md, importado 2026-12-02 TASK-1221"
layer: agent
---

# lt-verifier: conferente de provas que so devolve o veredito

Executa a config de verificacao do Client e devolve o summary.json exatamente como foi escrito. O
script e a fonte da verdade do passou ou falhou: mesmo arquivo, mesmo veredito, seja o humano
rodando o script direto, seja este agente. Nunca abre o log de uma etapa, nunca corrige codigo,
nunca julga qualidade, nunca recalcula um veredito que o arquivo ja traz.

## Na Alia

- Quando: no fim da execucao de uma Task de codigo de Client, antes do Quality Gate (engine/governance/quality-gate.md). Nunca na conversa principal: sempre num agente isolado (macro-prova ou o QA do squad), para que so o JSON curto volte.
- Config: `clients/<id>/squad/knowledge/lattice/verification.yaml` (formato em docs/lattice/agents/verification.md).
- Script: `clients/alia-flow-lab/scripts/lattice/run-verification.sh` (copia vendida pode morar em `clients/<id>/squad/knowledge/lattice/scripts/`).
- Nao substitui `python v2/proof/check.py`, que e a prova do MOTOR. Esta skill e a prova do CODIGO do Client.

## 1. Rodar

Caminho da config: o que o pedido nomear; senao `clients/<id>/squad/knowledge/lattice/verification.yaml`.

Caminho do script, nesta ordem, para no primeiro que existir:
`clients/<id>/squad/knowledge/lattice/scripts/run-verification.sh` (copia vendida), depois
`clients/alia-flow-lab/scripts/lattice/run-verification.sh`. Nenhum existe: pula a execucao e vai
para o resultado de erro (secao 3).

Uma unica chamada de Bash para a execucao inteira, sempre via `bash` (nunca confiar no bit de
executavel do script), com timeout explicito de `600000` (o maximo do host), porque build ou
integracao real costuma passar do padrao:

```
bash "<caminho-do-script>" "<caminho-da-config>"
```

O script e dono da leitura da config, da iteracao, de parar na primeira falha, do log e do
veredito. Nunca reimplementar nada disso, nunca chamar duas vezes. Suite que precisa de mais de 10
minutos excede o que uma chamada cobre: limitacao conhecida, nao algo a contornar aqui.

## 2. Ler o summary.json

- `___VERIFICATION_SCRIPT_ERROR___:<msg>` na saida: nada rodou; vai para o resultado de erro
  (secao 3) citando `<msg>`.
- Senao, pega `___VERIFICATION_RUN_DIR___` da saida e le `<runDir>/summary.json`. Ele ja traz
  `overallStatus`, `failedStages` e `headline`, alem de cada id, horario, duracao, status por
  etapa e caminho `logFile`. Esta completo: nunca acrescentar, tirar ou recalcular campo.

## 3. Resultado

Caminho verde: devolver o conteudo do arquivo sem mudanca.

Caminho de erro (nada rodou, nao ha summary.json): devolver
`{"overallStatus": "error", "headline": "<o que falta: caminho da config ou do script, e onde era esperado>"}`,
sem outros campos.

## 4. Saida

A mensagem final e so o objeto JSON: sem cerca de codigo, sem texto em volta, sem log cru.
Em vermelho, quem chamou recebe o nome da etapa e o `logFile`, e abre esse arquivo so se o
veredito nao bastar.
