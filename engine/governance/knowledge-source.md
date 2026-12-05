# Fonte de notas conectada (L103)

> Mandato do CEO, 05/12/2026: quem não tem a fonte de notas não usa essa feature; quem tem é
> obrigado a usar. Sem fonte configurada, nada neste documento muda o comportamento do motor.

Uma instância pode ter um app de notas com ponte MCP (ferramentas de listar, ler, salvar e editar
nota). Quando ele está conectado, passa a ser a fonte de conhecimento do Alia Flow.

## Regra

1. **Buscar na fonte de notas primeiro.** Comece pela nota "LEIA PRIMEIRO" do assunto: ela diz qual
   nota vence quando duas discordam.
2. **Nota de histórico conta o passado, não a regra de hoje.** Planos, pareceres, gates datados e
   notas com a etiqueta `*-historico` explicam como se chegou aqui; a regra vigente vem da nota que
   o LEIA PRIMEIRO indica.
3. **Só depois ir ao disco** (client.md, artifacts/, código).
4. **Mudou fonte em disco, atualiza a nota na mesma entrega.** Grava só pela ponte, com `Origem:` e
   `Marca:` no topo e a etiqueta do Client. Nunca escrever direto no arquivo do app.
5. **Ponte fora do ar:** dizer em uma linha e cair para o disco. Nunca inventar nota nem citar nota
   que não foi lida. Falha da ferramenta = uma linha + disco.

## Como a instância declara a fonte

O motor não cita nome de produto. A instância cria `<studio>/studio/fonte-de-notas.json`:

    {"servidor_mcp": "<nome exato do servidor MCP>"}

O motor só lê esse arquivo, nunca o cria. O despachante (`v2/hooks/dispatch.py`, função
`_fonte_notas_bloco`) age na abertura da sessão (startup e resume):

- Arquivo ausente: silêncio total.
- Arquivo presente e servidor com esse nome exato em `<studio>/.mcp.json` ou em `~/.claude.json`
  (global ou do projeto): injeta `[FONTE DE NOTAS]` com a regra, em até 400 caracteres. Estar
  declarado é só sinal de que a ponte está conectada; não prova que a ferramenta responde.
- Arquivo presente e servidor ausente: uma linha, `[FONTE DE NOTAS] configurada (<nome>) mas não
  conectada: use o disco e avise o operador`.
- Erro ao ler qualquer arquivo: sem bloco, evento `fonte_notas_error` no ledger, sessão intacta.

Só leitura. O bloco nunca copia env, comando nem segredo, só o fato de estar conectado.

## Prova

`v2/proof/run_proofs.py` (provas "fonte de notas:"): sem arquivo a saída é idêntica à de antes;
injeta com servidor no `.mcp.json` e no `~/.claude.json` global e do projeto; servidor ausente dá a
linha curta; nome parecido não conta; JSON quebrado não derruba a sessão; teto de 400 caracteres;
o mutante que remove a injeção faz a prova falhar.
