---
name: lt-language-idioms-refiner
description: "Conduz uma conversa estruturada para definir os idiomas e padrões específicos da linguagem de um repositório. Produz o documento language-idioms.md, consumido por vários átomos para adaptar o pseudocódigo padrão à linguagem do projeto. Use na abertura de um Client com codePath, antes de o Specialist técnico escrever código, ou ao trocar de linguagem."
trigger: configurar linguagem, definir idiomas da linguagem, language idioms, padrões da linguagem, adaptar para Go/Rust/Python, trocar a linguagem do projeto
provenance: "techygarg/lattice@MIT (Rahul Garg), importado 2026-12-02 TASK-1221"
layer: refiner
---

# Refinador de Language Idioms

## O que isto produz

- **Saída**: `clients/<id>/squad/knowledge/lattice/standards/language-idioms.md` (ou um caminho customizado em `clients/<id>/squad/knowledge/lattice/config.yaml` -> `paths.language_idioms`)
- **Modo**: Sempre autônomo. Não existem padrões de linguagem embutidos nos átomos para sobrepor. Em revisões, carregue o documento existente e atualize as seções no lugar.
- **Chaves de configuração**:
  - `language` (nível superior): identificador da linguagem (ex.: `go`, `rust`, `python`, `java`, `typescript`)
  - `paths.language_idioms`: caminho do documento produzido
- **Template**: Leia `./assets/template.md` para a estrutura completa do documento, exemplos pré-preenchidos e comentários de orientação da entrevista
- **Consumido por**: Vários átomos referenciam seções específicas pelo nome do título:

| Seção | Consumida por |
|-------|---------------|
| **Error Handling** | átomo `lt-clean-code` (§8), átomo `lt-secure-coding` (§2 mensagens de erro de validação) |
| **Type System & Object Model** | átomo `lt-clean-code` (§1 SRP/coesão), átomo `lt-domain-driven-design` (entidades, VOs, agregados) |
| **Naming Conventions** | átomo `lt-clean-code` (§4) |
| **Testing Patterns** | átomo `lt-test-quality` (§5 nomes, §4 isolamento, §6 builders) |
| **Parameter & Function Design** | átomo `lt-clean-code` (§2 tamanho de função, §5 parâmetros) |
| **Dependency Management** | átomo `lt-clean-code` (§9 testabilidade/DI), átomo `lt-architecture` (direção de dependência) |

Estes seis títulos de seção são o **contrato estável**. Os átomos os referenciam pelo nome, por isso os títulos ficam em inglês, exatamente como estão acima, mesmo no documento produzido em português. Os consumidores podem acrescentar outras seções, mas estas seis precisam estar presentes.

## Esclarecimento de escopo

Este documento captura **como a linguagem do projeto expressa padrões de engenharia**: os idiomas em nível de linguagem de que os átomos precisam para adaptar seus pseudocódigos padrão. Limites claros:

| Assunto | Onde pertence | Não entra aqui |
|---------|---------------|----------------|
| Identidade do projeto, stack, layout de diretórios | átomo `lt-knowledge-priming` | Nenhuma estrutura de projeto ou doc de framework |
| Regras de artesanato de código (limites, heurísticas) | átomo `lt-clean-code` / overlay | Nenhum limite de tamanho de função nem regra de DRY |
| Camadas de arquitetura, direção de dependência | átomo `lt-architecture` / overlay | Nenhuma definição de camada |
| Guardrails de modelagem de domínio | átomo `lt-domain-driven-design` / overlay | Nenhuma regra de agregado |
| Preferências do time dentro da linguagem | Overlays específicos de átomo | Nenhuma decisão de time (veja abaixo) |

**Distinção-chave em relação aos overlays de átomo**: este documento descreve *como a linguagem funciona*. Os overlays de átomo descrevem *como o time trabalha dentro da linguagem*.

- **Documento de language idioms**: "Go usa retornos de erro explícitos (`if err != nil`), não exceções"
- **Overlay de clean-code**: "Usamos `fmt.Errorf('context: %w', err)` para encapsular, tipos de erro customizados para erros de domínio"

Os idiomas da linguagem são fatos sobre a linguagem. Os overlays de átomo são escolhas do time.

## Antes de começar

### Verifique se há documentos existentes

1. Leia `clients/<id>/squad/knowledge/lattice/config.yaml`. O `paths.language_idioms` aponta para um arquivo?
2. Se sim, leia esse arquivo. Pergunte ao usuário:
   - "Você já tem um documento de language idioms para **[linguagem]**. Quer **revisá-lo** (atualizar seções específicas), **começar do zero** (nova entrevista) ou **trocar de linguagem**?"
   - Revisar: carregue o documento existente e percorra apenas as seções que o usuário quer mudar.
   - Começar do zero: siga o fluxo completo de entrevista abaixo.
   - Trocar de linguagem: siga a entrevista completa para a nova linguagem; o documento existente será substituído.
3. Se não houver config nem documento existente, siga o fluxo completo de entrevista.

### Detecte a linguagem

Determine a linguagem do projeto antes de começar a entrevista:

1. **Pela config**: verifique a chave `language` em `clients/<id>/squad/knowledge/lattice/config.yaml`.
2. **Pelos arquivos do projeto** (se não houver a chave na config):
   - `package.json` → TypeScript / JavaScript
   - `tsconfig.json` → TypeScript (confirma sobre JavaScript)
   - `go.mod` → Go
   - `pom.xml` ou `build.gradle` ou `build.gradle.kts` → Java ou Kotlin
   - `Cargo.toml` → Rust
   - `requirements.txt` ou `pyproject.toml` ou `setup.py` → Python
   - `Gemfile` → Ruby
   - `*.csproj` ou `*.sln` → C# / .NET
   - `Package.swift` → Swift
3. **Várias linguagens detectadas**: pergunte ao usuário qual é a principal. Um documento de language idioms por projeto (cobre a linguagem principal).
4. **Nenhuma detecção**: pergunte diretamente ao usuário.

<!-- synced with lt-lattice-init "Language/framework detection" -- edit both -->

Apresente a linguagem detectada: "Detectei que este é um projeto **Go** (achei `go.mod`). Vou propor padrões idiomáticos de Go para cada seção. Você pode confirmar ou ajustar."

## Fluxo da entrevista

Este refinador funciona de modo diferente dos outros. Em vez de mostrar padrões e perguntar "muda ou mantém?", ele **propõe conteúdo específico da linguagem** e pergunta "isso corresponde ao uso do seu time?"

### Passo 1: Confirmar linguagem e versão

"Detectei **[Linguagem] [versão]**. Está correto?"

Registre linguagem e versão. Elas vão no frontmatter do documento.

### Passo 2: Percorrer as seções com propostas

Para cada uma das 6 seções:

1. **Proponha** conteúdo pré-preenchido com base na linguagem detectada (veja Propostas por linguagem abaixo).
2. **Apresente** a proposta: "Isto é o que eu recomendaria para [Linguagem]. Corresponde a como seu time usa [Linguagem]?"
3. **O usuário confirma** → registre como está.
4. **O usuário ajusta** → converse sobre os detalhes, registre a versão dele.

### Passo 3: Seções adicionais

Depois das 6 seções centrais, pergunte: "Há padrões específicos da linguagem que eu deva acrescentar? Por exemplo: padrões de concorrência, gerenciamento de memória, idiomas de async/await ou convenções específicas de framework."

Registre as seções adicionais que o usuário quiser.

### Passo 4: Produzir o documento

Monte e escreva o documento.

## Guia de entrevista seção a seção

Leia `./assets/template.md` e siga os comentários `<!-- INTERVIEW GUIDANCE: -->` de cada seção.

### As 6 seções centrais

| # | Seção | O que captura |
|---|-------|---------------|
| 1 | **Error Handling** | Filosofia de erro da linguagem (exceções, retornos de erro, tipos Result), padrões de propagação de erro, idiomas de criação de erro |
| 2 | **Type System & Object Model** | Classes vs structs, interfaces (nominais vs estruturais), herança vs composição, generics, idiomas de segurança de tipos |
| 3 | **Naming Conventions** | Convenções de caixa, modificadores de visibilidade, estilo de siglas, nomes de pacote/módulo, padrões idiomáticos |
| 4 | **Testing Patterns** | Idiomas do framework de teste, organização de testes, padrões de asserção, abordagem de mocks, estilo de nome de teste |
| 5 | **Parameter & Function Design** | Idiomas de passagem de argumentos, padrões de opções/config, retornos múltiplos, parâmetros nomeados, assinaturas de função |
| 6 | **Dependency Management** | Abordagem de DI (container vs manual), posição das interfaces, padrões de ligação, convenções de import/módulo |

### Consciência entre seções

| Decisão em | Afeta | Como |
|------------|-------|------|
| §1 Error Handling | §4 Testing | Os padrões de erro determinam como os caminhos de erro são testados |
| §2 Type System | §5 Parameters, §6 Dependencies | O modelo de objetos molda as assinaturas de função e a abordagem de DI |
| §3 Naming | §4 Testing | As convenções de nomes valem também para nomes de teste |

## Propostas por linguagem

Para linguagens conhecidas, pré-preencha cada seção com padrões idiomáticos. A entrevista confirma ou ajusta esses padrões. Para linguagens não reconhecidas, faça perguntas abertas.

### Go

| Seção | Resumo da proposta |
|-------|--------------------|
| Error Handling | Retornos de erro explícitos (`value, err := ...`), `if err != nil`, encapsulamento de erro com `fmt.Errorf("context: %w", err)`, erros sentinela para casos esperados, sem exceções |
| Type System | Structs com métodos (funções receptoras), interfaces implícitas (tipagem estrutural), composição por embedding, sem herança, sem classes |
| Naming | Exportado = maiúscula inicial, não exportado = minúscula, nomes curtos em escopos pequenos, siglas totalmente em maiúsculas (`HTTP`, `ID`), o nome do pacote faz parte do identificador (`http.Client`, não `http.HTTPClient`) |
| Testing | Testes orientados a tabela, `t.Run` para subtestes, parâmetro `testing.T`, arquivos `_test.go` junto do código, nenhuma biblioteca de asserção necessária (comparações da stdlib) |
| Parameters | Aceitar interfaces e retornar structs, padrão de opções funcionais para config (`WithTimeout(5*time.Second)`), múltiplos valores de retorno, sem sobrecarga de método |
| Dependencies | Passar interfaces como parâmetro (não DI por construtor), definir interfaces no consumidor e não no provedor, sem container de DI, ligação explícita em `main()` ou `cmd/` |

### Rust

| Seção | Resumo da proposta |
|-------|--------------------|
| Error Handling | `Result<T, E>` para recuperável, `panic!` para irrecuperável, operador `?` para propagação, `thiserror` para erros de biblioteca, `anyhow` para erros de aplicação |
| Type System | Structs + blocos impl, traits (implementação explícita), enums com dados (tipos algébricos), ownership/borrowing, sem herança, sem null (`Option<T>` no lugar) |
| Naming | `snake_case` para funções/variáveis, `PascalCase` para tipos/traits, `SCREAMING_SNAKE` para constantes, nomes de lifetime curtos (`'a`, `'b`) |
| Testing | Atributo `#[test]`, `#[cfg(test)] mod tests` no mesmo arquivo, testes de integração no diretório `tests/`, macros `assert_eq!`/`assert!` |
| Parameters | Ownership: emprestar (`&T`) vs mover, limites genéricos (`impl Trait`), padrão builder para config complexa, sem parâmetros padrão |
| Dependencies | Objetos de trait (`dyn Trait`) ou generics (`impl Trait`) para abstração, sem container de DI, construção explícita |

### Python

| Seção | Resumo da proposta |
|-------|--------------------|
| Error Handling | EAFP em vez de LBYL (try/except, não verificações com if), gerenciadores de contexto (`with`) para limpeza, exceções customizadas herdando de classes base, raise/except |
| Type System | Classes, dataclasses (`@dataclass`), protocols para tipagem estrutural (PEP 544), duck typing, type hints incentivados mas opcionais em tempo de execução |
| Naming | `snake_case` para funções/variáveis, `PascalCase` para classes, `SCREAMING_SNAKE` para constantes, convenção `_private` (um sublinhado), `__dunder__` para métodos mágicos |
| Testing | pytest preferido, fixtures para setup/teardown, `@pytest.mark.parametrize` para testes orientados a dados, `assert` simples (o pytest reescreve), arquivos `test_*.py` |
| Parameters | `**kwargs` para opções, argumentos nomeados/por palavra-chave, valores padrão, dataclass ou TypedDict para objetos de config |
| Dependencies | Injeção por construtor com protocols/ABCs, ou parâmetros de função, sem container de DI pesado (ou `dependency-injector` se necessário) |

### Java / Kotlin

| Seção | Resumo da proposta |
|-------|--------------------|
| Error Handling | **Java**: exceções não verificadas preferidas às verificadas (estilo moderno), exceções customizadas estendem `RuntimeException`. **Kotlin**: padrão Result com sealed class, `runCatching`, sem exceções verificadas |
| Type System | **Java**: classes, interfaces, records (16+), sealed classes (17+). **Kotlin**: data classes, hierarquias seladas, null safety (`?`), funções de extensão |
| Naming | `camelCase` para variáveis/métodos, `PascalCase` para classes/interfaces, `SCREAMING_SNAKE` para constantes, pacotes em `lowercase.dotted` |
| Testing | JUnit 5, `@Test`, `@ParameterizedTest`, `@Nested` para agrupar, Mockito (Java) / MockK (Kotlin), AssertJ para asserções fluentes |
| Parameters | **Java**: padrão builder para mais de 3 parâmetros, sobrecarga de método. **Kotlin**: argumentos nomeados, valores padrão, data class de config |
| Dependencies | Injeção por construtor (Spring, Guice ou manual), containers de DI são idiomáticos, programar para interfaces |

### TypeScript

| Seção | Resumo da proposta |
|-------|--------------------|
| Error Handling | try/catch com subclasses customizadas de Error, tratamento de erro tipado opcional (padrão Result via bibliotecas), sem exceções verificadas |
| Type System | Interfaces, type aliases, tipos união/interseção, generics, `unknown` em vez de `any`, uniões discriminadas para estado |
| Naming | `camelCase` para variáveis/funções, `PascalCase` para tipos/classes/enums, `SCREAMING_SNAKE` para constantes, sem prefixo `I` em interfaces |
| Testing | Jest ou Vitest, blocos `describe`/`it`, funções mock (`jest.fn()`), asserções `expect().toBe()`, `.test.ts` ou `.spec.ts` junto do código |
| Parameters | Objetos de opções com desestruturação, valores padrão, parâmetros rest, assinaturas sobrecarregadas para estreitamento de tipos |
| Dependencies | Injeção por construtor, DI opcional (tsyringe, inversify), ou funções fábrica em nível de módulo |

### C# / .NET

| Seção | Resumo da proposta |
|-------|--------------------|
| Error Handling | Exceções para casos excepcionais, exceções customizadas a partir da base `Exception`, `try/catch/finally`, sem códigos de erro para lógica de negócio, padrão `Result` ganhando popularidade |
| Type System | Classes, interfaces (explícitas), records (C# 9+), structs (tipos por valor), tipos de referência anuláveis (C# 8+), generics |
| Naming | `PascalCase` para métodos/propriedades/classes, `camelCase` para variáveis locais/parâmetros, `_camelCase` para campos privados, prefixo `I` para interfaces (`IService`) |
| Testing | xUnit ou NUnit, `[Fact]`/`[Theory]` (xUnit), `[Test]`/`[TestCase]` (NUnit), FluentAssertions, Moq para mocks |
| Parameters | Parâmetros nomeados, parâmetros opcionais com padrão, padrão builder ou padrão options (`IOptions<T>`) para config |
| Dependencies | Injeção por construtor via DI embutida (`IServiceCollection`), containers de DI idiomáticos, interface primeiro |

### Outras linguagens

Para linguagens não listadas acima, use perguntas abertas em cada seção:

1. "Como [Linguagem] trata erros? Exceções, retornos de erro, tipos algébricos ou outra coisa?"
2. "Qual é o modelo de objetos? Classes, structs, traits, protocolos? Herança ou composição?"
3. "Quais são as convenções de nomes? Estilo de caixa, marcadores de visibilidade, nomes de módulo?"
4. "Qual é o ecossistema de testes? Framework, organização, estilo de asserção?"
5. "Como vocês passam configuração e opções para funções? Parâmetros nomeados, objetos, builders?"
6. "Como a injeção de dependência é tratada? Containers, ligação manual, interfaces como parâmetro?"

## Montagem da saída

1. Frontmatter YAML: `language` e `version`
2. Linha de título: `# Language Idioms: {Language}`
3. As 6 seções centrais com o conteúdo confirmado/ajustado
4. Quaisquer seções adicionais que o usuário tenha acrescentado
5. Remova todos os comentários `<!-- INTERVIEW GUIDANCE: -->`

**Tamanho alvo**: 40 a 60 linhas de conteúdo focado. Cada seção deve ter de 4 a 8 linhas: uma breve declaração de filosofia mais os principais padrões idiomáticos em lista concisa. Sem exemplos de código: os átomos têm seus próprios exemplos em pseudocódigo, que adaptam usando a orientação deste documento.

**Determine o caminho de saída:**
1. Se `clients/<id>/squad/knowledge/lattice/config.yaml` existir e tiver `paths.language_idioms`, use esse caminho.
2. Caso contrário, use por padrão `clients/<id>/squad/knowledge/lattice/standards/language-idioms.md`.

**Atualize a configuração:**
1. Defina `language: {language}` no nível superior (crie ou atualize).
2. Defina `paths.language_idioms` apontando para o arquivo de saída.
3. Se `clients/<id>/squad/knowledge/lattice/config.yaml` não existir, crie-o. Preserve todo o conteúdo existente.

**Confirme ao usuário:**
"Seu documento de language idioms foi escrito em `[CAMINHO]` para **[Linguagem] [versão]**. Os seguintes átomos agora vão adaptar seus padrões: lt-clean-code, lt-test-quality, lt-secure-coding, lt-domain-driven-design e lt-architecture."

## Verificações de qualidade do documento

Antes de escrever o documento final, confira:

- [ ] Os 6 títulos de seção centrais estão presentes e idênticos: `Error Handling`, `Type System & Object Model`, `Naming Conventions`, `Testing Patterns`, `Parameter & Function Design`, `Dependency Management`
- [ ] O conteúdo é específico da linguagem, não um conselho genérico ("use retornos de erro", não "trate os erros direito")
- [ ] Nenhuma regra de artesanato de código (limites, tetos de complexidade). Elas pertencem aos overlays de átomo
- [ ] Nenhuma informação de identidade do projeto (stack, layout de diretórios). Isso pertence ao knowledge-priming
- [ ] O conteúdo é conciso: cada seção com 4 a 8 linhas, documento total abaixo de 60 linhas
- [ ] O frontmatter tem os valores corretos de `language` e `version`
- [ ] O arquivo de config foi atualizado corretamente, com a chave `language` e `paths.language_idioms`
- [ ] Nenhum comentário `<!-- INTERVIEW GUIDANCE: -->` sobrou na saída

## Na Alia

- **Passo do protocolo**: entra no passo 3 (DELEGA), antes de o Specialist técnico escrever código num Client com `codePath`, e quando o Client troca de linguagem principal.
- **Quem usa**: a Alia coordenando a abertura do Client, ou o Specialist técnico (`{client}-{papel}`). A linguagem vem de `clients/<id>/client.md` (campo `codePath`) e dos arquivos do projeto.
- **Onde grava**: `clients/<id>/squad/knowledge/lattice/standards/language-idioms.md`, mais as chaves `language` e `paths.language_idioms` em `clients/<id>/squad/knowledge/lattice/config.yaml`.
- **Conferência**: o documento é um Artifact que resolve em disco e passa pelo Quality Gate (`engine/governance/quality-gate.md`) no passo 5 (FECHA).
