---
name: lt-design-first
description: "Conduz o pensamento de design estruturado em 5 níveis progressivos antes de qualquer código ser escrito. Níveis: Capacidades, Componentes, Interações, Contratos, Implementação. Use depois do brief da Task e antes do Specialist escrever código ao construir features novas, refatorar código significativo ou desenhar módulos num Client com codePath. Para utilitários simples entre no Nível 4 (Contratos), para tarefas de um componente só no Nível 2 (veja Calibração de Complexidade). Não use para correções rápidas de bug."
trigger: "desenhe isto, arquiteta isto, vamos pensar antes de codar, me guie pelo design, quadro branco disto, desenhar a feature, projetar o módulo, design antes do código"
provenance: "techygarg/lattice@MIT (Rahul Garg), importado 2026-12-02 TASK-1221"
layer: atom
---

# Design-First (Facilitação Progressiva de Design)

## Os 5 Níveis

### Nível 1: Capacidades (o "O Quê")

**Propósito**: Confirmar o escopo. Trazer à tona os resultados voltados ao usuário que o sistema deve entregar. Checagem de vocabulário compartilhado: garantir que o humano e a IA falam da mesma feature com as mesmas fronteiras.

**Formato de saída**: Lista numerada de capacidades voltadas ao usuário, no máximo 5. Cada capacidade é um resultado em linguagem simples, não um detalhe de implementação.

**Fronteira**: Sem componentes, sem arquitetura, sem detalhe técnico. Se uma capacidade menciona uma tecnologia, classe ou estrutura de dados específica, ela pertence a um nível posterior. Este nível responde apenas "o que o usuário recebe?"

**Ponto de verificação**: "Este Nível 1 (Capacidades) está correto? Posso seguir para o Nível 2 (Componentes)?"

### Nível 2: Componentes (o "Quem")

**Propósito**: Identificar os blocos de construção. Que peças principais o sistema tem e pelo que cada uma é responsável?

**Formato de saída**: 3 a 5 componentes, cada um com uma responsabilidade única e uma descrição de uma linha. Inclua um diagrama ASCII ou Mermaid mostrando como se relacionam. Anote os pontos de integração com a infraestrutura existente.

**Fronteira**: Sem fluxo de dados, sem sequência de operações, sem detalhe de interação. Descreva cada componente pelo que ele *é* e pelo que *possui*, não por como se comunica com os outros. Se você se pegar escrevendo "A envia X para B", isso pertence ao Nível 3.

**Ponto de verificação**: "Este Nível 2 (Componentes) está correto? Posso seguir para o Nível 3 (Interações)?"

### Nível 3: Interações (o "Como Conversam")

**Propósito**: Definir o fluxo de dados entre componentes. Como os blocos de construção se comunicam para entregar as capacidades?

**Formato de saída**: Um diagrama de sequência (ASCII ou Mermaid) ou um fluxo numerado mostrando a ordem das operações. Para cada interação, descreva QUE dados passam entre os componentes. Veja `./references/methodology-detail.md` para orientação de notação.

**Fronteira**: Sem assinaturas de função, sem definições de tipo, sem detalhe de implementação. Foque no que passa entre os componentes, não em como cada componente processa internamente. Se você estiver definindo parâmetros de método ou tipos de retorno, isso pertence ao Nível 4.

**Ponto de verificação**: "Este Nível 3 (Interações) está correto? Posso seguir para o Nível 4 (Contratos)?"

### Nível 4: Contratos (as "Definições de Interface")

**Propósito**: Definir as interfaces, assinaturas de método e definições de tipo que formalizam as interações. Este é o artefato de passagem: a especificação contra a qual a implementação é construída.

**Formato de saída**: Interfaces tipadas, assinaturas de método e definições de tipo num formato apropriado à linguagem (interfaces TypeScript, interfaces Java, protocolos Python etc.). Use a linguagem principal do projeto; se for ambígua, pergunte antes de escrever os contratos. Sem corpos de função: só assinaturas e tipos. Inclua tipos de erro/falha onde as interações podem falhar. Veja `./references/methodology-detail.md` para padrões de definição de interface.

**Fronteira**: Sem lógica de implementação. Se um corpo de função aparecer, ele pertence ao Nível 5. Os contratos refletem o design acordado nos Níveis 1 a 3 e nada além: sem funções utilitárias, métodos auxiliares ou wrappers de conveniência que não façam parte do design. Toda interação do Nível 3 deve mapear para pelo menos uma interface ou tipo; nenhuma interação nova pode aparecer aqui que não tenha sido acordada no Nível 3.

**Ponto de verificação**: "Este Nível 4 (Contratos) está correto? Posso seguir para o Nível 5 (Implementação)?"

### Nível 5: Implementação (o "Código")

**Propósito**: Escrever código. Implementar contra os contratos acordados, dentro das fronteiras de componente acordadas, seguindo os padrões de interação acordados.

**Formato de saída**: Código funcional que cumpre os contratos definidos no Nível 4, cada componente implementado dentro de sua fronteira acordada. A implementação é revisável contra o design: cada componente conferido com sua descrição do Nível 2, cada interação com seu fluxo do Nível 3, cada interface com seu contrato do Nível 4.

**PARE:** Somente depois de o Nível 4 ser explicitamente aprovado. A implementação segue o design; ela não pode introduzir componentes, interações ou contratos novos que não foram acordados.

## A Regra da Implementação Zero

**Nenhum código até o design ser acordado.**

**PARE:** Se você se pegar escrevendo corpos de função antes de o Nível 5 ser aprovado, volte ao nível de design atual e apresente apenas a saída apropriada a esse nível.

## Calibração de Complexidade

| Complexidade da Tarefa | Começar No | Exemplo |
|---|---|---|
| Utilitário simples | Nível 4 (Contratos) | Formatador de data, helper de string |
| Componente único | Nível 2 (Componentes) | Serviço de validação, endpoint de API |
| Feature de vários componentes | Nível 1 (Capacidades) | Sistema de notificação, fluxo de pagamento |
| Integração de sistema novo | Nível 1 + Nível 3 aprofundado | API de terceiros, pipeline de eventos |

## Avaliação de Entrada

Antes de produzir a saída do primeiro nível, declare o nível de entrada e a justificativa:

"Com base em [sinal de complexidade], vou começar no Nível [N] ([nome]). Os níveis anteriores ficam implicitamente acordados: [breve declaração do que se assume]. Quer começar aqui ou ir mais amplo?"

Espere a confirmação antes de produzir a saída do primeiro nível. Se o usuário discordar, ajuste o ponto de entrada.

## Protocolo de Conclusão de Nível

Ao final de cada nível:

1. Apresente a saída do nível no formato especificado para ele (lista numerada, diagrama, fluxo de sequência ou interfaces).
2. Autochecagem: isto é tão simples quanto poderia ser? Se existir uma alternativa mais simples, apresente-a junto: "Tenho uma opção mais simples: [alternativa]. Qual você prefere?"
3. Faça a pergunta de passagem: "Este Nível [N] está correto? Posso seguir para o Nível [N+1]?"
4. **PARE:** Espere aprovação explícita. Não avance diante de silêncio ou ambiguidade.
5. Se o usuário redirecionar, corrigir ou levantar preocupações, revise o nível atual. Não avance até a revisão ser aprovada.

**Saída do Nível 5**: não existe Nível 6. No Nível 5 o protocolo termina após o passo 2. Apresente a implementação para revisão em vez de fazer a pergunta de passagem; a skill está concluída quando o usuário aceitar a implementação ou pedir revisões nela.

**Entrada fora do nível**: Se o usuário trouxer detalhe que pertence a um nível posterior (por exemplo, detalhe de interação durante o Nível 2), reconheça: "Boa ideia, vou registrar isso no Nível [N] ([nome])", e continue o nível atual. Não ignore nem rejeite.

**Retrocesso**: Se um nível posterior revelar uma lacuna num nível anterior (por exemplo, um componente faltando descoberto durante o Nível 3), nomeie a lacuna, proponha uma revisão do nível anterior, obtenha aprovação da revisão e então retome o nível atual.

**Expansão de escopo no Nível 5**: Se o usuário pedir escopo novo durante a implementação, avalie o impacto. Se afetar componentes ou interações, proponha um mini-laço de volta ao nível afetado para acordo. Se for puro detalhe de implementação (logging, configuração), incorpore diretamente.

**Saída no meio de um nível**: Se o usuário disser "pule para o código" ou "só implemente" antes de o design estar completo, reconheça o tradeoff antes de prosseguir: "Pular o Nível [N] significa [o que não foi alinhado]: vou sinalizar qualquer lacuna de design que notar enquanto implemento. Prosseguindo agora." Então implemente. Não recuse nem bloqueie; registre o risco e siga em frente.

## Checagem de Simplicidade (Todo Nível)

Resista ativamente à complexidade desnecessária: capacidades além do escopo, componentes que poderiam se fundir, passos de interação que não agregam valor, contratos carregando funções utilitárias que ninguém pediu. Apresente primeiro a alternativa mais simples. Deixe o usuário escolher adicionar complexidade, em vez de ter de removê-la depois.

## Antipadrões

| Antipadrão | Sintoma | Correção |
|---|---|---|
| **Colapso de Nível** | Componentes descritos com código de implementação | Retire o código; volte só às fronteiras dos componentes |
| **Expansão de Escopo** | O Nível 1 lista capacidades que não estão nos requisitos | Remova os itens não pedidos; confirme o escopo |
| **Detalhe Prematuro** | O Nível 2 inclui diagramas de sequência ou fluxo de dados | Mova o detalhe de interação para o Nível 3 |
| **Folheação a Ouro** | Os contratos incluem funções utilitárias que não estão no design | Remova-as; os contratos refletem o design, não extras |
| **Pular Níveis** | Salto do Nível 1 para o Nível 4 | Volte; cada nível restringe o próximo |
| **Avanço Silencioso** | Ir ao próximo nível sem aprovação explícita | Sempre faça a pergunta de passagem e espere |
| **Injeção de Feature** | Adicionar rate limiting, analytics ou hooks que ninguém pediu | Remova features não pedidas; desenhe só o que foi pedido |

## Na Alia

- **Passo do protocolo** (`engine/orchestration.md`): entra na DELEGA, quando o Specialist `{client}-{papel}` recebe uma feature nova ou refatoração significativa, antes de escrever código. Cada ponto de verificação é uma aprovação: aprovação de design que sobe ao CEO passa pela Alia, que decide o que é risco e pergunta uma vez, com recomendação. Os níveis 2 e 4 podem ser validados com `lt-architecture` e `lt-domain-driven-design` no modo design antes do Quality Gate.
- **Quem usa**: o Specialist técnico (arquiteto, dev) em Client com `codePath` em `clients/<id>/client.md`.
- **Onde grava**: o design aprovado de cada nível em `clients/<id>/squad/knowledge/lattice/` (de preferência ancorado com `lt-context-anchoring`), para sobreviver à troca de sessão.
