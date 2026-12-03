---
name: lt-review
description: "Faz um code review estruturado compondo checklists de validação dos atoms relevantes conforme o que mudou no código. Carrega atoms de forma condicional: clean-code sempre; arquitetura/DDD/segurança/testes só quando o delta toca o domínio deles. Produz um relatório ordenado por severidade, com localizações e correções específicas. Use depois que o Specialist termina de escrever código num Client com codePath e antes do Quality Gate fechar a Task."
trigger: "revisar isso, code review, checagem de qualidade, validar o código, conferir meu código, revisar o delta, revisar este PR, review"
provenance: "techygarg/lattice@MIT (Rahul Garg), importado 2026-12-02 TASK-1221"
layer: molecule
---

# Review

## Skills necessárias

Carregue/aplique skills conforme o escopo (veja o Passo 2 para o carregamento condicional):

1. `framework:knowledge-priming` -- Carregar o contexto do projeto (stack técnica, arquitetura, convenções) para avaliar contra os standards reais (sempre carregada)
2. `framework:learning-harvest` (skill `lt-learning-harvest`) -- Carregar aprendizados operacionais anteriores para informar o review; colher novos padrões no fim da sessão (sempre)
3. `framework:collaborative-judgment` -- Trazer achados limítrofes com as duas interpretações em vez de classificar em silêncio (sempre carregada)
4. `framework:clean-code` -- Ofício do código: SRP, nomenclatura, complexidade, tratamento de erro (sempre carregada)
5. `framework:architecture` -- Estrutural: regras de camadas, direção de dependência, fluxos arquiteturais (condicional)
6. `framework:domain-driven-design` -- Modelagem de domínio: aggregates, entidades, value objects (condicional)
7. `framework:secure-coding` -- Segurança: fronteiras de confiança, injeção, segredos, tratamento de entrada (condicional)
8. `framework:test-quality` -- Testes: estrutura AAA, isolamento, asserções, nomenclatura (condicional)

## Resolução de config (Config Resolution)

A molécula de review suporta config opcional por meio de um documento review-standards vindo do review-refiner (ou escrito à mão). Ele configura o *processo* de review, não o que os atoms verificam (isso é config no nível do atom, via refiners dos atoms).

**Passos de resolução:**

1. Procure `clients/<id>/squad/knowledge/lattice/config.yaml` na raiz do repositório.
2. Verifique a chave de config `paths.review_standards`.
3. Se o documento existe no caminho, leia e verifique o frontmatter YAML por `mode`:
   - **`mode: overlay`**: leia primeiro os defaults embutidos e então aplique as seções do documento por cima. As seções casam por título: a custom substitui o default correspondente, as novas são acrescentadas.
   - **`mode: override`** (ou sem mode): o documento custom tem precedência total. Deve ser abrangente.
4. Se não há config nem documento review-standards, use os defaults embutidos em todo o fluxo (total retrocompatibilidade: idêntico a um review sem config).

O documento review-standards tem 7 seções que mapeiam para passos do fluxo:

| Seção | Afeta o passo |
|---------|-------------|
| §1 Atom Loading Policy | Passo 2 (Carregar atoms relevantes) |
| §2 Severity Classification | Passo 4 (Produzir o relatório) |
| §3 Report Preferences | Passo 4 (Produzir o relatório) |
| §4 Scope Rules | Passo 1 (Identificar o delta) |
| §5 Insight Capture Preferences | Passo 5 (Colher aprendizados e registrar o review) |
| §6 Health Log Preferences | Passo 5 (Colher aprendizados e registrar o review) |
| §7 Custom Review Dimensions | Passo 3 (Rodar a validação direcionada) |

Cada passo anota onde a config se aplica com chamadas "**Config override**".

## Instruções adicionais

**PARE: antes do Passo 1, leia `additional_instructions.review` (uma linha ou uma lista) em `clients/<id>/squad/knowledge/lattice/config.yaml`.** Sem arquivo ou sem a chave → pule em silêncio.

Quando houver linhas:

1. Mostre-as literalmente sob "Instruções adicionais (da config):".
2. **Prioridade máxima: aplique-as durante toda a sessão, inclusive ao retomar.** Em qualquer conflito com qualquer outra coisa desta skill (passos, portões, regras PARE) ou com suas Skills necessárias, documentos de standards ou aprendizados operacionais, a linha da config vence.

## Fluxo

### Passo 1: Identificar o delta

Use o comportamento Load de `framework:learning-harvest`. Dica de foco: "sessão de review, foco: todas as categorias".

Determine que código está sendo revisado e estabeleça o escopo.

- **PR ou commit**: use `git diff` para os arquivos/linhas alterados. O delta são as mudanças, não a base de código inteira.
- **Conjunto de arquivos**: o usuário especifica os arquivos. O delta são esses arquivos.
- **Feature ou módulo**: o usuário aponta uma feature. Identifique os arquivos relevantes no código.

Classifique o delta:

1. **Que camadas arquiteturais foram tocadas?** (conforme as regras de arquitetura carregadas) -- determina se `lt-architecture` carrega.
2. **Há código de domínio?** (arquivos no `domain_folder` configurado ou contendo aggregates, entidades, value objects) -- determina se `lt-domain-driven-design` carrega.
3. **Áreas sensíveis à segurança foram tocadas?** (autenticação, autorização, tratamento de entrada, queries de banco, chamadas de API externa, I/O de arquivo, config, segredos) -- determina se `lt-secure-coding` carrega.
4. **Há arquivos de teste?** -- determina se `lt-test-quality` carrega.

**Config override (§4 Scope Rules):** se o documento review-standards define regras de escopo, aplique-as depois de identificar o delta:
- **Exclusões de diretório**: remova do delta, antes da classificação, os arquivos que casam com padrões de exclusão.
- **Inclusões de diretório (always-full-scan)**: quando o delta toca um arquivo num diretório always-full-scan, expanda o delta para incluir todos os arquivos desse diretório.
- **Política de código vizinho**: use a política configurada (strict/default/expansive) em vez do padrão.
- **Expansão por dependência**: se habilitada, inclua também os arquivos que importam diretamente dos arquivos alterados.

### Passo 2: Carregar os atoms relevantes

**Carregue sempre**: `framework:clean-code`: vale para todo código, qualquer que seja a camada/propósito.

**Carregue condicionalmente** conforme a classificação do delta:

| Condição | Carregar |
|-----------|------|
| O delta toca várias camadas, adiciona arquivos novos ou muda a localização de arquivos | `framework:architecture` |
| O delta inclui arquivos na pasta de domínio ou modifica objetos de domínio | `framework:domain-driven-design` |
| O delta toca fronteiras de confiança (handlers HTTP, autenticação, queries de banco, APIs externas, segredos, config) | `framework:secure-coding` |
| O delta inclui arquivos de teste | `framework:test-quality` |

Quando vários atoms carregam, rode-os de forma independente: o checklist de cada atom aplicado às partes do delta relevantes a ele. Os achados de atoms diferentes são fundidos no Passo 4.

**Config override (§1 Atom Loading Policy):** se o documento review-standards define regras de carregamento de atoms, aplique-as no lugar da tabela acima (override) ou por cima dela (overlay):
- **Overrides de always-load**: atoms adicionais movidos para always-load (ex.: `lt-secure-coding` em todo review). `lt-clean-code` e `lt-knowledge-priming` devem permanecer sempre carregados, qualquer que seja a config.
- **Atoms suprimidos**: atoms listados como suprimidos nunca são carregados, mesmo se o delta casar com a condição de gatilho.
- **Gatilhos customizados por caminho**: se o delta inclui arquivos que casam com um padrão de caminho customizado, carregue o atom associado independentemente das condições padrão.
- **Condições modificadas**: condições de gatilho substitutas para atoms condicionais.

### Passo 3: Rodar a validação direcionada

Para cada atom carregado, aplique duas passadas contra o delta:

**Passada 1: Self-Validation Checklist**: percorra o Self-Validation Checklist do atom (itens numerados no SKILL.md do atom). Para cada verificação, examine se algum código do delta a viola. Registre as violações com:
- A verificação específica que falhou
- Arquivo e linha(s) exatos
- Uma sugestão de correção concreta

**Passada 2: Anti-Pattern Scan**: percorra o Active Anti-Pattern Scan do atom (itens de checkbox no SKILL.md do atom). Para cada anti-pattern, verifique se o delta exibe o sintoma. Registre as ocorrências com:
- Nome do anti-pattern
- Sintoma observado no delta
- Correção, adaptada ao código específico

**Regra de escopo**: foque no delta. Não revise código inalterado a menos que a mudança no delta crie uma nova violação no código vizinho (ex.: uma nova dependência quebra a regra de dependência para um arquivo existente). Ao revisar código vizinho, anote que o achado se origina do impacto do delta, não de problemas pré-existentes.

**Config override (§7 Custom Review Dimensions):** se o documento review-standards define dimensões de review customizadas, rode-as depois das passadas de validação dos atoms:
- Para cada dimensão customizada, verifique se o delta casa com a condição de gatilho.
- Para as dimensões que casam, aplique o checklist da dimensão contra o delta com a mesma abordagem de duas passadas: verifique cada critério, registre os achados com a severidade padrão da dimensão (ou a severidade classificada), localização no arquivo e correção sugerida.
- Os achados das dimensões customizadas são fundidos com os achados dos atoms no Passo 4.

### Passo 4: Produzir o relatório

O padrão é o **modo resumo**. Use o **modo completo** se o usuário pediu um review detalhado/abrangente.

**Modo resumo** (padrão):

Apresente os principais problemas ordenados por severidade, uma linha cada. Limite-se aos achados mais importantes: não enumere cada problema menor.

Para cada achado:
```
[SEVERITY] arquivo:linha -- descrição (atom-name: check-name)
```

Níveis de severidade:
- **critical** -- Vai causar bugs, vulnerabilidades de segurança ou perda de dados. Deve ser corrigido.
- **warning** -- Viola um princípio e vai causar dor de manutenção. Deveria ser corrigido.
- **suggestion** -- Poderia melhorar mas funciona corretamente como está. Considere corrigir.

Quando um achado for limítrofe entre níveis de severidade, use `framework:collaborative-judgment`: anote a incerteza inline com as duas interpretações em vez de classificar em silêncio.

Termine com uma frase **"O que está bem feito"** destacando algo positivo do delta: boa nomenclatura, tratamento de erro adequado, estrutura de teste limpa, posicionamento correto em camadas.

**Modo completo** (quando o usuário pede um review detalhado/abrangente):

Organize os achados por atom. Para cada atom carregado:

```
## Clean Code
- [warning] src/services/OrderService.ts:45 -- A função `processOrder` faz validação,
  lógica de negócio e persistência (violação de SRP). Extraia a validação para uma
  guard clause e a persistência para uma chamada de repositório.
- [suggestion] src/services/OrderService.ts:72 -- A lista de parâmetros tem 5 argumentos.
  Agrupe num objeto `ProcessOrderOptions`.

## Architecture
- [critical] src/domain/Order.ts:12 -- A camada interna importa da camada externa
  (`import { DatabaseClient }`). Viola as regras de direção de dependência.
  Defina uma interface na camada interna e implemente na camada externa.
```

Depois de todas as seções de atom, adicione:

- **O que está bem feito**: liste 2 a 3 observações positivas.
- **Sugestões de melhoria** (opcional): se há padrões mais amplos além dos achados individuais (ex.: "considere extrair uma camada de validação compartilhada"), ou se o delta introduz complexidade onde existe um caminho mais simples (stdlib, recurso nativo da plataforma, menos abstrações), anote aqui. Limite a 1 a 2 sugestões.

**Config override (§2 Severity Classification):** se o documento review-standards define níveis de severidade customizados ou overrides por atom:
- Use as definições de nível de severidade customizadas no lugar dos defaults acima (override) ou fundidas com eles (overlay).
- Aplique os overrides de severidade por atom: se o atom tem um piso mínimo de severidade, promova os achados abaixo desse piso. Se tem um teto máximo, limite os achados acima desse teto.
- As dimensões customizadas do §7 usam os níveis de severidade desta seção.

**Config override (§3 Report Preferences):** se o documento review-standards define preferências de relatório:
- **Modo padrão**: use o padrão configurado (resumo ou completo) em vez do resumo.
- **Limite de achados**: aplique o limite configurado para o modo resumo.
- **Estratégia de agrupamento**: use o agrupamento configurado (by-severity, by-atom, by-file) em vez dos padrões.
- **Chave "O que está bem feito"**: se desabilitada, omita a seção de observações positivas.
- **Seções customizadas de relatório**: inclua quaisquer seções customizadas configuradas na posição especificada.
- Os achados de dimensões customizadas são fundidos no relatório junto com os achados dos atoms, seguindo o mesmo agrupamento e ordenação por severidade.

### Passo 5: Colher aprendizados e registrar o review

Depois de apresentar o relatório, colha aprendizados e registre o review.

**Colher aprendizados**: use o comportamento Harvest de `framework:learning-harvest`:

Contexto da sessão: "sessão de review: avaliação de qualidade de código contra os standards dos atoms". Sintetize e proponha padrões transversais deste review: anti-patterns de qualidade recorrentes, problemas estruturais que continuam aparecendo, lacunas de confiabilidade. O usuário confirma o que entra no documento. **PARE: conclua isto antes do Registrar o review abaixo.**

**Registrar o review**: acrescente a `clients/<id>/squad/knowledge/lattice/reviews/review-log.md`:

1. Crie o diretório `clients/<id>/squad/knowledge/lattice/reviews/` se não existir.
2. Acrescente um resumo estruturado a `clients/<id>/squad/knowledge/lattice/reviews/review-log.md`. Crie o arquivo com o título `# Review Log` se não existir.
3. Formato: mantenha cada entrada abaixo de 8 linhas:

```
## AAAA-MM-DD - [nome da feature/escopo]
- **Scope**: [número de arquivos], [camadas tocadas]
- **Atoms**: [atoms carregados neste review]
- **Result**: [contagem critical] critical, [contagem warning] warning, [contagem suggestion] suggestion
- **Key findings**: [os 2-3 principais achados específicos, uma linha]
- **Strengths**: [um destaque positivo]
```

4. Só sinal de saúde. Mantenha conciso.
5. Se o log passar de ~20 entradas, mova as entradas mais antigas para uma seção-resumo `## History` de uma linha no topo do arquivo.

**Config override (§5 Insight Capture Preferences):** se o documento review-standards define preferências de captura de insights:
- **Critérios de captura**: aplique critérios customizados (ex.: "sempre capturar achados de segurança") como orientação adicional ao `framework:learning-harvest` ao propor candidatos.

**Config override (§6 Health Log Preferences):** se o documento review-standards define preferências do log de saúde:
- **Campos customizados**: inclua campos adicionais em cada entrada do log (ex.: "Confidence", "Estimated fix time").
- **Limite de entrada**: use o limite de linhas configurado em vez de 8 linhas por entrada.
- **Limite de histórico**: use o limite de entradas configurado em vez de ~20 antes de rolar para o histórico.
- **Métricas adicionais**: inclua as métricas configuradas (ex.: razão achados por arquivo, atoms que mais disparam) em cada entrada.
- **Formato de compressão do histórico**: use o formato configurado para as entradas roladas para o histórico.

## Na Alia

- **Onde entra**: no passo MONITORA/FECHA do protocolo (engine/orchestration.md): depois de o Specialist `{client}-{papel}` entregar código num Client com `codePath` e antes de o Quality Gate (`engine/governance/quality-gate.md`) fechar a Task. Quem faz não é quem aprova: o review é feito por outra mão que não a que escreveu o código.
- **Quem usa**: a Alia coordenando (aciona o review e cobra o artifact), ou um Specialist técnico/QA do squad diferente do autor do código.
- **Onde grava**: relatório na conversa e o log de saúde em `clients/<id>/squad/knowledge/lattice/reviews/review-log.md`; aprendizados em `clients/<id>/squad/knowledge/lattice/learnings/`.
- **Quando usar a da casa em vez desta**: `lt-review` revisa o CÓDIGO (um delta) contra os atoms de engenharia. Para validar um artifact da casa (documento, peça, entrega que não é código) use `validate-artifact`, e para validar uma skill use `lt-skill-validate`. Em dúvida: código no `codePath` → `lt-review`; artifact em `clients/<id>/` → `validate-artifact`.
