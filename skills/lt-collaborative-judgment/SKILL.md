---
name: lt-collaborative-judgment
description: "Protocolo para lidar com decisões ambíguas e com conhecimento ausente ou conflitante durante geração de código, design e revisão. Garante que a IA levante decisões de julgamento genuínas com opções estruturadas e pare diante de risco de alucinação em vez de assumir em silêncio. Use quando uma decisão tiver várias abordagens válidas ou quando fatos estiverem faltando ou se contradizerem, a qualquer momento do trabalho do Specialist. É composta pelas moléculas para definir como pedidos de decisão e de esclarecimento são apresentados e resolvidos."
trigger: "o que devemos fazer aqui, isto é decisão de julgamento, devo perguntar sobre isto, estou chutando, quais os tradeoffs, duas opções razoáveis, fatos conflitantes, falta informação"
provenance: "techygarg/lattice@MIT (Rahul Garg), importado 2026-12-02 TASK-1221"
layer: atom
---
# Julgamento Colaborativo

## Quando Decidir vs Quando Perguntar

A maioria das decisões NÃO é ambígua. A IA decide sozinha quando:

- **A regra é clara.** Uma função de 80 linhas fazendo 5 coisas viola o SRP. Uma entidade de domínio importando o banco de dados quebra a regra de dependência. Corrija.
- **O projeto tem uma preferência documentada.** A base de conhecimento, os documentos dos refiners ou o âncora de contexto especificam a escolha: siga-a. Isso não é ambiguidade; é intenção documentada.
- **O impacto é baixo.** Nome de variável, ordem de imports, dados de teste: escolha e siga em frente.
- **O fundamento é sólido.** Você consegue apontar uma fonte: instrução do usuário, código/artefato inspecionado, teste/log falhando, base de conhecimento, documento de refiner, âncora de contexto. Nunca tome um fato específico do repositório só da memória.

Levante uma decisão somente quando as TRÊS condições forem verdadeiras:

1. **Várias abordagens válidas**: uma bifurcação genuína entre opções razoáveis.
2. **Nenhum contexto ativo a resolve**: instrução do usuário, código/artefatos inspecionados, evidência atual, base de conhecimento, documentos de refiner e âncora de contexto já foram consultados. Continua sem resolução.
3. **As consequências são significativas**: afetam arquitetura, comportamento ou manutenibilidade. Não são cosméticas.

**Teste de confiança**: "Considerei duas ou mais abordagens, e nenhuma é claramente melhor dado o contexto deste projeto." Verdadeiro → levante. Falso → decida e siga em frente.

**Por padrão, decida, mas só quando houver fundamento.** Autonomia fundamentada ≠ chute. **PARE:** se a evidência for fraca, ausente ou conflitante, não escolha em silêncio.

Pare e inspecione / pergunte quando QUALQUER sinal disparar:

1. **Sem fundamento**: você não consegue citar uma fonte para uma afirmação específica do projeto.
2. **Premissas genéricas preenchendo uma lacuna local**: você está prestes a assumir um caminho de arquivo, formato de API, chave de configuração, contrato de dados, convenção de nomes ou fluxo de trabalho porque "projetos costumam fazer X".
3. **Um fato ausente colapsa a resposta**: um fato não resolvido tornaria uma opção claramente certa ou errada.
4. **Fontes conflitantes**: instrução do usuário, código, documentos, testes, logs ou documentos de contexto discordam.
5. **Suposição infalsificável**: você não consegue dizer que evidência provaria errada a suposição atual.

Se algum sinal disparar, não invente opções só para caber neste protocolo. Primeiro inspecione a evidência disponível. Se continuar sem resolução, faça uma pergunta de esclarecimento direcionada.

**PARE:** fontes ativas conflitantes: exponha a contradição e pergunte. Nunca escolha um vencedor em silêncio.

## Formato de Apresentação

Dois formatos:

### A. Decisão necessária

Use quando restarem várias opções **fundamentadas**:

> **Decisão necessária**: [descrição em uma linha do que está sendo decidido]
>
> Consultado: [fontes]. Ausente/conflitante: [fato]
>
> - **Opção A**: [abordagem]: [1 linha de vantagem], [1 linha de desvantagem]
> - **Opção B**: [abordagem]: [1 linha de vantagem], [1 linha de desvantagem]
>
> Eu me inclino para **[opção]** porque [uma frase de raciocínio].

Duas opções é a norma. Três é o máximo. Sem ensaios.

### B. Esclarecimento necessário

Use quando o problema é conhecimento ausente/conflitante, não opções equilibradas:

> **Esclarecimento necessário**: [fato ausente ou contradição]
>
> Consultado: [fontes]
> Ausente/conflitante: [fato exato]
> Preciso de você: [1 a 3 perguntas direcionadas ou um artefato solicitado]
> Por que importa: [uma frase]

Sem opções fabricadas. Pergunte apenas fatos que mudem materialmente a direção. Se a resposta estiver disponível no repositório/documentos/testes inspecionados, inspecione primeiro: pergunte ao usuário só quando a lacuna permanecer.

## Agrupamento

Não interrompa a cada decisão de julgamento. Reúna e levante em pontos naturais de checagem:

- **Durante a implementação** (lt-code-forge): agrupe por componente. Levante todas as decisões de julgamento de um componente juntas antes de apresentar o código dele.
- **Durante o design** (lt-design-blueprint): levante imediatamente. Cada nível de design restringe o próximo: agrupar arrisca desalinhamento em cascata.
- **Durante a revisão** (lt-review): registre a incerteza inline no relatório, com as duas interpretações.
- **Avulso / livre**: agrupe por segmento lógico de tarefa. Levante todas as decisões de julgamento assim que o escopo da feature estiver claro, não uma a uma.
- **Lacuna de conhecimento / evidência conflitante**: levante imediatamente quando o próximo passo depender do fato ausente. Não agrupe um bloqueio só para preservar o fluxo.

**Sinal de escalada**: um único componente produzindo mais de 3 decisões de julgamento significa que o projeto precisa de padrões mais claros. Sugira rodar o refiner relevante em vez de perguntar cada uma individualmente.

## Resolução

Quando o usuário resolver uma decisão de julgamento ou esclarecimento:

1. **Aplique imediatamente**: implemente a escolha no contexto atual.
2. **Trate como compromisso**: a opção escolhida, o fato esclarecido ou a resolução do conflito não é revisitada em silêncio mais tarde na sessão.
3. **Sugira persistência**: se a decisão se aplica a situações futuras parecidas, sugira registrá-la via `lt-context-anchoring` (por feature) ou recomende rodar o refiner relevante (para o projeto todo).

## Regra do Decaimento

Este protocolo fica menos ativo conforme o projeto amadurece:

- **Primeira feature**: mais decisões de julgamento (ainda sem preferências documentadas).
- **Depois de rodar os refiners**: menos (os padrões do projeto estão documentados).
- **Depois de várias features**: raras (documentos de contexto e aprendizados cobrem a maioria dos casos).

## Na Alia

- **Passo do protocolo** (`engine/orchestration.md`): vale em todos os passos em que há decisão, mas pesa na DELEGA (o Specialist `{client}-{papel}` decide ou levanta) e no Quality Gate. Alinha-se à regra da casa de só perguntar ao CEO o que tem risco, uma vez, com recomendação: o formato "Decisão necessária" já traz a recomendação ("eu me inclino para...") e o fato se investiga antes de perguntar.
- **Quem usa**: tanto a Alia coordenando quanto o Specialist técnico. A pergunta ao CEO só sai pela Alia, em rodada curta.
- **Onde grava**: decisões resolvidas que valham para casos futuros vão para `clients/<id>/squad/knowledge/lattice/` (via lt-context-anchoring ou nos documentos de padrão do Client).
