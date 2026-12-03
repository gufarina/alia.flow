---
name: lt-review-refiner
description: "Conduz uma conversa estruturada para customizar o funcionamento da molécula lt-review: regras de carga de átomos, classificação de severidade, formato do relatório, regras de escopo, captura de insights e log de saúde. Produz o documento formal review-standards.md, que a molécula de revisão usa como configuração de processo. Use quando o Client quiser mudar como as revisões de código rodam antes do fechamento de uma Task técnica."
trigger: customizar a revisão, configurar a revisão, preferências de revisão, ajustes de revisão, mudar o processo de revisão, configurar o review
provenance: "techygarg/lattice@MIT (Rahul Garg), importado 2026-12-02 TASK-1221"
layer: refiner
---

# Refinador de Review

## O que isto produz

- **Saída**: `clients/<id>/squad/knowledge/lattice/standards/review-standards.md` (ou um caminho customizado em `clients/<id>/squad/knowledge/lattice/config.yaml` → `paths.review_standards`)
- **Dois modos**:
  - **Overlay** (`mode: overlay`): um documento enxuto com apenas as seções que diferem dos padrões. A molécula de revisão lê primeiro seus padrões embutidos e depois aplica por cima as seções deste documento. Este é o caso comum esperado.
  - **Override** (`mode: override`): um documento autônomo abrangente que substitui por completo os padrões embutidos da molécula. Para times com processos de revisão fundamentalmente diferentes.
- **Modo padrão**: Overlay. Produz apenas o que o usuário quer mudar
- **Chave de configuração**: `paths.review_standards` em `clients/<id>/squad/knowledge/lattice/config.yaml`
- **Consumido por**: a molécula de revisão (lt-review), que NÃO é um átomo. Esta é a primeira configuração em nível de molécula
- **Template**: Leia `./assets/template.md` para a estrutura completa do documento, o conteúdo padrão e os comentários de orientação da entrevista

### Esclarecimento de escopo

Este refinador configura o *processo* de revisão: como a molécula de revisão orquestra a saída dos átomos. Ele NÃO configura o que os átomos verificam.

| Pertence aqui (orquestração de processo) | Pertence aos refinadores de átomo (padrões de qualidade) |
|------------------------------------------|----------------------------------------------------------|
| Quais átomos carregam e quando | Quais verificações um átomo executa |
| Definições de níveis de severidade | O que constitui uma violação |
| Formato e agrupamento do relatório | Itens de checklist e antipadrões |
| Regras de escopo do delta | Definições de camada, regras de nomes |
| Preferências de captura de insights | Regras de modelagem de domínio |
| Formato do log de saúde | Limites de verificação de segurança |
| Dimensões de revisão customizadas | Lógica de validação específica de átomo |

Se o usuário perguntar sobre mudar o que um átomo verifica, redirecione-o ao refinador de átomo apropriado (lt-architecture-refiner, lt-clean-code-refiner, lt-ddd-refiner).

## Antes de começar

### Verifique se há documentos existentes

Antes de iniciar a entrevista, verifique se já existe um documento customizado:

1. Leia `clients/<id>/squad/knowledge/lattice/config.yaml`. O `paths.review_standards` aponta para um arquivo?
2. Se sim, leia esse arquivo. Pergunte ao usuário:
   - "Você já tem um documento de padrões de revisão. Quer **revisá-lo** (atualizar seções específicas), **começar do zero** (nova entrevista) ou **acrescentar a ele** (novas seções)?"
   - Revisar: carregue o documento existente, percorra apenas as seções que o usuário quer mudar e atualize no lugar.
   - Começar do zero: siga o fluxo completo de entrevista abaixo.
   - Acrescentar: pule para as seções que o usuário quer adicionar (ex.: dimensões customizadas).
3. Se não houver config nem documento existente, siga o fluxo completo de entrevista.

### Varra o contexto

Procure sinais que alimentem a conversa:

- **Histórico de revisões existente**: confira o log de revisões (o caminho que uma linha `additional_instructions.review` em `clients/<id>/squad/knowledge/lattice/config.yaml` indicar; senão `clients/<id>/squad/knowledge/lattice/reviews/review-log.md`). Quais átomos vêm carregando? Que padrões de severidade existem? Há achados recorrentes?
- **Aprendizados existentes**: confira o arquivo de aprendizados (resolvido conforme a Resolução de Config do `lt-learning-harvest`: `paths.operational_learnings`; senão `clients/<id>/squad/knowledge/lattice/learnings/operational-learnings.md`). Que padrões foram capturados? O arquivo está ficando denso em alguma categoria?
- **Estrutura do projeto**: como é o codebase? Há diretórios que devam ser excluídos ou sempre varridos?
- **Refinadores de átomo existentes**: quais refinadores de átomo já rodaram? (Confira `clients/<id>/squad/knowledge/lattice/config.yaml` por `paths.architecture`, `paths.clean_code`, `paths.ddd_principles`.) Isso mostra com quais átomos o time se importa.

Compartilhe os achados relevantes com o usuário no começo: "Olhei seu histórico de revisões e notei [padrões]. Vou usar isso como contexto da nossa conversa."

Se o projeto for novo e sem histórico de revisão, siga com os padrões como ponto de partida.

## Escolha do modo

A primeira decisão da conversa. Apresente as três opções:

"Como você gostaria de configurar seu processo de revisão?

1. **Customizar seções específicas** (overlay): mantém os padrões e muda só o que difere no seu projeto. Produz um documento enxuto. A maioria dos times escolhe esta.
2. **Definir tudo do zero** (override): percorre todas as seções e produz um documento autônomo abrangente.
3. **Acrescentar só seções específicas do projeto** (overlay com adições): mantém todos os padrões como estão e acrescenta novas seções para as regras específicas do seu time (ex.: dimensões de revisão customizadas).

Os padrões cobrem um fluxo de revisão sólido. A Opção 1 é recomendada, a menos que seu processo de revisão precise ser fundamentalmente diferente."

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
5. No fim, pergunte: "Quer acrescentar mais alguma preferência de processo de revisão?" (ex.: dimensões customizadas, seções extras do relatório).
6. Só as seções que o usuário mudou ou acrescentou aparecem no documento de saída.

### Para o modo override

Este é minucioso. Cada seção recebe atenção e aparece na saída.

1. Percorra cada seção em detalhe completo.
2. O usuário confirma, modifica ou substitui cada seção.
3. Todas as seções aparecem na saída: os padrões nas que não mudaram, a versão do usuário nas que mudaram.

### Cenários comuns

- **"Concordo com tudo"** → Nenhum documento customizado é necessário. Diga ao usuário: "Os padrões embutidos já estão ativos e correspondem às suas preferências. Não precisa de documento customizado: a molécula de revisão usará os padrões automaticamente."
- **"Quero verificações de segurança em toda revisão"** → Overlay só da §1: mover `lt-secure-coding` de condicional para sempre carregado.
- **"Quero severidade mais estrita para achados de segurança"** → Overlay §1 + §2 (o carregamento de átomos é acoplado às sobreposições de severidade por átomo).
- **"Queremos excluir código gerado das revisões"** → Overlay só da §4: adicionar exclusão de diretório.
- **"Queremos verificações de desempenho nas revisões"** → Overlay só da §7: adicionar uma dimensão customizada Performance Patterns.
- **"Queremos um formato de relatório diferente"** → Overlay só da §3: ajustar agrupamento, formato, ou ligar/desligar "What's done well".
- **"Nosso arquivo de insights está ficando grande demais"** → Overlay só da §5: ajustar o limite de poda ou acrescentar categorização.

## Guia de entrevista seção a seção

Leia `./assets/template.md` e siga os comentários `<!-- INTERVIEW GUIDANCE: -->` de cada seção. Esses comentários contêm as perguntas específicas, as perguntas de aprofundamento e o que é customizável versus fixo.

### Tabela de dependência entre seções

Decisões em seções iniciais afetam as posteriores. Quando o usuário mudar uma seção inicial, sinalize as seções dependentes:

| Decisão em | Afeta | Como |
|------------|-------|------|
| §1 Atom Loading | §2, §3, §5, §6 | As sobreposições de severidade por átomo referenciam nomes de átomo; as seções do relatório mapeiam para os átomos carregados; as categorias de insight seguem os átomos; os nomes de átomo no log precisam coincidir |
| §2 Severity | §3, §5, §6, §7 | A ordem do relatório segue os níveis de severidade; os critérios de captura referenciam a severidade; as contagens do log usam os nomes de severidade; as dimensões customizadas precisam de atribuição de severidade |
| §4 Scope Rules | §1, §7 | Escopo ampliado pode acionar mais átomos condicionais; as dimensões customizadas seguem as regras de escopo |
| §7 Custom Dimensions | §2, §3 | As dimensões customizadas geram achados que precisam de classificação de severidade e posição no relatório |

Quando uma dependência for acionada, avise o usuário: "Como você mudou [X], devemos revisar também [Y], que é afetada por essa decisão."

### Fluxo por seção específico do overlay

Para cada uma das 7 seções padrão:

1. Resuma os pontos-chave da seção em 2 a 3 frases.
2. Pergunte: "Isto corresponde ao seu projeto?"
3. **Sim** → passe para a próxima seção. Esta seção não aparecerá na saída.
4. **Não** → aprofunde nos detalhes da seção usando a orientação do template. Produza a versão do usuário.
5. Depois das 7 seções, pergunte sobre novas seções.
6. Só as seções que o usuário mudou ou acrescentou aparecem no documento de saída.

### Fluxo por seção específico do override

Para cada uma das 7 seções padrão:

1. Apresente o conteúdo completo da seção.
2. Pergunte: "Isto funciona como está, ou você gostaria de modificar?"
3. **Como está** → inclua o conteúdo padrão na saída sem mudanças.
4. **Modificar** → converse sobre as mudanças, produza a versão modificada.
5. Depois das 7 seções, pergunte sobre novas seções.
6. Todas as seções vão na saída.

## Montagem da saída

### Para o modo overlay

1. Frontmatter YAML: `mode: overlay`
2. Texto de preâmbulo de overlay (do template)
3. Sumário listando apenas as seções incluídas
4. Apenas as seções que o usuário mudou ou acrescentou
5. Cada seção deve ser autônoma: é uma substituição completa daquela seção nos padrões. Não escreva diffs nem seções parciais.
6. Os títulos de seção devem coincidir exatamente com o template (a molécula de revisão associa as seções pelo título)
7. As novas seções (§8+) entram depois das seções padrão
8. Rodapé com nome do projeto, data e modo

### Para o modo override

1. Frontmatter YAML: `mode: override`
2. Texto de preâmbulo de override (do template)
3. Sumário completo (todas as 7+ seções)
4. Todas as seções: padrões nas que não mudaram, versão do usuário nas que mudaram, novas seções no fim
5. Rodapé com nome do projeto, data e modo

### Para os dois modos

Remova da saída todos os comentários `<!-- INTERVIEW GUIDANCE: -->`. O documento final é uma especificação limpa.

**Determine o caminho de saída:**
1. Se `clients/<id>/squad/knowledge/lattice/config.yaml` existir e tiver `paths.review_standards`, use esse caminho.
2. Caso contrário, use por padrão `clients/<id>/squad/knowledge/lattice/standards/review-standards.md`.

**Escreva o documento:**
1. Crie o diretório `clients/<id>/squad/knowledge/lattice/standards/` (e o pai `clients/<id>/squad/knowledge/lattice/`) se não existir.
2. Escreva o documento no caminho determinado.

**Atualize a configuração:**
1. Se `clients/<id>/squad/knowledge/lattice/config.yaml` não existir, crie-o com:
   ```yaml
   paths:
     review_standards: clients/<id>/squad/knowledge/lattice/standards/review-standards.md
   ```
2. Se `clients/<id>/squad/knowledge/lattice/config.yaml` existir mas não tiver `paths.review_standards`, adicione a chave. Preserve todo o conteúdo existente.
3. Se `clients/<id>/squad/knowledge/lattice/config.yaml` existir e já tiver a chave, não há mudança de config.

**Confirme ao usuário:**
"Seu documento de padrões de revisão foi escrito em `[CAMINHO]` no modo **[overlay|override]**. A molécula de revisão agora o usará [por cima dos padrões | no lugar dos padrões] ao rodar revisões."

## Verificações de qualidade do documento

Antes de escrever o documento final, confira:

### Verificações do modo overlay

- [ ] Cada seção incluída é autônoma e completa (não é um diff nem uma seção parcial)
- [ ] Os títulos das seções coincidem exatamente com o template (para a molécula de revisão associar as seções)
- [ ] Nenhum comentário `<!-- INTERVIEW GUIDANCE: -->` sobrou
- [ ] O frontmatter tem `mode: overlay`
- [ ] Só as seções mudadas/acrescentadas estão incluídas: as que não mudaram foram omitidas
- [ ] As sobreposições de severidade por átomo referenciam átomos que de fato podem ser carregados (consistência §1 ↔ §2)
- [ ] Os níveis de severidade das dimensões customizadas existem na lista de severidade da §2 (consistência §7 ↔ §2)

### Verificações do modo override

- [ ] Toda seção do template está presente (§1 a §7, mais as novas seções)
- [ ] Os níveis de severidade são consistentes em todas as seções
- [ ] As sobreposições por átomo referenciam nomes de átomo válidos
- [ ] As dimensões customizadas usam níveis de severidade definidos na §2
- [ ] As preferências de relatório referenciam estratégias de agrupamento válidas
- [ ] Nenhum comentário `<!-- INTERVIEW GUIDANCE: -->` sobrou
- [ ] O frontmatter tem `mode: override`
- [ ] O documento é legível como especificação autônoma

### Os dois modos

- [ ] O frontmatter é YAML válido com o valor de modo correto
- [ ] O documento é markdown bem formatado
- [ ] O arquivo de config (`clients/<id>/squad/knowledge/lattice/config.yaml`) foi atualizado corretamente
- [ ] O caminho de saída existe e é gravável
- [ ] As dependências entre seções são consistentes (nomes de átomo, níveis de severidade, categorias)

## Na Alia

- **Passo do protocolo**: entra no passo 3 (DELEGA), quando o Client quer ajustar como as revisões de código rodam, antes de o Specialist técnico acionar a skill lt-review no passo 5 (FECHA, junto do Quality Gate).
- **Quem usa**: a Alia coordenando a configuração do Client, ou o Specialist técnico (`{client}-{papel}`) responsável pela revisão. O `codePath` sai de `clients/<id>/client.md`.
- **Onde grava**: `clients/<id>/squad/knowledge/lattice/standards/review-standards.md`, mais `paths.review_standards` em `clients/<id>/squad/knowledge/lattice/config.yaml`.
- **Quando usar a da casa em vez dela**: este refinador só configura o processo da revisão técnica do Lattice (lt-review). A conferência de Artifact da Task segue sendo o `validate-artifact` da casa. Para revisão de código, prefira lt-review e lt-skill-validate; para Artifact de entrega (copy, página, peça), use `validate-artifact`.
