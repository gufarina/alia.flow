# Template do Refinador de Review

Este template define a estrutura do documento de saída `clients/<id>/squad/knowledge/lattice/standards/review-standards.md`. Contém todos os valores padrão do comportamento fixo da molécula de revisão, intercalados com comentários de orientação da entrevista.

Ao produzir a saída, remova todos os comentários `<!-- INTERVIEW GUIDANCE: -->`. O documento final é uma especificação, não um registro de conversa.

**Limite de escopo**: este template configura *como o processo de revisão funciona*: carga de átomos, níveis de severidade, formato do relatório, regras de escopo, captura de insights, log de saúde. Ele NÃO configura *o que os átomos verificam*: esses padrões de qualidade pertencem aos refinadores específicos de átomo (lt-architecture-refiner, lt-clean-code-refiner, lt-ddd-refiner).

**Convenção de nomes**: os títulos de seção e os rótulos de severidade (critical, warning, suggestion) ficam em inglês, exatamente como estão, porque a molécula de revisão os associa na leitura.

| Pertence aqui (orquestração de processo) | Pertence aos refinadores de átomo (padrões de qualidade) |
|------------------------------------------|----------------------------------------------------------|
| Quais átomos carregam e quando | Quais verificações um átomo executa |
| Definições de níveis de severidade | O que constitui uma violação |
| Formato e agrupamento do relatório | Itens de checklist e antipadrões |
| Regras de escopo do delta | Definições de camada, regras de nomes |
| Preferências de captura de insights | Regras de modelagem de domínio |
| Formato do log de saúde | Limites de verificação de segurança |
| Dimensões de revisão customizadas | Lógica de validação específica de átomo |

---

## Frontmatter

<!-- INTERVIEW GUIDANCE:
Escolha uma das duas opções de frontmatter conforme o modo escolhido pelo usuário.
Use overlay por padrão, a menos que o usuário queira explicitamente redefinir tudo.
-->

Opção A: modo overlay (mais comum):

```yaml
---
mode: overlay
---
```

Opção B: modo override (substituição completa):

```yaml
---
mode: override
---
```

---

## Preâmbulo

<!-- INTERVIEW GUIDANCE:
Inclua o preâmbulo correspondente ao modo escolhido. Apenas um preâmbulo aparece na saída.
-->

**Preâmbulo overlay:**

> Este documento sobrepõe customizações específicas do projeto aos padrões embutidos na molécula de revisão. Apenas as seções incluídas aqui diferem dos padrões: todas as outras seções permanecem como estão.
>
> As seções abaixo substituem as seções correspondentes nos padrões (associadas pelo título). Seções novas são acrescentadas depois dos padrões.

**Preâmbulo override:**

> Estes são os padrões de processo de revisão de [NOME DO PROJETO]. Eles substituem por completo os padrões embutidos na molécula de revisão.

**Sumário** (para o modo override; o modo overlay lista apenas as seções incluídas):

1. [Atom Loading Policy](#1-atom-loading-policy)
2. [Severity Classification](#2-severity-classification)
3. [Report Preferences](#3-report-preferences)
4. [Scope Rules](#4-scope-rules)
5. [Insight Capture Preferences](#5-insight-capture-preferences)
6. [Health Log Preferences](#6-health-log-preferences)
7. [Custom Review Dimensions](#7-custom-review-dimensions)

### Dependências entre seções

Decisões numa seção afetam outras. Quando o usuário mudar uma seção, sinalize as seções dependentes:

| Decisão em | Afeta | Como |
|------------|-------|------|
| §1 Atom Loading | §2, §3, §5, §6 | As sobreposições de severidade por átomo referenciam nomes de átomo; as seções do relatório mapeiam para os átomos carregados; as categorias de insight seguem os átomos; os nomes de átomo no log precisam coincidir |
| §2 Severity | §3, §5, §6, §7 | A ordem do relatório segue os níveis de severidade; os critérios de captura referenciam a severidade; as contagens do log usam os nomes de severidade; as dimensões customizadas precisam de atribuição de severidade |
| §4 Scope Rules | §1, §7 | Escopo ampliado pode acionar mais átomos condicionais; as dimensões customizadas seguem as regras de escopo |
| §7 Custom Dimensions | §2, §3 | As dimensões customizadas geram achados que precisam de classificação de severidade e posição no relatório |

Quando uma dependência for acionada, avise o usuário: "Como você mudou [X], devemos revisar também [Y], que é afetada por essa decisão."

---

## 1. Atom Loading Policy

<!-- INTERVIEW GUIDANCE:
Pergunte: "A molécula de revisão carrega certos átomos sempre e outros condicionalmente, conforme o delta. Este é o comportamento atual. Você gostaria de mudar quais átomos são sempre carregados, mudar as condições dos átomos condicionais, suprimir algum átomo ou acrescentar condições de gatilho customizadas?"

Mostre as tabelas abaixo.

Perguntas de aprofundamento:
- Há átomos que vocês querem sempre carregados, independentemente do delta? (ex.: "sempre rodar lt-secure-coding em toda revisão")
- Há átomos que vocês querem suprimir por completo? (ex.: "não fazemos DDD, pule esse átomo")
- Vocês têm regras baseadas em caminho? (ex.: "qualquer arquivo em src/api/ deve acionar lt-secure-coding")
- Algum átomo hoje condicional deveria virar sempre carregado?

Customizável:
- Mover átomos entre as categorias sempre/condicional/suprimido
- Acrescentar regras de gatilho por caminho para átomos condicionais
- Mudar as condições que acionam átomos condicionais

Fixo:
- lt-clean-code deve permanecer na categoria "always" (a qualidade fundamental de código vale universalmente)
- lt-knowledge-priming deve permanecer na categoria "always" (o contexto do projeto é sempre necessário)
- Não é possível acrescentar átomos que não existem no framework

Impacto entre seções:
- As sobreposições de severidade por átomo na §2 devem referenciar átomos que de fato podem ser carregados
- As seções do relatório na §3 correspondem aos átomos carregados
- As categorias de insight na §5 podem referenciar nomes de átomo
- As entradas do log na §6 listam quais átomos foram carregados
-->

### Always Load

Estes átomos são carregados em toda revisão, independentemente do que mudou:

| Átomo | Por que sempre |
|-------|----------------|
| `lt-clean-code` | Os padrões de artesanato de código (SRP, nomes, complexidade, tratamento de erro) valem para todo código |
| `lt-knowledge-priming` | O contexto do projeto (stack, arquitetura, convenções) informa toda validação |

### Conditionally Load

Estes átomos carregam quando o delta atende a critérios específicos:

| Átomo | Condição de gatilho | Por que condicional |
|-------|---------------------|---------------------|
| `lt-architecture` | O delta toca várias camadas, acrescenta arquivos novos ou muda a localização de arquivos | As verificações estruturais só são relevantes quando a estrutura muda |
| `lt-domain-driven-design` | O delta inclui arquivos na pasta de domínio configurada ou modifica objetos de domínio | As regras de modelagem de domínio só se aplicam a código de domínio |
| `lt-secure-coding` | O delta toca fronteiras de confiança (handlers HTTP, auth, consultas ao BD, APIs externas, segredos, config) | As verificações de segurança visam código que trata entrada não confiável ou operações sensíveis |
| `lt-test-quality` | O delta inclui arquivos de teste | Os padrões de teste (AAA, isolamento, nomes) só se aplicam a código de teste |

### Suppressed

Nenhum átomo é suprimido por padrão. Átomos suprimidos nunca são carregados, independentemente do delta.

### Custom Path-Based Triggers

Nenhum gatilho de caminho customizado por padrão. Os gatilhos de caminho têm precedência sobre as condições padrão acima.

**Exemplos de customização** (não ativos por padrão):

```yaml
# Exemplo: sempre acionar lt-secure-coding para arquivos de API
- path: "src/api/**"
  loads: lt-secure-coding

# Exemplo: sempre acionar DDD para qualquer arquivo sob domain/
- path: "src/domain/**"
  loads: lt-domain-driven-design

# Exemplo: acionar arquitetura para arquivos de config e de módulo
- path: "src/modules/*/module.ts"
  loads: lt-architecture
```

---

## 2. Severity Classification

<!-- INTERVIEW GUIDANCE:
Pergunte: "A revisão usa três níveis de severidade para os achados. Estas são as definições atuais. Você gostaria de mudar esses níveis, acrescentar novos níveis ou definir sobreposições de severidade por átomo?"

Mostre a tabela de severidade e a seção de sobreposições por átomo abaixo.

Perguntas de aprofundamento:
- Vocês precisam de um nível acima de critical? (ex.: "blocker" para problemas que travam o CI ou o merge)
- Os achados de algum átomo devem começar numa severidade mínima? (ex.: "achados de segurança nunca ficam abaixo de warning")
- Os achados de algum átomo devem ter teto? (ex.: "achados de DDD limitados a warning enquanto o time adota o padrão")
- Vocês querem redefinir o que cada nível significa?

Customizável:
- Acrescentar novos níveis de severidade (ex.: "blocker", "nitpick")
- Redefinir as descrições e a orientação dos níveis
- Definir severidade mínima por átomo (piso)
- Definir severidade máxima por átomo (teto)

Fixo:
- É preciso ter pelo menos dois níveis de severidade (um "precisa corrigir" e um "opcional")
- Os níveis devem ser ordenáveis do mais ao menos severo

Impacto entre seções:
- A ordem do relatório na §3 segue a ordem de severidade
- Os critérios de captura de insights na §5 podem referenciar níveis de severidade
- As contagens do log de saúde na §6 agrupam por severidade
- As dimensões customizadas na §7 precisam de uma severidade padrão desta lista
-->

### Severity Levels

Os achados são classificados nestes níveis, ordenados do mais ao menos severo:

| Nível | Significado | Orientação |
|-------|-------------|------------|
| **critical** | Vai causar bugs, vulnerabilidades de segurança ou perda de dados | Deve ser corrigido antes do merge |
| **warning** | Viola um princípio e vai causar dor de manutenção | Deve ser corrigido: dívida técnica se for deixado |
| **suggestion** | Poderia ser melhorado, mas funciona corretamente como está | Considere corrigir: não bloqueia |

### Per-Atom Severity Overrides

Nenhuma sobreposição por átomo por padrão. Todos os átomos usam a classificação de severidade padrão.

**Exemplos de customização** (não ativos por padrão):

```yaml
# Exemplo: achados de segurança nunca ficam abaixo de warning
- atom: lt-secure-coding
  minimum_severity: warning

# Exemplo: achados de DDD limitados a warning durante a adoção
- atom: lt-domain-driven-design
  maximum_severity: warning

# Exemplo: violações de arquitetura são sempre pelo menos warning
- atom: lt-architecture
  minimum_severity: warning
```

Quando uma sobreposição por átomo está ativa, os achados desse átomo são limitados à faixa especificada. Um achado de segurança que normalmente seria "suggestion" é promovido a "warning" com uma sobreposição de mínimo. Um achado de DDD que normalmente seria "critical" é limitado a "warning" com uma sobreposição de máximo.

---

## 3. Report Preferences

<!-- INTERVIEW GUIDANCE:
Pergunte: "O relatório de revisão usa o modo summary por padrão, com achados ordenados por severidade. Você gostaria de mudar o modo padrão, ajustar o formato dos achados ou customizar o que aparece no relatório?"

Mostre os padrões abaixo.

Perguntas de aprofundamento:
- O modo padrão deveria ser full em vez de summary?
- Vocês querem um limite de achados no modo summary? (ex.: "mostrar só os 10 principais")
- Vocês querem manter ou remover a seção "What's done well"?
- Os achados deveriam ser agrupados de outro jeito? (por átomo, por arquivo, por severidade)
- Há seções customizadas que vocês querem em todo relatório? (ex.: "Performance Notes", "Migration Safety")

Customizável:
- Modo padrão do relatório (summary ou full)
- Limite de achados no modo summary
- Liga/desliga de "What's done well" (on/off)
- Estratégia de agrupamento (by-severity, by-atom, by-file)
- Template do formato do achado
- Seções customizadas do relatório

Fixo:
- Os modos summary e full devem continuar disponíveis (o usuário sempre pode pedir qualquer um)
- Os achados devem incluir, no mínimo, localização no arquivo e descrição
-->

### Default Mode

O **modo summary** é o padrão. O usuário sempre pode pedir o modo full explicitamente.

### Finding Format

Cada achado segue este formato:

```
[SEVERITY] file:line -- description (atom-name: check-name)
```

### Summary Mode Behavior

- Achados ordenados por severidade (critical → warning → suggestion)
- Mostre os achados mais importantes: não enumere cada problema menor
- Sem limite rígido de achados (inclua todos os que importam)
- Termine com uma frase **"What's done well"** destacando algo positivo do delta

### Full Mode Behavior

- Achados organizados por átomo (uma seção por átomo carregado)
- Todos os achados incluídos, ordenados por severidade dentro de cada seção de átomo
- Termine com **"What's done well"** (2 a 3 observações positivas) e, opcionalmente, **"Improvement suggestions"** (1 a 2 padrões mais amplos)

### Grouping Strategy

Agrupamento padrão: **by-severity** no modo summary, **by-atom** no modo full.

**Opções alternativas de agrupamento** (não ativas por padrão):

- **by-file**: agrupa os achados por caminho de arquivo, ordenados por severidade dentro de cada arquivo. Útil para deltas grandes que tocam muitos arquivos.
- **by-severity**: agrupa os achados por nível de severidade, com todos os átomos misturados. Padrão do modo summary.
- **by-atom**: agrupa os achados por átomo, ordenados por severidade dentro de cada átomo. Padrão do modo full.

### "What's Done Well"

Ligado por padrão. Toda revisão inclui pelo menos uma observação positiva sobre o delta: bons nomes, tratamento de erro adequado, estrutura de teste limpa, posicionamento correto de camada.

### Custom Report Sections

Nenhuma seção customizada por padrão.

**Exemplos de customização** (não ativos por padrão):

```yaml
# Exemplo: acrescentar uma seção "Performance Notes" ao fim de todo relatório
- name: "Performance Notes"
  description: "Observações sobre padrões de desempenho no delta"
  position: after-findings

# Exemplo: acrescentar uma seção "Migration Safety" para mudanças de banco de dados
- name: "Migration Safety"
  trigger: "delta includes migration files"
  position: after-findings
```

---

## 4. Scope Rules

<!-- INTERVIEW GUIDANCE:
Pergunte: "A revisão foca no delta: só arquivos e linhas alterados. Ela pode olhar o código ao redor quando uma mudança cria novas violações. Você gostaria de mudar como o escopo funciona?"

Mostre os padrões abaixo.

Perguntas de aprofundamento:
- A revisão deve se expandir para as "dependências imediatas": arquivos que importam dos arquivos alterados?
- Há diretórios a excluir sempre? (código gerado, dependências vendorizadas, migrações)
- Há diretórios a incluir por completo sempre que algum arquivo neles mudar? (ex.: "sempre revisar a pasta domain/ inteira quando qualquer arquivo de domínio mudar")
- Como o código ao redor deve ser tratado? (strict: só o delta, default: delta + novas violações no código ao redor, expansive: delta + todo o contexto ao redor)

Customizável:
- Expandir o escopo para as dependências imediatas
- Exclusões de diretório (padrões glob)
- Inclusões de diretório (diretórios de varredura completa sempre)
- Política do código ao redor (strict / default / expansive)

Fixo:
- A revisão deve sempre incluir o próprio delta (não é possível excluir arquivos alterados)
- A expansão de escopo deve ser limitada: sem travessia ilimitada de grafo

Impacto entre seções:
- Escopo ampliado pode acionar mais átomos condicionais na §1
- As dimensões customizadas na §7 seguem as mesmas regras de escopo
-->

### Delta Focus

A revisão foca no delta: arquivos e linhas alterados. É o conjunto de mudanças, não o codebase inteiro.

### Surrounding Code Policy

**Padrão**: foque no delta. Exceção: revise o código ao redor quando uma mudança no delta criar uma nova violação em código existente (ex.: uma nova dependência que quebra a regra de dependência para um arquivo existente). Ao revisar o código ao redor, registre que o achado nasce do impacto do delta, não de problemas pré-existentes.

**Políticas disponíveis:**

| Política | Comportamento |
|----------|---------------|
| **strict** | Só o delta. Nunca olha o código ao redor. |
| **default** | Delta + código ao redor apenas quando o delta cria novas violações nele. |
| **expansive** | Delta + contexto mais amplo ao redor do código alterado, para uma revisão holística. |

### Dependency Expansion

Desligada por padrão. Quando ligada, a revisão também examina os arquivos que importam diretamente dos arquivos alterados ("dependências imediatas"). Isso pega os casos em que uma mudança quebra um consumidor.

### Directory Exclusions

Nenhuma exclusão por padrão. Todos os arquivos do delta são revisados.

**Exemplos de customização** (não ativos por padrão):

```yaml
# Exemplo: excluir código gerado
- pattern: "src/generated/**"
  reason: "Gerado automaticamente, não escrito por humanos"

# Exemplo: excluir dependências vendorizadas
- pattern: "vendor/**"
  reason: "Código de terceiros, não pertence ao projeto"

# Exemplo: excluir migrações de banco de dados
- pattern: "migrations/**"
  reason: "Migrações de schema são revisadas separadamente"
```

### Directory Inclusions (Always-Full-Scan)

Nenhum diretório de varredura completa sempre por padrão.

**Exemplos de customização** (não ativos por padrão):

```yaml
# Exemplo: sempre varrer domain/ inteiro quando qualquer arquivo de domínio mudar
- pattern: "src/domain/**"
  reason: "A integridade do domínio exige revisão com contexto completo"

# Exemplo: sempre varrer o módulo auth inteiro quando qualquer arquivo de auth mudar
- pattern: "src/auth/**"
  reason: "Módulo sensível a segurança precisa de revisão holística"
```

---

## 5. Insight Capture Preferences

<!-- INTERVIEW GUIDANCE:
Pergunte: "Depois de cada revisão, a molécula captura padrões recorrentes num arquivo de aprendizados que o lt-code-forge usa para evitar repetir erros. Estes são os padrões atuais. Você gostaria de mudar como os insights são capturados?"

Mostre os padrões abaixo.

Perguntas de aprofundamento:
- O limite de poda deveria ser maior? (ex.: 100 entradas para times maiores, com mais histórico de revisão)
- Vocês querem tags de categorização? (ex.: [security], [domain], [performance])
- Certos achados deveriam ser sempre capturados? (ex.: "sempre capturar achados de segurança, independentemente de recorrência")
- Vocês preferem o formato agrupado (por categoria) ou plano (cronológico)?

Customizável:
- Limite de poda (número de entradas antes de sugerir limpeza)
- Tags de categorização
- Critérios de captura (o que dispara a gravação de um insight)
- Formato (agrupado por categoria ou plano cronológico)
- Limite de tamanho da entrada

Fixo:
- Os aprendizados operacionais são gerenciados pelo átomo lt-learning-harvest (confirmados pelo usuário, nunca gravados automaticamente)
- O caminho do arquivo é clients/<id>/squad/knowledge/lattice/learnings/operational-learnings.md (configurável via paths.operational_learnings no config.yaml)
- Esta seção configura orientação adicional que a molécula de revisão passa ao lt-learning-harvest durante a colheita

Impacto entre seções:
- Os critérios de captura podem referenciar níveis de severidade da §2
- As categorias podem se alinhar com os átomos carregados da §1
-->

### File Location

Gerenciado pelo átomo `lt-learning-harvest` em `paths.operational_learnings` (padrão `clients/<id>/squad/knowledge/lattice/learnings/operational-learnings.md`). A molécula de revisão aciona o comportamento Harvest do lt-learning-harvest no fim da sessão: esta seção dá orientação adicional de captura.

### Entry Format

```
- YYYY-MM-DD [context] Pattern — actionable takeaway
```

Cada entrada é UM marcador, no máximo 2 linhas. Organizada por categoria no documento de aprendizados operacionais.

### Capture Criteria

Proponha apenas padrões que ajudariam sessões futuras, não todo achado. Um erro de digitação isolado não é um aprendizado; "domain services ficam fazendo trabalho de repositório" é. Critérios adicionais a passar ao lt-learning-harvest:

- Padrões recorrentes entre revisões
- Violações sistemáticas (não erros isolados)
- Padrões sobre os quais qualquer molécula pode agir em sessões futuras

### Pruning Threshold

Se o arquivo passar de **~50 entradas**, sugira podar as entradas mais antigas que não reapareceram em revisões recentes.

### Categorization

Nenhuma tag de categorização por padrão. As entradas são planas e cronológicas.

**Exemplos de customização** (não ativos por padrão):

```yaml
# Exemplo: acrescentar tags de categoria a cada insight
categories:
  - "[security]"
  - "[domain]"
  - "[architecture]"
  - "[performance]"
  - "[testing]"

# Formato com categorias:
# - YYYY-MM-DD [security] [Feature]: Pattern — takeaway
```

### Grouped vs Flat Format

**Flat** (padrão): todos os insights em ordem cronológica, o mais novo embaixo.

**Grouped** (alternativa): insights organizados sob títulos de categoria. Exige que a categorização esteja ligada.

---

## 6. Health Log Preferences

<!-- INTERVIEW GUIDANCE:
Pergunte: "Cada revisão acrescenta um resumo estruturado ao log de revisões, para acompanhar a saúde do projeto. Estes são os padrões atuais. Você gostaria de mudar o formato do log?"

Mostre os padrões abaixo.

Perguntas de aprofundamento:
- Vocês querem campos customizados em cada entrada do log? (ex.: "confiança do revisor", "tempo estimado de correção")
- O limite de entradas deveria ser diferente? (ex.: mais histórico para projetos maiores)
- Vocês querem métricas adicionais? (razão de achados por arquivo, átomos que mais disparam, distribuição de severidade)
- Como as entradas antigas devem ser comprimidas? (resumo de uma linha, só estatísticas, removidas por completo)

Customizável:
- Formato e campos da entrada
- Limite de tamanho da entrada (linhas por entrada)
- Limite de histórico (entradas antes de rolar para fora)
- Métricas adicionais
- Formato de compressão do histórico

Fixo:
- O log deve incluir, no mínimo, data, escopo e contagens de resultado
- O caminho do arquivo é clients/<id>/squad/knowledge/lattice/reviews/review-log.md (realocável por uma linha additional_instructions.review no config.yaml)
- O log é somente de acréscimo (sem sobrescrever)

Impacto entre seções:
- As contagens de resultado usam os nomes dos níveis de severidade da §2
- Os nomes de átomo nas entradas do log correspondem aos átomos carregados da §1
-->

### File Location

Acrescente ao log de revisões (padrão `clients/<id>/squad/knowledge/lattice/reviews/review-log.md`; uma linha `additional_instructions.review` pode realocá-lo). Crie o arquivo com o título `# Review Log` se ele não existir.

### Entry Format

Cada entrada é um resumo estruturado, no máximo **8 linhas**:

```
## YYYY-MM-DD — [feature/scope name]
- **Scope**: [file count], [layers touched]
- **Atoms**: [atoms loaded for this review]
- **Result**: [critical count] critical, [warning count] warning, [suggestion count] suggestion
- **Key findings**: [top 2-3 specific findings, one line each]
- **Strengths**: [one positive highlight]
```

### History Cap

Se o log passar de **~20 entradas**, mova as entradas mais antigas para uma seção de resumo `## History` de uma linha por entrada, no topo do arquivo.

### Custom Fields

Nenhum campo customizado por padrão.

**Exemplos de customização** (não ativos por padrão):

```yaml
# Exemplo: acrescentar um campo de confiança do revisor
custom_fields:
  - name: "Confidence"
    description: "Confiança do revisor na minúcia da revisão (high/medium/low)"

# Exemplo: acrescentar uma estimativa de tempo de correção
custom_fields:
  - name: "Estimated fix time"
    description: "Estimativa aproximada para tratar todos os achados"
```

### Additional Metrics

Nenhuma métrica adicional por padrão.

**Exemplos de customização** (não ativos por padrão):

```yaml
# Exemplo: acompanhar a razão de achados por arquivo
additional_metrics:
  - name: "findings_per_file"
    description: "Número de achados dividido pelo número de arquivos revisados"

# Exemplo: acompanhar os átomos que mais disparam
additional_metrics:
  - name: "top_atoms"
    description: "Quais átomos produziram mais achados"
```

### History Compression

Quando as entradas antigas rolam para fora, elas são comprimidas num resumo de uma linha:

```
- YYYY-MM-DD — [scope]: [total findings] findings ([critical] critical)
```

---

## 7. Custom Review Dimensions

<!-- INTERVIEW GUIDANCE:
Pergunte: "Além das verificações padrão dos átomos, há preocupações de revisão específicas do seu projeto que você gostaria que toda revisão checasse? São verificações que não cabem nos átomos existentes."

Esta seção NÃO tem padrões: é inteiramente aditiva. Só a inclua na saída se o usuário definir pelo menos uma dimensão.

Mostre os exemplos abaixo para despertar ideias.

Perguntas de aprofundamento:
- Há padrões de desempenho a vigiar? (consultas N+1, chamadas ao BD em loops, conjuntos de resultados sem limite)
- Há regras de consistência de API? (convenções de nomes, formato do envelope de resposta, versionamento)
- APIs públicas sem comentários de documentação devem ser sinalizadas?
- Há preocupações de segurança de migração? (mudanças de schema sem rollback, migrações de dados sem validação)
- Há regras de compatibilidade retroativa? (mudanças que quebram APIs públicas, campos removidos)

Customizável: tudo. Esta é uma tela em branco.

Fixo:
- Cada dimensão deve ter um nome, o que checar, a condição de gatilho e a severidade padrão
- As dimensões seguem o mesmo padrão de revisão em duas passadas dos átomos (checar critérios → registrar achados)
- As dimensões usam os níveis de severidade da §2

Impacto entre seções:
- As dimensões geram achados que precisam da classificação de severidade da §2
- Os achados das dimensões aparecem no relatório seguindo as preferências da §3
- As dimensões seguem as regras de escopo da §4
-->

Nenhuma dimensão customizada por padrão. Esta seção é inteiramente aditiva: defina dimensões para preocupações de revisão específicas do seu projeto que os átomos existentes não cobrem.

### Example Dimensions

Estes são exemplos para ilustrar o formato. Nenhum está ativo por padrão.

#### Performance Patterns

```yaml
name: "Performance Patterns"
check: |
  - N+1 queries: chamada ao BD dentro de um loop ou buscas repetidas de dados relacionados
  - Unbounded result sets: consultas sem LIMIT ou paginação
  - DB calls in hot paths: acesso ao banco em funções utilitárias chamadas com frequência
  - Missing indexes: consultas filtrando por colunas sem índice (quando o schema estiver disponível)
trigger: "Delta includes database queries, repository calls, or data access code"
default_severity: warning
```

#### API Consistency

```yaml
name: "API Consistency"
check: |
  - A nomenclatura de endpoints segue a convenção (ex.: substantivos no plural, kebab-case)
  - O formato do envelope de resposta é consistente (ex.: { data, error, meta })
  - As respostas de erro incluem códigos de erro
  - A paginação segue o padrão do projeto
trigger: "Delta includes controller/handler or API route definitions"
default_severity: suggestion
```

#### Documentation Coverage

```yaml
name: "Documentation Coverage"
check: |
  - Funções/métodos de API pública têm comentários de documentação
  - Tipos/interfaces exportados têm descrições
  - Lógica de negócio complexa tem explicação inline
trigger: "Delta includes public API definitions or exported interfaces"
default_severity: suggestion
```

#### Migration Safety

```yaml
name: "Migration Safety"
check: |
  - Mudanças de schema têm uma migração de rollback
  - Migrações de dados validam antes de transformar
  - A remoção de colunas é precedida por um período de depreciação
  - Novas colunas NOT NULL têm valor padrão
trigger: "Delta includes migration files or schema changes"
default_severity: critical
```

#### Backward Compatibility

```yaml
name: "Backward Compatibility"
check: |
  - Endpoints de API pública removidos ou renomeados são versionados
  - Formatos de resposta alterados têm avisos de depreciação
  - Campos removidos usam depreciação suave antes da remoção definitiva
  - Mudanças que quebram a compatibilidade estão documentadas no changelog
trigger: "Delta modifies public API endpoints or response types"
default_severity: warning
```

### Dimension Format

Cada dimensão customizada deve incluir:

| Campo | Obrigatório | Descrição |
|-------|-------------|-----------|
| `name` | Sim | Nome legível da dimensão |
| `check` | Sim | O que procurar: um checklist de padrões ou regras |
| `trigger` | Sim | Quando esta dimensão se aplica, com base na classificação do delta |
| `default_severity` | Sim | Severidade padrão dos achados desta dimensão (deve ser um nível da §2) |

As dimensões seguem o mesmo padrão de duas passadas dos átomos: checar os critérios contra o delta e depois registrar os achados com severidade, localização no arquivo e correção sugerida. Os achados das dimensões se fundem ao relatório junto com os achados dos átomos.

---

## New Sections

<!-- INTERVIEW GUIDANCE:
No fim da entrevista, pergunte:
"Há mais alguma preferência de processo de revisão que você gostaria de acrescentar e que não está coberta pelas sete seções acima?"

Se o usuário quiser acrescentar seções, numere-as a partir de 8.
Novas seções funcionam tanto no modo overlay quanto no override.
-->

---

## Rodapé

<!-- INTERVIEW GUIDANCE:
Inclua na saída o nome do projeto, a data de geração e o indicador de modo.
Exemplo:

---
*Gerado para [NOME DO PROJETO] em [DATA]. Modo: [overlay|override].*
*Produzido pela skill lt-review-refiner.*
-->
