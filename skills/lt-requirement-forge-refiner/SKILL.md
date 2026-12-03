---
name: lt-requirement-forge-refiner
description: "Conduz uma conversa estruturada para definir os padrões de requisitos de um projeto: definições de épico e feature, estrutura de cenário, formato de critério de aceite, notação de prioridade, fluxo de status e convenções de nomes. Produz o requirement-standards.md formal, que o átomo lt-requirement-quality lê por resolução de config. Use na abertura de um Client, antes de escrever os requisitos de uma feature, ou quando o time quiser padronizar como as features são estruturadas."
trigger: configurar padrões de requisitos, definir padrões de feature, configurar o requirement forge, definir como as features devem ser estruturadas, refinador de requisitos
provenance: "techygarg/lattice@MIT (Rahul Garg), importado 2026-12-02 TASK-1221"
layer: refiner
---

# Refinador de Requirement Forge

## O que isto produz

- **Saída**: `clients/<id>/squad/knowledge/lattice/standards/requirement-standards.md` (ou um caminho customizado em `clients/<id>/squad/knowledge/lattice/config.yaml` → `paths.requirement_standards`)
- **Dois modos**:
  - **Overlay** (`mode: overlay`): um documento enxuto com apenas as seções que diferem dos padrões embutidos. O átomo `lt-requirement-quality` lê primeiro seu `defaults.md` embutido e depois aplica por cima as seções deste documento. Este é o caso comum esperado.
  - **Override** (`mode: override`): um documento autônomo abrangente que substitui por completo os padrões embutidos do átomo. Para times cujo processo de produto difere fundamentalmente dos padrões.
- **Modo padrão**: Overlay. Produz apenas o que o time quer mudar
- **Chave de configuração**: `paths.requirement_standards` em `clients/<id>/squad/knowledge/lattice/config.yaml`
- **Consumido por**: átomo `lt-requirement-quality` (via resolução de config) → molécula `lt-requirement-forge` (que compõe o átomo)
- **Template**: Leia `./assets/template.md` para a estrutura completa do documento, o conteúdo padrão e os comentários de orientação da entrevista

## Esclarecimento de escopo

Este refinador define como os requisitos são *estruturados e expressos* neste projeto. Ele não define:

- O que construir (isso é trabalho da molécula lt-requirement-forge)
- Arquitetura ou desenho técnico (isso é do lt-architecture-refiner)
- Padrões de modelagem de domínio (isso é do lt-ddd-refiner)

Os padrões produzidos aqui respondem: o que é um épico, o que é uma feature, o que é um cenário, como os critérios de aceite (ACs) são escritos, como as features são nomeadas e priorizadas. Essas são as regras que o átomo `lt-requirement-quality` impõe: a molécula compõe o átomo e herda essas regras automaticamente.

## Antes de começar

### Verifique se há um documento de padrões existente

1. Leia `clients/<id>/squad/knowledge/lattice/config.yaml` e confira `paths.requirement_standards`.
2. Se o caminho existir, leia esse arquivo. Pergunte ao usuário:
   - "Você já tem um documento de padrões de requisitos. Quer **revisá-lo** (atualizar seções específicas), **começar do zero** (nova entrevista) ou **acrescentar a ele** (novas seções)?"
   - Revisar: carregue o documento existente, percorra apenas as seções que o usuário quer mudar, atualize no lugar.
   - Começar do zero: siga o fluxo completo de entrevista abaixo.
   - Acrescentar: pule para a parte "Novas seções" da entrevista.
3. Se não houver config nem documento existente, siga a entrevista completa.

### Faça duas perguntas de orientação primeiro

Antes da entrevista formal, pergunte:

1. "Seu time já tem um jeito de escrever requisitos: algum PRD, template de Confluence ou convenção de Jira que eu deva conhecer?"
2. "Há algum domínio de produto ou terminologia específica que eu deva conhecer antes de definirmos os padrões?"

Essas duas perguntas são a única escuta livre antes de a entrevista estruturada começar. Sintetize o que ouvir e leve adiante: não faça perguntas de acompanhamento nesta etapa.

## Escolha do modo

Apresente as três opções:

"Como você gostaria de definir seus padrões de requisitos?

1. **Customizar seções específicas** (overlay): mantém os padrões embutidos e muda só o que difere no seu projeto. Produz um documento enxuto. A maioria dos times escolhe esta.
2. **Definir tudo do zero** (override): percorre todas as seções e produz um documento autônomo abrangente.
3. **Acrescentar só seções específicas do projeto** (overlay com adições): mantém todos os padrões como estão e acrescenta novas seções, como terminologia de domínio ou fluxos de status customizados.

Os padrões embutidos cobrem bem as práticas padrão de especificação de produto. A Opção 1 é recomendada, a menos que as convenções do seu time sejam fundamentalmente diferentes."

Mapeie a escolha:
- Opções 1 e 3 → `mode: overlay`
- Opção 2 → `mode: override`

## Abordagem de facilitação

### Estilo de conversa

- **Uma seção por vez.** Não apresente todas as perguntas de uma vez. Percorra o template em sequência.
- **Padrões primeiro.** Em cada seção, resuma brevemente o padrão e pergunte se corresponde. Não leia os padrões literalmente: resuma os pontos-chave e pergunte.
- **Proponha, não apenas pergunte.** Quando a resposta do usuário for ambígua, proponha a interpretação mais razoável e peça que confirme ou corrija. "Parece que você quer prioridades MoSCoW, então 'Must', 'Should', 'Could', 'Won't'. Está certo?"
- **Registre decisões, não a discussão.** O documento de saída se lê como uma especificação. "Conversamos sobre X e decidimos Y" está errado. "Y" está certo.
- **Desafie definições fracas.** Se o usuário definir "feature" de forma tão ampla que englobaria um épico inteiro, conteste: "Esse escopo parece um épico. Uma feature deve poder ser desenhada de forma independente numa sessão do lt-design-blueprint. Podemos apertar a definição?"

### Para o modo overlay

Isto deve ser rápido. Muitas seções serão "manter como está".

1. Apresente o padrão de cada seção em 2 a 3 frases.
2. Pergunte: "Isto corresponde ao seu projeto, ou você gostaria de mudar?"
3. Se corresponder → pule (a seção NÃO aparecerá na saída).
4. Se houver mudanças → converse sobre os detalhes, registre as mudanças.
5. Depois de todas as seções, pergunte: "Há algo a acrescentar que não esteja coberto: terminologia específica do domínio, campos customizados, convenções do time?"
6. Só as seções mudadas ou acrescentadas aparecem no documento de saída.

### Para o modo override

Cada seção recebe atenção e aparece na saída.

1. Percorra cada seção em detalhe completo.
2. O usuário confirma, modifica ou substitui cada seção.
3. Todas as seções aparecem na saída.

### Cenários comuns

- **"Concordo com tudo"** → Nenhum documento customizado é necessário. "Os padrões embutidos já estão ativos. Não precisa de documento customizado: o lt-requirement-forge usará os padrões automaticamente."
- **"Usamos prioridades MoSCoW"** → Overlay só da §6.
- **"Chamamos de 'casos de uso', não 'cenários'"** → Overlay §4 (renomear + atualizar qualquer descrição que referencie "scenario").
- **"Temos um fluxo de status mais longo"** → Overlay §7.
- **"Temos termos específicos do domínio que devem ser consistentes"** → Overlay com adições: acrescentar a §9 Domain Terminology.
- **"Nossas features tendem a ser maiores"** → Overlay §2 e §4: ajustar os sinais de tamanho e a contagem máxima de cenários.

## Guia de entrevista seção a seção

Leia `./assets/template.md` e siga os comentários `<!-- INTERVIEW GUIDANCE: -->` de cada seção. Esses comentários contêm perguntas específicas, perguntas de aprofundamento e o que é customizável versus fixo.

### Tabela de dependência entre seções

| Decisão em | Afeta | Como |
|---|---|---|
| §2 Definição de tamanho da feature | §4 contagem de cenários | Features maiores toleram mais cenários; features mais enxutas precisam de um teto menor |
| §4 Nomenclatura de cenário | §8 convenções de nomes | Se "scenario" for renomeado, as convenções de nomes devem usar o novo termo |
| §4 Máximo de cenários por feature | §2 definição de feature | Os dois devem ser consistentes: o sinal de divisão na §2 deve se alinhar com o teto da §4 |
| §5 Formato de AC | §4 estrutura de cenário | O formato de AC determina como os critérios de cada cenário se parecem |
| §6 Notação de prioridade | frontmatter do arquivo de feature | O formato do campo de prioridade usado em todo arquivo de feature gerado |
| §7 Fluxo de status | frontmatter do arquivo de feature | O campo de status usado em todo arquivo de feature gerado |
| §8 Convenções de nomes | toda geração de arquivo | Nomes de arquivo e nomes de exibição de feature gerados pela molécula |

Quando uma dependência for acionada, avise o usuário: "Como você mudou [X], devemos revisar também [Y], que é afetada por essa decisão."

### Fluxo por seção específico do overlay

Para cada uma das 8 seções padrão:

1. Resuma os pontos-chave da seção em 2 a 3 frases.
2. Pergunte: "Isto corresponde ao seu projeto?"
3. **Sim** → passe para a próxima seção. Esta seção não aparecerá na saída.
4. **Não** → aprofunde nos detalhes usando a orientação do template. Produza a versão do usuário.
5. Depois das 8 seções, pergunte sobre adições.

### Fluxo por seção específico do override

Para cada uma das 8 seções padrão:

1. Apresente o conteúdo completo da seção.
2. Pergunte: "Isto funciona como está, ou você gostaria de modificar?"
3. **Como está** → inclua o conteúdo padrão sem mudanças.
4. **Modificar** → converse sobre as mudanças, produza a versão modificada.
5. Todas as seções vão na saída.

## Montagem da saída

### Para o modo overlay

1. Frontmatter YAML: `mode: overlay`
2. Preâmbulo overlay (do template)
3. Sumário listando apenas as seções incluídas
4. Apenas as seções que o usuário mudou ou acrescentou: cada uma deve ser autônoma e completa
5. Os títulos de seção devem coincidir exatamente com os de `template.md` (a molécula associa as seções pelo título)
6. As novas seções (§9+) entram depois das seções padrão
7. Rodapé com nome do projeto, data e modo

### Para o modo override

1. Frontmatter YAML: `mode: override`
2. Preâmbulo override (do template)
3. Sumário completo (todas as 8+ seções)
4. Todas as seções: padrões nas que não mudaram, versão do usuário nas que mudaram, novas seções no fim
5. Rodapé com nome do projeto, data e modo

### Para os dois modos

Remova da saída todos os comentários `<!-- INTERVIEW GUIDANCE: -->`. O documento final é uma especificação limpa.

**Determine o caminho de saída:**
1. Se `clients/<id>/squad/knowledge/lattice/config.yaml` existir e tiver `paths.requirement_standards`, use esse caminho.
2. Caso contrário, use por padrão `clients/<id>/squad/knowledge/lattice/standards/requirement-standards.md`.

**Escreva o documento:**
1. Crie o diretório `clients/<id>/squad/knowledge/lattice/standards/` (e o pai `clients/<id>/squad/knowledge/lattice/`) se não existir.
2. Escreva o documento no caminho determinado.

**Atualize a configuração:**
1. Se `clients/<id>/squad/knowledge/lattice/config.yaml` não existir, crie-o com:
   ```yaml
   paths:
     requirement_standards: clients/<id>/squad/knowledge/lattice/standards/requirement-standards.md
   ```
2. Se `clients/<id>/squad/knowledge/lattice/config.yaml` existir mas não tiver `paths.requirement_standards`, adicione a chave. Preserve todo o conteúdo existente.
3. Se a chave já existir, não há mudança de config.

**Confirme ao usuário:**
"Seus padrões de requisitos foram escritos em `[CAMINHO]` no modo **[overlay|override]**. A molécula lt-requirement-forge agora usará estes padrões e não repetirá as perguntas estruturais cobertas aqui."

## Verificações de qualidade do documento

Antes de escrever o documento final, confira:

### Verificações do modo overlay

- [ ] Cada seção incluída é autônoma e completa (não é um diff nem uma seção parcial)
- [ ] Os títulos das seções coincidem exatamente com os de `template.md`
- [ ] Nenhum comentário `<!-- INTERVIEW GUIDANCE: -->` sobrou
- [ ] O frontmatter tem `mode: overlay`
- [ ] Só as seções mudadas ou acrescentadas estão incluídas

### Verificações do modo override

- [ ] As 8 seções padrão estão presentes (mais as adições)
- [ ] O sinal de tamanho de feature da §2 é consistente com a contagem máxima de cenários da §4
- [ ] A nomenclatura de cenário da §4 é consistente com as convenções de nomes da §8
- [ ] O formato de AC da §5 é consistente com como a §4 descreve os critérios do cenário
- [ ] Os valores de prioridade da §6 e de status da §7 correspondem às descrições dos campos de frontmatter na §8
- [ ] Nenhum comentário `<!-- INTERVIEW GUIDANCE: -->` sobrou
- [ ] O frontmatter tem `mode: override`
- [ ] O documento é legível como especificação autônoma

### Os dois modos

- [ ] O frontmatter é YAML válido com o valor de modo correto
- [ ] O documento é markdown bem formatado
- [ ] O arquivo de config (`clients/<id>/squad/knowledge/lattice/config.yaml`) foi atualizado corretamente
- [ ] O caminho de saída existe e é gravável

## Na Alia

- **Passo do protocolo**: entra no passo 3 (DELEGA), antes de o Specialist escrever os requisitos de uma feature num Client, quando o Client ainda não tem `standards/requirement-standards.md` ou quer mudar o jeito de estruturar features.
- **Quem usa**: a Alia coordenando a abertura do Client, ou o Specialist de produto/requisitos (`{client}-{papel}`). Para Client com código, o `codePath` sai de `clients/<id>/client.md`.
- **Onde grava**: `clients/<id>/squad/knowledge/lattice/standards/requirement-standards.md`, mais `paths.requirement_standards` em `clients/<id>/squad/knowledge/lattice/config.yaml`.
- **Conferência**: o documento é um Artifact que resolve em disco e passa pelo Quality Gate (`engine/governance/quality-gate.md`) no passo 5 (FECHA). Os claims públicos e a identidade de marca continuam vindo da fonte curada (CLAIMS.md, BRAND.md), nunca deste documento.
