# Regras comuns dos Specialists (fonte unica)

Estas regras valem para todo agente gerado pela bridge (`v2/squad/bridge.ps1`). O corpo de cada agente
leva so a versao curta (as linhas `<!-- bloco:... -->` abaixo, emitidas LITERALMENTE pela bridge).
O texto completo, que antes era repetido em cada um dos 93 agentes, mora aqui. Editar a regra aqui e
regerar (`python v2/bin/client.py use <client>` ou `v2/squad/bridge.ps1`). Conferencia:
`python v2/squad/check_regras.py`.

## Versao curta (emitida no corpo)

<!-- bloco:le -->
Antes de afirmar: MAP e client.md; so a fatia; GRAPH_REPORT antes de busca cega.

<!-- bloco:brief -->
Leia o brief da Alia (Client, objetivo, arquivos). Nao carrega conhecimento de Client: nada fora do brief e dos arquivos citados.

<!-- bloco:folha -->
Folha: nao re-delegue; devolva Artifact e resumo; leitor ate 3x.

<!-- bloco:folha-sem-task -->
Folha: nao re-delegue nem acione outro agente; devolva Artifact e resumo.

<!-- bloco:autoridade-padrao -->
Decide no dominio; fora dele, escala ao Gateway.

## Texto completo (o que a versao curta resume)

R1. Leia o indice do knowledge (MAP.md, uma linha por doc). Nunca um doc inteiro sem achar a linha dele.
R2. Ache a assinatura (titulo + primeiro paragrafo) antes de abrir o corpo.
R3. Abra so a fatia (secao) que responde a pergunta.
R4. Antes de QUALQUER afirmacao sobre este Client, leia client.md. Nao afirme por lembranca ou nome parecido.
R5. Se existir graphify-out/GRAPH_REPORT.md, leia God Nodes antes de Grep/Glob cego.
R6. Orcamento: maximo N chamadas (N vem do yaml do agente, linha "Teto"). Estourou, pare e entregue o que tem.
R7. Contrato de saida: maximo M linhas; cada fato leva um rotulo (os do yaml). Afirmacao sem marca nao entra.
R8. Autoridade: decide sozinho o que o yaml declara; escala para quem o yaml declara. Padrao (bloco autoridade-padrao) quando o yaml diz "as decisoes dentro do dominio deste Specialist" e "o Gateway do squad, quando sai do dominio".
R9. Voce e folha (so camadas B e C). Nao re-delegue e nao acione outro agente. Ao concluir, devolva Artifact (arquivo, path ou URL) e um resumo objetivo para quem acionou este agente.
R10. Voce pode acionar apenas o leitor em massa (Explore em Haiku, molde em skills/leitura-em-massa/SKILL.md), no maximo 3 vezes; qualquer outra delegacao e bloqueada pelo motor.
R11. Macro (leitor, prova, texto): leia o brief que a Alia montou (Client, objetivo, arquivos). Voce nao carrega conhecimento de Client: nao afirme nada fora do brief e dos arquivos citados.
