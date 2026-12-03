---
language: {language}
version: "{version}"
---

<!-- Este é o template da saída do lt-language-idioms-refiner.
     As seções marcadas com <!-- INTERVIEW GUIDANCE: --> contêm instruções
     para a entrevista do refinador. Remova TODOS os comentários de orientação da saída final.

     IMPORTANTE: Os 6 títulos de seção centrais abaixo são um CONTRATO ESTÁVEL.
     Vários átomos referenciam estes títulos pelo nome exato (em inglês). Não os renomeie.
     Seções adicionais podem ser acrescentadas depois das 6 centrais. -->

# Language Idioms: {Language}

<!-- INTERVIEW GUIDANCE:
Substitua {Language} pelo nome da linguagem detectada ou confirmada (ex.: "Go", "Rust", "Python").
Substitua {language} e {version} no frontmatter pelo identificador em minúsculas e pela string de versão. -->

## Error Handling

<!-- INTERVIEW GUIDANCE:
Esta seção é consumida por:
- átomo lt-clean-code §8 (Error Handling): adapta o pseudocódigo throw/catch aos idiomas da linguagem
- átomo lt-secure-coding §1 (Trust Boundary Identification): adapta os padrões de mensagem de erro nas fronteiras

PROPONHA com base na linguagem detectada (veja Propostas por linguagem no SKILL.md).
Apresente: "Para [Linguagem], a abordagem idiomática de tratamento de erro é [proposta]. Isso corresponde ao seu time?"

Perguntas de aprofundamento se o usuário quiser ajustar:
- "Seu time usa alguma biblioteca de erro específica? (ex.: Go: pkg/errors vs fmt.Errorf, Rust: thiserror vs anyhow)"
- "Como vocês distinguem erros recuperáveis de irrecuperáveis?"
- "Algum tipo de erro ou convenção de encapsulamento específico do projeto?"

Registre:
- Filosofia de erro (uma frase: exceções, retornos de erro, tipos Result etc.)
- Padrão de criação de erro (como os erros são construídos)
- Padrão de propagação de erro (como os erros sobem pela pilha de chamadas)
- Quaisquer idiomas ou bibliotecas notáveis

Alvo: 4 a 8 linhas. Sem exemplos de código: os átomos adaptam o próprio pseudocódigo usando estas descrições.
-->

{Language} usa {error_philosophy}. {Error_creation_pattern}. {Error_propagation_pattern}.

{Idiomas de erro adicionais ou escolhas de biblioteca, se houver.}

## Type System & Object Model

<!-- INTERVIEW GUIDANCE:
Esta seção é consumida por:
- átomo lt-clean-code §1 (Single Responsibility): adapta a orientação de coesão de classe/struct
- átomo lt-domain-driven-design: adapta os padrões de implementação de entidade, value object e agregado

PROPONHA com base na linguagem detectada.
Apresente: "Para [Linguagem], o sistema de tipos usa [proposta]. Isso corresponde?"

Perguntas de aprofundamento se o usuário quiser ajustar:
- "Vocês usam o sistema de tipos completo da linguagem? (ex.: Go: usam generics? TypeScript: modo strict?)"
- "Classes, structs, ambos? Como vocês modelam objetos de domínio?"
- "Herança ou composição? Como seu time obtém polimorfismo?"
- "Como sua linguagem trata null/ausência? (null, Option, Maybe, nil)"

Registre:
- Construções de tipo primárias (classes, structs, data classes, records etc.)
- Mecanismo de interface (nominal, estrutural, implícita, traits, protocolos)
- Modelo de composição (herança, embedding, mixins, traits)
- Idioma de tratamento de null

Alvo: 4 a 8 linhas.
-->

{Primary_type_constructs}. {Interface_mechanism}. {Composition_model}. {Null_handling}.

## Naming Conventions

<!-- INTERVIEW GUIDANCE:
Esta seção é consumida por:
- átomo lt-clean-code §4 (Meaningful Naming): adapta a tabela de padrões de nomes às convenções da linguagem

PROPONHA com base na linguagem detectada.
Apresente: "Para [Linguagem], as convenções de nomes padrão são [proposta]. Algum desvio específico do time?"

Perguntas de aprofundamento se o usuário quiser ajustar:
- "Alguma abreviação que seu time considera aceitável além do padrão da linguagem? (ex.: ctx, req, resp)"
- "Convenções de nomes de pacote/módulo?"
- "Vocês seguem o padrão da comunidade da linguagem à risca ou têm variações do time?"

Registre:
- Convenções de caixa (snake_case, camelCase, PascalCase, e para o quê)
- Marcadores de visibilidade (maiúsculas, sublinhados, palavras-chave)
- Estilo de siglas
- Nomes de pacote/módulo

Alvo: 4 a 6 linhas. Breve: as convenções de nomes são bem documentadas por linguagem; capture só o que o átomo precisa.
-->

{Case_conventions}. {Visibility_markers}. {Acronym_style}. {Package_module_naming}.

## Testing Patterns

<!-- INTERVIEW GUIDANCE:
Esta seção é consumida por:
- átomo lt-test-quality §5 (Test Naming Conventions): adapta os exemplos de nomes ao framework de teste da linguagem
- átomo lt-test-quality §4 (Test Isolation Techniques): adapta os padrões de isolamento aos idiomas da linguagem
- átomo lt-test-quality §6 (Test Data Builders and Factories): adapta os padrões de builder às construções da linguagem

PROPONHA com base na linguagem detectada.
Apresente: "Para [Linguagem], a abordagem de testes costuma ser [proposta]. É isso que seu time usa?"

Perguntas de aprofundamento se o usuário quiser ajustar:
- "Qual framework de teste? (ex.: Go: stdlib, Rust: embutido, Python: pytest vs unittest, Java: JUnit 5 vs TestNG)"
- "Organização dos arquivos de teste? Junto do código ou em diretório de testes separado?"
- "Abordagem de mocks? (ex.: Go: interfaces, Python: unittest.mock, Java: Mockito)"
- "Biblioteca de asserção? (ex.: AssertJ, FluentAssertions, testify)"
- "Testes orientados a dados/parametrizados? Orientados a tabela?"

Registre:
- Framework de teste e abordagem de asserção
- Organização e nomes dos arquivos de teste
- Idioma de mock/stub
- Padrão de teste orientado a dados

Alvo: 4 a 8 linhas.
-->

{Test_framework_and_assertions}. {Test_file_organization}. {Mocking_idiom}. {Data_driven_pattern}.

## Parameter & Function Design

<!-- INTERVIEW GUIDANCE:
Esta seção é consumida por:
- átomo lt-clean-code §2 (Small, Focused Functions): adapta o desenho de funções às capacidades da linguagem
- átomo lt-clean-code §5 (Parameter Design): adapta os padrões de agrupamento e opções aos idiomas da linguagem

PROPONHA com base na linguagem detectada.
Apresente: "Para [Linguagem], o desenho de funções e parâmetros costuma seguir [proposta]. Isso corresponde?"

Perguntas de aprofundamento se o usuário quiser ajustar:
- "Sua linguagem suporta argumentos nomeados/por palavra-chave? Vocês os usam?"
- "Múltiplos valores de retorno? Como vocês lidam com eles?"
- "Padrão de opções/config? (ex.: Go: opções funcionais, Python: **kwargs, Java: builders)"
- "Sobrecarga de método disponível e usada?"

Registre:
- Idioma de passagem de argumentos (posicional, nomeado, desestruturado etc.)
- Padrão de opções/config para entradas complexas
- Retornos múltiplos ou parâmetros de saída
- Sobrecarga de método / parâmetros padrão

Alvo: 4 a 6 linhas.
-->

{Argument_passing_idiom}. {Options_config_pattern}. {Multiple_returns}. {Overloading_defaults}.

## Dependency Management

<!-- INTERVIEW GUIDANCE:
Esta seção é consumida por:
- átomo lt-clean-code §9 (Test-Friendly Code): adapta os padrões de DI e testabilidade
- átomo lt-architecture: adapta a imposição da direção de dependência aos idiomas da linguagem

PROPONHA com base na linguagem detectada.
Apresente: "Para [Linguagem], a injeção de dependência costuma ser feita via [proposta]. Isso corresponde ao seu time?"

Perguntas de aprofundamento se o usuário quiser ajustar:
- "Container de DI ou ligação manual? Qual?"
- "Onde vocês definem as interfaces, no provedor ou no consumidor?"
- "Como vocês ligam as dependências no ponto de entrada? (função main, composition root, config do framework)"
- "Convenções de import/módulo que afetam a estrutura de dependências?"

Registre:
- Abordagem de DI (container, injeção por construtor, parâmetros de função etc.)
- Posição das interfaces (lado do provedor vs lado do consumidor)
- Local da ligação (main, composition root, config do framework)
- Convenções notáveis

Alvo: 4 a 6 linhas.
-->

{DI_approach}. {Interface_placement}. {Wiring_location}. {Notable_conventions}.

<!-- INTERVIEW GUIDANCE:
Depois de todas as 6 seções centrais, pergunte:
"Há padrões específicos da linguagem que eu deva acrescentar e que não estão cobertos acima? Por exemplo:
- Padrões de concorrência (goroutines, async/await, threads)
- Gerenciamento de memória (ownership, ajuste de GC, padrões de pool)
- Organização de módulos/pacotes
- Idiomas específicos de framework"

Se o usuário acrescentar seções, use o formato de título ## e mantenha-as concisas (4 a 8 linhas cada).
Essas seções adicionais não são referenciadas pelos átomos por padrão, mas dão contexto
útil quando carregadas junto com as seções centrais.

LEMBRE: remova todos os comentários <!-- INTERVIEW GUIDANCE: --> da saída final.
O documento produzido deve ser uma especificação limpa e enxuta (~40 a 60 linhas). -->
