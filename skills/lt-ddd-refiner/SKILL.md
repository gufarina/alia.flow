---
name: lt-ddd-refiner
description: "Conduz uma conversa estruturada para definir os guardrails de DDD no desenho de domínio de um repositório. Produz o documento formal ddd-principles.md, que o átomo lt-domain-driven-design usa como override. Use na abertura de um Client com codePath, antes de o Specialist técnico modelar domínio ou escrever código, ou ao definir regras de agregado."
trigger: configurar DDD, definir regras de domínio, princípios de DDD, me ajuda a definir meus padrões de domínio, regras de agregado, guardrails de domínio
provenance: "techygarg/lattice@MIT (Rahul Garg), importado 2026-12-02 TASK-1221"
layer: refiner
---

# Refinador de DDD

## O que isto produz

- **Saída**: `clients/<id>/squad/knowledge/lattice/standards/ddd-principles.md` (ou um caminho customizado em `clients/<id>/squad/knowledge/lattice/config.yaml` → `paths.ddd_principles`)
- **Dois modos**:
  - **Overlay** (`mode: overlay`): um documento enxuto com apenas as seções que diferem dos padrões. O átomo lt-domain-driven-design lê primeiro seus padrões embutidos e depois aplica por cima as seções deste documento. Este é o caso comum esperado.
  - **Override** (`mode: override`): um documento autônomo abrangente que substitui por completo os padrões embutidos do átomo. Para times com princípios de modelagem de domínio fundamentalmente diferentes.
- **Modo padrão**: Overlay. Produz apenas o que o usuário quer mudar
- **Chave de configuração**: `paths.ddd_principles` em `clients/<id>/squad/knowledge/lattice/config.yaml`
- **Template**: Leia `./assets/template.md` para a estrutura completa do documento, o conteúdo padrão e os comentários de orientação da entrevista

## Esclarecimento de escopo

Esta skill define as *regras do ofício de domínio*, não o modelo de domínio em si. O modelo de domínio evolui com as funcionalidades; este documento define os guardrails. Cobre apenas os padrões táticos de DDD, não o DDD estratégico (sem context mapping, sem topologia de microsserviços, sem integração de bounded contexts).

## Antes de começar

### Verifique se há documentos existentes

Antes de iniciar a entrevista, verifique se já existe um documento customizado:

1. Leia `clients/<id>/squad/knowledge/lattice/config.yaml`. O `paths.ddd_principles` aponta para um arquivo?
2. Se sim, leia esse arquivo. Pergunte ao usuário:
   - "Você já tem um documento customizado de princípios de DDD. Quer **revisá-lo** (atualizar seções específicas), **começar do zero** (nova entrevista) ou **acrescentar a ele** (novas seções)?"
   - Revisar: carregue o documento existente, percorra apenas as seções que o usuário quer mudar e atualize no lugar.
   - Começar do zero: siga o fluxo completo de entrevista abaixo.
   - Acrescentar: pule para a parte "Novas seções" da entrevista.
3. Se não houver config nem documento existente, siga o fluxo completo de entrevista.

### Varra o repositório

Procure sinais que alimentem a conversa:

- **Pasta de domínio**: existe uma pasta `domain/` (ou `core/`, `model/`)? O que há dentro?
- **Agregados existentes**: há entidades, value objects, aggregate roots? Como estão estruturados?
- **Padrões anêmicos**: as entidades são portadoras de dados ou têm comportamento?
- **Padrões de identidade**: IDs tipados, UUIDs crus, IDs gerados pelo banco?
- **Padrões de evento**: eventos de domínio são usados? Com qual convenção de nomes?
- **Docs de arquitetura**: alguma documentação de DDD, ADRs, glossários de domínio?

Compartilhe os achados relevantes com o usuário no começo: "Percebi que seu projeto já tem [padrões X]. Vou usar isso como contexto."

Se o projeto for novo e sem código, siga com os padrões puros como ponto de partida.

## Escolha do modo

A primeira decisão da conversa. Apresente as três opções:

"Como você gostaria de definir seus princípios de DDD?

1. **Customizar seções específicas** (overlay): mantém os padrões e muda só o que difere no seu projeto. Produz um documento enxuto. A maioria dos times escolhe esta.
2. **Definir tudo do zero** (override): percorre todas as seções e produz um documento autônomo abrangente.
3. **Acrescentar só seções específicas do projeto** (overlay com adições): mantém todos os padrões como estão e acrescenta novas seções para as regras específicas do seu time (ex.: glossário de linguagem ubíqua, fronteiras de bounded context).

Os padrões cobrem bem os padrões táticos de DDD. A Opção 1 é recomendada, a menos que sua abordagem de modelagem de domínio seja fundamentalmente diferente."

Mapeie a escolha:
- Opções 1 e 3 → `mode: overlay`
- Opção 2 → `mode: override`

## Abordagem de facilitação

### Estilo de conversa

- **Uma seção por vez.** Não despeje todas as perguntas de uma vez. Percorra o template em sequência.
- **Padrões primeiro.** Em cada seção, resuma brevemente o padrão e pergunte se corresponde. Não leia o padrão inteiro literalmente: resuma os pontos-chave e pergunte.
- **Registre decisões, não a discussão.** O documento de saída se lê como uma especificação, não como ata de reunião. "Conversamos sobre X e decidimos Y" está errado. "Y" está certo.
- **Sonde, não interrogue.** Use as perguntas de aprofundamento dos comentários de orientação do template como acompanhamento quando a resposta do usuário for ambígua, não como checklist.

### Para o modo overlay

Isto deve ser rápido. Muitas seções serão "manter como está".

1. Apresente brevemente o padrão de cada seção (um resumo de 2 a 3 frases, não o conteúdo completo).
2. Pergunte: "Isto corresponde ao seu projeto, ou você gostaria de mudar?"
3. Se o usuário disser que corresponde → pule (a seção NÃO aparecerá na saída).
4. Se o usuário quiser mudanças → aprofunde nessa seção, converse sobre os detalhes, registre as mudanças.
5. No fim, pergunte: "Quer acrescentar alguma seção que não está nos padrões?" (ex.: glossário de linguagem ubíqua, escopo de bounded context).
6. Só as seções que o usuário mudou ou acrescentou aparecem no documento de saída.

### Para o modo override

Este é minucioso. Cada seção recebe atenção e aparece na saída.

1. Percorra cada seção em detalhe completo.
2. O usuário confirma, modifica ou substitui cada seção.
3. Todas as seções aparecem na saída: os padrões nas que não mudaram, a versão do usuário nas que mudaram.

### Cenários comuns

- **"Concordo com tudo"** → Nenhum documento customizado é necessário. Diga ao usuário: "Os padrões embutidos já estão ativos e correspondem às suas preferências. Não precisa de documento customizado: o átomo lt-domain-driven-design usará os padrões automaticamente."
- **"Concordo, exceto uma seção"** → Modo overlay, entreviste só essa seção.
- **"Temos entidades anêmicas e queremos corrigir isso"** → Overlay §2 (padrões de entidade, o antipadrão anêmico está embutido na seção) + §9 (verificações de entidade).
- **"Ainda não usamos eventos de domínio"** → Overlay §5 (eventos de domínio) com abordagem simplificada ou nota de remoção. Verifique também a §1 (coordenação entre agregados, o antipadrão está embutido na seção).
- **"Nossos agregados são grandes demais"** → Overlay §1 (desenho de agregado, o antipadrão do agregado deus está embutido na seção) + §8 (guia de decomposição).
- **"Queremos acrescentar um glossário de linguagem ubíqua"** → Overlay apenas com a nova §10.

## Guia de entrevista seção a seção

Leia `./assets/template.md` e siga os comentários `<!-- INTERVIEW GUIDANCE: -->` de cada seção. Esses comentários contêm as perguntas específicas, as perguntas de aprofundamento e o que é customizável versus fixo.

### Tabela de dependência entre seções

Decisões em seções iniciais afetam as posteriores. Quando o usuário mudar uma seção inicial, sinalize as seções dependentes:

| Decisão em | Afeta | Como |
|------------|-------|------|
| §1 Fronteiras de agregado | §6 (repositórios), §5 (eventos), §8 (decomposição) | Um repositório por aggregate root; eventos para coordenação entre agregados |
| §1 Limites de tamanho | §8 (gatilhos de decomposição) | Limites customizados mudam os sinais de alerta de decomposição |
| §2 Estratégia de identidade da entidade | §3 (value objects de ID tipado), §6 (assinaturas de repositório) | IDs tipados precisam ser value objects; o findById do repositório usa IDs tipados |
| §3 Catálogo de value objects | §2 (campos da entidade) | Novos value objects aparecem nas definições de entidade |
| §5 Padrões de evento | §1 (coordenação entre agregados) | Eventos são o mecanismo de consistência entre agregados |
| §6 Padrões de repositório | §1 (identificação do aggregate root) | Só os roots têm repositórios |

Quando uma dependência for acionada, avise o usuário: "Como você mudou [X], devemos revisar também [Y], que é afetada por essa decisão."

### Fluxo por seção específico do overlay

Para cada uma das 9 seções:

1. Resuma os pontos-chave da seção em 2 a 3 frases.
2. Pergunte: "Isto corresponde ao seu projeto?"
3. **Sim** → passe para a próxima seção. Esta seção não aparecerá na saída.
4. **Não** → aprofunde nos detalhes da seção usando a orientação do template. Produza a versão do usuário.
5. Depois das 9 seções, pergunte sobre novas seções.

### Fluxo por seção específico do override

Para cada uma das 9 seções:

1. Apresente o conteúdo completo da seção.
2. Pergunte: "Isto funciona como está, ou você gostaria de modificar?"
3. **Como está** → inclua o conteúdo padrão na saída sem mudanças.
4. **Modificar** → converse sobre as mudanças, produza a versão modificada.
5. Depois das 9 seções, pergunte sobre novas seções.
6. Todas as seções vão na saída.

## Montagem da saída

### Para o modo overlay

1. Frontmatter YAML: `mode: overlay`
2. Texto de preâmbulo de overlay (do template)
3. Sumário listando apenas as seções incluídas
4. Apenas as seções que o usuário mudou ou acrescentou
5. Cada seção deve ser autônoma: é uma substituição completa daquela seção nos padrões. Não escreva diffs nem seções parciais.
6. Os títulos de seção devem coincidir exatamente com os de `defaults.md` (o átomo associa as seções pelo título)
7. As novas seções (§10+) entram depois das seções padrão
8. Rodapé com nome do projeto, data e modo

### Para o modo override

1. Frontmatter YAML: `mode: override`
2. Texto de preâmbulo de override (do template)
3. Sumário completo (todas as 10+ seções)
4. Todas as seções: padrões nas que não mudaram, versão do usuário nas que mudaram, novas seções no fim
5. Rodapé com nome do projeto, data e modo

### Para os dois modos

Remova da saída todos os comentários `<!-- INTERVIEW GUIDANCE: -->`. O documento final é uma especificação limpa.

**Determine o caminho de saída:**
1. Se `clients/<id>/squad/knowledge/lattice/config.yaml` existir e tiver `paths.ddd_principles`, use esse caminho.
2. Caso contrário, use por padrão `clients/<id>/squad/knowledge/lattice/standards/ddd-principles.md`.

**Escreva o documento:**
1. Crie o diretório `clients/<id>/squad/knowledge/lattice/standards/` (e o pai `clients/<id>/squad/knowledge/lattice/`) se não existir.
2. Escreva o documento no caminho determinado.

**Atualize a configuração:**
1. Se `clients/<id>/squad/knowledge/lattice/config.yaml` não existir, crie-o com:
   ```yaml
   paths:
     ddd_principles: clients/<id>/squad/knowledge/lattice/standards/ddd-principles.md
   ```
2. Se `clients/<id>/squad/knowledge/lattice/config.yaml` existir mas não tiver `paths.ddd_principles`, adicione a chave. Preserve todo o conteúdo existente.
3. Se `clients/<id>/squad/knowledge/lattice/config.yaml` existir e já tiver a chave, não há mudança de config.

**Confirme ao usuário:**
"Seu documento de princípios de DDD foi escrito em `[CAMINHO]` no modo **[overlay|override]**. O átomo lt-domain-driven-design agora o usará [por cima dos padrões | no lugar dos padrões]."

## Verificações de qualidade do documento

Antes de escrever o documento final, confira:

### Verificações do modo overlay

- [ ] Cada seção incluída é autônoma e completa (não é um diff nem uma seção parcial)
- [ ] Os títulos das seções coincidem exatamente com os de `defaults.md` (para o átomo associar as seções)
- [ ] Nenhum comentário `<!-- INTERVIEW GUIDANCE: -->` sobrou
- [ ] O frontmatter tem `mode: overlay`
- [ ] Só as seções mudadas/acrescentadas estão incluídas: as que não mudaram foram omitidas

### Verificações do modo override

- [ ] Toda seção do template está presente (§1 a §9, mais as novas seções)
- [ ] A terminologia é consistente em todas as seções
- [ ] Os exemplos de código usam pseudocódigo (agnóstico de linguagem, no mesmo estilo de defaults.md)
- [ ] O checklist de validação (§9) é consistente com as regras definidas de §1 a §7
- [ ] Os avisos de antipadrão embutidos se alinham com os padrões definidos em suas respectivas seções
- [ ] Nenhum comentário `<!-- INTERVIEW GUIDANCE: -->` sobrou
- [ ] O frontmatter tem `mode: override`
- [ ] O documento é legível como especificação autônoma

### Os dois modos

- [ ] O frontmatter é YAML válido com o valor de modo correto
- [ ] O documento é markdown bem formatado
- [ ] O arquivo de config (`clients/<id>/squad/knowledge/lattice/config.yaml`) foi atualizado corretamente
- [ ] O caminho de saída existe e é gravável

## Na Alia

- **Passo do protocolo**: entra no passo 3 (DELEGA), antes de o Specialist técnico modelar domínio ou escrever código num Client com `codePath`, quando o Client ainda não tem `standards/ddd-principles.md` ou quer mudar as regras de agregado.
- **Quem usa**: a Alia coordenando a abertura do Client, ou o Specialist técnico (`{client}-{papel}`) de backend/domínio. O `codePath` sai de `clients/<id>/client.md`.
- **Onde grava**: `clients/<id>/squad/knowledge/lattice/standards/ddd-principles.md`, mais `paths.ddd_principles` em `clients/<id>/squad/knowledge/lattice/config.yaml`.
- **Conferência**: o documento é um Artifact que resolve em disco e passa pelo Quality Gate (`engine/governance/quality-gate.md`) no passo 5 (FECHA).
