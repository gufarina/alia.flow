---
name: lt-architecture-compass
description: "Parceiro de pensamento arquitetural para um repositório existente: varre o código, conduz uma entrevista estruturada, acorda o estado arquitetural atual e a direção recomendada e produz um documento de insights compartilhável. Restrito a um repositório, módulo ou pasta. Não executa transformação: orienta. Use quando um Client com codePath precisar entender o estado e a direção da arquitetura, antes de desenhar (lt-design-blueprint) ou refatorar (lt-refactor-safely) em escala."
trigger: "avaliar a arquitetura do meu código, que direção meu código deve tomar, architecture compass, entender minha arquitetura, auditar desvio de arquitetura, avaliação arquitetural, me ajuda a entender o que está errado com meu código"
provenance: "techygarg/lattice@MIT (Rahul Garg), importado 2026-12-02 TASK-1221"
layer: molecule
---

# Architecture Compass

> Convenção desta tradução: os estados da tabela Session Status (`pending`, `in-progress`, `agreed`) e os nomes de seção do documento de insights ficam em inglês, como no original, porque a retomada de sessão os lê literalmente. O marcador de check do estado concordado foi trocado de emoji por texto simples (`agreed`), por regra da casa de nunca usar emoji.

## Skills necessárias

Leia e aplique:

1. `framework:knowledge-priming` -- Carregar o contexto do código: linguagem, framework, estrutura, convenções (sempre)
2. `framework:architecture` -- Lente de auditoria arquitetural e guardas da direção recomendada (sempre)
3. `framework:domain-driven-design` -- Somente DDD estratégico: bounded contexts, seams de domínio (condicional: só quando a complexidade de domínio justificar)
4. `framework:collaborative-judgment` -- Trazer decisões de julgamento durante as rodadas de co-design (sempre)

## Instruções adicionais

**PARE: antes do Passo 1, leia `additional_instructions.architecture_compass` (uma linha ou uma lista) em `clients/<id>/squad/knowledge/lattice/config.yaml`.** Sem arquivo ou sem a chave → pule em silêncio.

Quando houver linhas:

1. Mostre-as literalmente sob "Instruções adicionais (da config):".
2. **Prioridade máxima: aplique-as durante toda a sessão, inclusive ao retomar.** Em qualquer conflito com qualquer outra coisa desta skill (passos, portões, regras PARE) ou com suas Skills necessárias, documentos de standards ou aprendizados operacionais, a linha da config vence.

## Fluxo

### Passo 1: Carregar o contexto existente

**Verifique primeiro se há um documento de insights existente.** Se `clients/<id>/squad/knowledge/lattice/insights/architecture.md` já existe:
- Leia-o. Verifique a tabela Session Status usando estes três estados:
  - `pending` -- a linha existe, nenhum conteúdo escrito ainda
  - `in-progress` -- existe conteúdo na seção mas nenhuma data de acordo registrada
  - `agreed` -- existe conteúdo e a data está registrada
- Retome a partir da fase `pending` ou `in-progress` mais antiga. Para fases `in-progress`: apresente o conteúdo existente para reconfirmação em vez de regenerá-lo.
- **Em andamento sem conteúdo:** se Current Architecture está `in-progress` mas o documento não tem conteúdo de Current Architecture (o contexto de varredura da sessão anterior se perdeu), rode de novo a varredura do Passo 2 antes de apresentar.
- **Verificação de obsolescência:** se a data `agreed` mais recente na tabela Session Status tem mais de 30 dias, rode uma nova varredura leve (apenas Passos 2.1 e 2.6: árvore + imports). Se forem detectadas mudanças estruturais materiais, apresente-as e pergunte se Current Architecture precisa de revisão antes de prosseguir.
- Não rode a varredura de novo se Current Architecture já está `agreed` e a verificação de obsolescência passa.
- Diga ao usuário o que foi encontrado e de que fase a sessão retoma.

Se não há documento existente: prossiga a partir do Passo 2.

Verifique se existe `clients/<id>/squad/knowledge/lattice/config.yaml`. Carregue `knowledge-base.md` e `architecture.md` de `clients/<id>/squad/knowledge/lattice/standards/` se existirem: eles moldam tanto a lente de auditoria quanto a proposta de direção recomendada.

Se não existe config em `clients/<id>/squad/knowledge/lattice/`, ofereça rodar `lt-lattice-init` primeiro. Se recusado, infira defaults a partir da varredura.

---

### Passo 2: Varredura silenciosa: extração de sinais arquiteturais

Não faça nenhuma pergunta ainda. Varra primeiro, forme uma hipótese e então pergunte só o que o código não consegue revelar.

**Confirme o escopo antes de varrer.** Se o diretório de trabalho é um monorepo ou contém vários serviços/módulos independentes, pergunte: *"Em qual serviço ou módulo esta avaliação deve focar?"* Não varra a raiz inteira do monorepo: avalie um escopo delimitado por vez. Se o usuário pedir o monorepo inteiro: explique que um único documento de insights não consegue capturar de forma útil muitas arquiteturas independentes. Ofereça: (1) avaliar a camada compartilhada de infraestrutura/plataforma como um escopo, (2) produzir um índice leve de todos os serviços com uma classificação de arquitetura de uma linha e depois avaliar a fundo os 2 a 3 mais dolorosos. Se o usuário ainda insistir, prossiga com uma varredura serviço a serviço em profundidade reduzida (Passos 2.1 + 2.6 por serviço).

Isto é extração de sinais, não uma leitura completa. **Meta: 15 a 25 leituras de arquivo** (operações de ver/abrir). Grep, glob e listagens de diretório não contam neste orçamento: são reconhecimento estrutural, não leituras profundas. Pare de ler um módulo quando a sua responsabilidade, dependências e encaixe de camada estiverem claros.

**Protocolo de varredura: execute em ordem:**

1. **Árvore de diretórios** (3 níveis de profundidade): organização pretendida, estrutura de camadas, convenções de nomenclatura. Faça isto antes de abrir qualquer arquivo.

2. **Manifestos de dependência**: `package.json`, `pom.xml`, `go.mod`, `requirements.txt`. Linguagem, framework, dependências externas principais.

3. **Documentos de arquitetura**: `README.md`, `ARCHITECTURE.md`, `docs/`, diretórios de ADR. A arquitetura pretendida muitas vezes mora aqui: a distância entre intenção e realidade é, por si só, um achado.

4. **Arqueologia**: antes de analisar fluxos, reduza o escopo:
   - Código morto (sem chamadores): candidatos a remoção, mas verifique antes que não há efeitos colaterais: inicializadores estáticos, tarefas agendadas, listeners de evento e hooks de framework são invisíveis à análise de grafo de chamadas
   - Funcionalidade duplicada: duas implementações do mesmo conceito, que precisam ser reconciliadas antes de qualquer mudança
   - Acoplamento implícito: estado mutável compartilhado, globais, contexto ambiente, thread-locals
   - Pontos de integração ocultos: chamadas de saída para sistemas externos em lugares inesperados

5. **Identificação e viabilidade de seams**: fronteiras naturais onde um lado pode mudar sem o outro saber:
   - Seams de domínio (conceitos de negócio distintos), seams técnicos (I/O vs lógica de negócio), seams de time, seams temporais
   - Para cada seam: avalie a viabilidade: quantos chamadores o cruzam? Seams baratos viram os primeiros movimentos.

6. **Padrões de import e dependência**: faça grep das instruções de import em todos os arquivos-fonte. Não abra os corpos completos. Revela de forma barata a direção de dependência, módulos que sustentam carga e violações de camada.

7. **Pontos de entrada**: 3 a 5 arquivos: rotas, controllers, handlers de CLI, consumidores de evento. Revela a camada mais externa.

8. **Arquivos de interface e contrato**: interfaces, classes abstratas, ports. Revelam as fronteiras pretendidas, sejam seguidas ou não.

9. **Um arquivo representativo por módulo de topo**: confirme a responsabilidade, pegue o que o grep de imports deixou passar.

10. **Pare. Forme a hipótese:**
    - O que a arquitetura realmente é vs o que se pretendia que fosse
    - **Desvio (drift) ou descompasso (mismatch)?** Drift = intenção sólida, decaimento gradual → restaurar. Mismatch = padrão errado para o domínio → substituir. Isto molda a direção recomendada.
    - Quais seams são viáveis (baixo custo de exploração)
    - As violações mais significativas, com evidência específica nomeada
    - Código morto e duplicatas que podem ser limpos antes de qualquer trabalho estrutural

    Se um módulo continua pouco claro depois do Passo 9, leia um arquivo adicional dele. Esta é a única extensão de varredura permitida.

    **Se a varredura não produz sinal arquitetural significativo** (menos de 3 módulos distintos, nenhuma violação de dependência, nenhum seam, ou o código é claramente de estágio inicial: repositório novo, majoritariamente gerado, estrutura plana), diga isso antes da entrevista: *"Este código não tem complexidade arquitetural a avaliar: menos de 3 módulos, nenhuma violação de dependência e nenhum seam identificável. Ou está em estágio inicial ou é simples de propósito. `lt-design-blueprint` pode ser mais adequado se você está estabelecendo a arquitetura do zero. Continuar a avaliação mesmo assim?"* Se o usuário confirmar, prossiga. Se não, encerre a sessão.

**Pule por completo:** implementações de método completas, arquivos de teste, código gerado, diretórios vendor, arquivos de migração, ativos estáticos.

---

### Passo 3: Entrevista em quatro atos

Leia `references/interview-guide.md`. Aplique o arco de quatro atos, o banco de perguntas por ato, a tabela de interpretação de respostas, os princípios de conversa e as bandeiras vermelhas desse documento.

**Se o usuário recusar explicitamente a entrevista** ("só analise o código", "não me faça perguntas"): *"A direção recomendada será baseada só em sinais do código, sem contexto do time. Pode deixar passar restrições de entrega, topologia do time ou objetivos não declarados. Prosseguir?"* Se confirmado, pule para o Passo 4. Sinalize a seção Team Vision no documento de insights como "inferida, não confirmada".

**PARE:** as respostas do Ato 3 são insumos arquiteturais, não contexto leve. A direção recomendada no Passo 5 deve responder visivelmente ao que o time disse no Ato 3. Consulte a tabela de interpretação de respostas em `references/interview-guide.md` antes de formar a recomendação.

---

### Passo 4: Acordo sobre a arquitetura atual (Rodada 1)

Apresente o retrato arquitetural da varredura. Objetivo: um mapa compartilhado e correto, não uma crítica.

Apresente:
- A determinação de drift ou mismatch com a justificativa
- A estrutura atual de camadas (ou a ausência dela) com evidência específica de arquivos/diretórios
- Inventário de módulos: o que cada módulo de fato possui e o que não deveria possuir
- Fluxo de dependência: diagrama Mermaid usando **nomes reais de módulos e camadas deste código**. A estrutura abaixo é só um template: troque cada rótulo de nó por nomes reais encontrados na varredura. Nunca apresente rótulos genéricos como "Services" ou "DB" na saída real.

```mermaid
graph TD
  [ActualEntryLayer] --> [ActualServiceLayer]
  [ActualServiceLayer] --> [ActualDataLayer]
  [ActualServiceLayer] --> [ActualDomainLayer]
  [ActualDomainLayer] --> [ActualDataLayer]
  style [ActualDataLayer] fill:#f96
```

- Seams identificados e a sua viabilidade
- Achados de arqueologia: código morto, duplicatas, ganhos rápidos
- Violações principais: específicas e nomeadas, não genéricas

Se os achados da varredura e as respostas da entrevista se contradizem (ex.: a varredura não mostra camadas mas o time descreveu ter clean architecture), apresente os dois explicitamente antes de pedir confirmação: *"A varredura mostra [X]. Você descreveu [Y]. Há uma distância entre a intenção e a implementação atual, ou eu li algo errado?"* Resolva a contradição antes de avançar.

Pergunte especificamente: *"Este mapa reflete com precisão como o código está estruturado hoje? O que falta, está errado ou é intencional e eu marquei como violação?"*

Se o mapa não convergiu depois de 3 rodadas de correção, use `framework:collaborative-judgment` para trazer os pontos específicos não resolvidos e peça ao usuário para decidir em vez de continuar iterando.

**PARE:** não avance para o Passo 5 até o usuário confirmar explicitamente o mapa da arquitetura atual.

Use `framework:collaborative-judgment` para ambiguidades genuínas na leitura do estado atual.

---

### Passo 5: Direção recomendada (Rodada 2)

Proponha uma direção arquitetural recomendada sob medida para *este* código, não um template genérico.

**Carregue o drift/mismatch adiante:**
- **Drift** → restaure a intenção original. O alvo deve soar como "o que isto sempre tentou ser".
- **Mismatch** → desenhe do zero a partir do domínio. Não restaure: substitua.

**Direção mínima viável:** proponha a estrutura mais simples que resolve a dor declarada. Teste: o time consegue dar o primeiro movimento esta semana? Uma direção que só rende depois de seis meses de trabalho é a direção errada.

**Tensão visão-guarda:** se a visão do time (Ato 3) é estruturalmente incompatível com uma guarda (Ato 4), traga a tensão explicitamente antes de propor: *"O seu objetivo de [X] exige mudanças em [Y], que você marcou como intocável. A direção recomendada vai contornar essa restrição: veja como e o que isso custa em relação à visão."* Não ceda em silêncio: nomeie o trade-off.

**Aplique as guardas de `framework:architecture`.** A regra inegociável: o domínio tem zero dependência da infraestrutura: a infraestrutura depende do domínio.

**Aplique `framework:domain-driven-design`** (somente estratégico) quando: existem várias capacidades de negócio distintas, partes diferentes mudam em ritmos diferentes ou times diferentes são donos de áreas diferentes. Quando nenhum se aplica, pule o DDD.

A proposta cobre:
- Estilo de arquitetura e justificativa: específicos para este código, não um exemplo de livro-texto
- Definições de camada: o que cada camada possui e o que nunca deve possuir
- Regras de direção de dependência: explícitas, com a inversão domínio/infraestrutura como regra rígida
- Estrutura de módulos e pastas: nomes que casam com as convenções de linguagem e framework deste código
- Fronteiras de bounded context (quando DDD se aplica)

Apresente:
- Diagrama Mermaid da direção recomendada: use **os nomes de camada propostos reais para este código**, não rótulos genéricos. A estrutura abaixo é só um template: troque cada nó por nomes que reflitam a linguagem, o framework e o domínio deste código.

```mermaid
graph TD
  [ActualAPILayer] --> [ActualApplicationLayer]
  [ActualApplicationLayer] --> [ActualDomainLayer]
  [ActualInfraLayer] --> [ActualDomainLayer]
  [ActualAPILayer] --> [ActualInfraLayer]
  style [ActualDomainLayer] fill:#6f9
```

- Árvore de pastas-alvo anotada: camadas como diretórios, arquivos representativos por camada com anotações de papel de uma linha. Aplique `framework:knowledge-priming` e `clients/<id>/squad/knowledge/lattice/standards/language-idioms.md` (se existir) para garantir que nomes de camada e convenções de nome de arquivo casem com a linguagem e o framework deste código, não com um template OOP genérico. Não exaustiva: o bastante para tornar a estrutura inequívoca.
- Mapa de bounded contexts (quando DDD se aplica)

Pergunte: *"Esta direção resolve a dor que você descreveu? Há restrições ou preferências que deveriam mudar esta proposta?"*

**PARE:** não avance para o Passo 6 até o usuário confirmar explicitamente a direção recomendada.

Se a direção não convergiu depois de 3 rodadas de revisão, use `framework:collaborative-judgment` para trazer as tensões específicas não resolvidas (ex.: visão vs restrições, simplicidade vs completude) e peça ao usuário para decidir em vez de continuar iterando.

Este passo é um ponto de parada válido. Se o time só precisa do atual + direção recomendada acordados, a sessão pode terminar aqui. Nesse caso, **rode o Passo 7 imediatamente** para persistir o que foi acordado. Seções ainda não alcançadas devem aparecer na tabela Session Status como `pending`: não as omita. A avaliação de lacunas e os primeiros movimentos podem ser concluídos numa sessão de acompanhamento.

---

### Passo 6: Avaliação de lacunas e primeiros movimentos

**Avaliação de lacunas: apenas itens estruturais:**
- Must change -- movimentos estruturais exigidos para alcançar a direção recomendada
- Should change -- violações que valem ser tratadas enquanto o trabalho é feito
- Explicitly defer -- itens nomeados fora de escopo por ora (não esquecidos)
- Leave alone -- módulos ou camadas cuja direção de dependência já casa com a direção recomendada e em que nenhuma violação foi achada na varredura. Nomeie-os explicitamente para protegê-los de mudança desnecessária.

Não inclua itens táticos (nomenclatura, cobertura de testes, estilo de código): são preocupações de execução tratadas por `lt-code-forge` e `lt-refactor-safely`.

**Primeiros movimentos**: não um backlog completo. As 2 a 3 decisões estruturais mais importantes a tomar em seguida.

Granularidade certa: uma camada introduzida, um seam isolado, uma dependência invertida. Não "melhorar a camada de domínio" (amplo demais). Não "renomear este método" (estreito demais).

Para cada primeiro movimento:
- Que mudança estrutural fazer
- Por que esta primeiro: o que ela destrava
- Qual molécula usar:
  - Movimento estrutural (código existente muda de lugar ou responsabilidade) → `lt-refactor-safely`
  - Estrutura nova (uma camada, interface ou módulo que ainda não existe) → `lt-design-blueprint` → `lt-code-forge`
- **Affected modules:** arquivos/diretórios específicos da varredura da Current Architecture
- **Depends on:** `[Move N]` ou `none`: torna a sequência explícita
- **Done when:** critério de sucesso estrutural, p. ex.: "domain/ tem zero imports de infrastructure/", "todas as chamadas de banco passam por uma interface de repositório", "routes/ não contém lógica de negócio"

Pergunte: *"Estes primeiros movimentos casam com a capacidade do seu time e com o que você quer atacar primeiro?"*

**PARE:** não avance para o Passo 7 até o usuário confirmar a avaliação de lacunas e os primeiros movimentos.

---

### Passo 7: Escrever o documento de insights

Produza `clients/<id>/squad/knowledge/lattice/insights/architecture.md`. Crie o diretório `clients/<id>/squad/knowledge/lattice/insights/` se não existir.

**Estrutura obrigatória:**

```markdown
# Architecture Compass - [Nome do Repositório]

## Session Status
| Phase | Status | Agreed |
|---|---|---|
| Scan + Interview | complete | - |
| Current Architecture | agreed | [data] |
| Recommended Direction | agreed | [data] |
| Gap Assessment | agreed | [data] |
| First Moves | agreed | [data] |

## Repository Identity
Linguagem, framework, tamanho, fronteira de escopo, restrições de entrega, contexto do time.

## Why We're Doing This
A plataforma em chamas: vinda da entrevista. O que está quebrando hoje.
Tentativas anteriores e o que as interrompeu.

## Team Vision & Guardrails
O que o time quer alcançar (respostas do Ato 3: literais + interpretação arquitetural).
Restrições e áreas intocáveis (respostas do Ato 4).
Estes são insumos arquiteturais que moldam diretamente a Recommended Direction.

## Archaeology Findings
Candidatos a código morto. Duplicatas a reconciliar.
Acoplamento implícito. Pontos de integração ocultos. Ganhos rápidos.

## Domain Map
Domínio central. Seams naturais. Bounded contexts (se aplicável).

## Current Architecture
Drift ou mismatch, com justificativa.
Estrutura de camadas. Inventário de módulos.
[Diagrama Mermaid: camadas e violações]
Violações principais: específicas e nomeadas.

## Recommended Direction
Estilo de arquitetura e justificativa.
Definições de camada e regras de dependência.
[Diagrama Mermaid: alvo limpo]
[Árvore de pastas-alvo anotada]
[Mapa de bounded contexts, se aplicável]

## Gap Assessment
Must change / Should change / Explicitly defer / Leave alone.

## First Moves
[Move 1] - o quê, por que primeiro, qual molécula, módulos afetados, depende de, pronto quando
[Move 2] - o quê, por que primeiro, qual molécula, módulos afetados, depende de, pronto quando
[Move 3] - o quê, por que primeiro, qual molécula, módulos afetados, depende de, pronto quando (se aplicável)

## Progress Log
[Acrescente em toda sessão subsequente: AAAA-MM-DD - fase revisitada, o que mudou, novos achados]
```

Use a data de hoje no formato AAAA-MM-DD onde quer que `[data]` apareça na tabela Session Status.

Nas sessões seguintes que retomarem este documento, acrescente uma entrada ao Progress Log antes de fechar: data, qual fase foi revisitada, o que mudou, quaisquer novos achados que surgiram.

## Na Alia

- **Onde entra**: no passo IDENTIFICA do protocolo (engine/orchestration.md), antes de qualquer desenho ou refatoração em escala num Client com `codePath`. Orienta: não executa transformação. Os primeiros movimentos aprovados viram Tasks delegadas (`lt-refactor-safely` ou `lt-design-blueprint` + `lt-code-forge`).
- **Quem usa**: a Alia coordenando a entrevista com o CEO (rodada curta, uma vez, com recomendação), ou o Specialist arquiteto/tech lead do squad do Client quando a Alia o delegar a varredura. A Alia lê o `codePath` em `clients/<id>/client.md` para saber onde varrer.
- **Onde grava**: `clients/<id>/squad/knowledge/lattice/insights/architecture.md`. Mapa de arquitetura velho passa calado se ninguém atualizar: o Progress Log e a verificação de obsolescência de 30 dias do Passo 1 existem para isso.
- **Quando usar a da casa em vez desta**: para o mapa do codebase em si (grafo de conhecimento), use o `graphify` da casa; esta skill produz o documento de decisão arquitetural, não o grafo.
