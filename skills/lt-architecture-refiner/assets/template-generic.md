# Template do Refinador de Arquitetura (genérico)

Este template define a estrutura do documento de saída `clients/<id>/squad/knowledge/lattice/standards/architecture.md` para estilos que não são clean architecture (hexagonal, monolito modular, personalizado etc.). É usado quando `architecture_mode: custom` está definido. Contém comentários de orientação da entrevista, que são removidos da saída final.

Ao produzir a saída, remova todos os comentários `<!-- INTERVIEW GUIDANCE: -->`. O documento final é uma especificação, não um registro de conversa.

---

## Frontmatter

<!-- INTERVIEW GUIDANCE:
O documento de arquitetura genérico sempre usa o modo override: não há padrões embutidos
para sobrepor. O átomo de arquitetura lê este documento como a única referência.
-->

```yaml
---
mode: override
---
```

---

## Preâmbulo

<!-- INTERVIEW GUIDANCE:
Inclua o preâmbulo com o nome do estilo de arquitetura selecionado.
-->

> Estes são os princípios de arquitetura de [NOME DO PROJETO], seguindo uma arquitetura [NOME DO ESTILO]. Este documento é a única referência do átomo `lt-architecture`: não há padrões embutidos.

**Sumário:**

1. [Layer Definitions](#1-layer-definitions)
2. [Dependency Rules](#2-dependency-rules)
3. [Boundary Rules](#3-boundary-rules)
4. [Per-Layer Rules](#4-per-layer-rules)
5. [Key Flows](#5-key-flows)
6. [Validation Checklist](#6-validation-checklist)
7. [Anti-Patterns](#7-anti-patterns)
8. [Ambiguity Signals](#8-ambiguity-signals)

---

## 1. Layer Definitions

<!-- INTERVIEW GUIDANCE:
Pergunte: "Quais camadas sua arquitetura usa? Descreva cada camada e sua responsabilidade."

Para Hexagonal / Ports & Adapters, inicie a conversa:
"A arquitetura hexagonal normalmente tem:
- Core Domain: regras de negócio e lógica de domínio
- Ports: interfaces que definem como o núcleo se comunica com o exterior
- Adapters: implementações que ligam as portas à infraestrutura real (BD, HTTP, mensageria)
Isso corresponde ao seu projeto, ou vocês usam outra terminologia?"

Para Monolito modular, inicie:
"O monolito modular normalmente tem fatias verticais: cada módulo é dono das próprias camadas internas.
Quais são seus módulos? E dentro de cada módulo, quais camadas vocês usam?"

Para Personalizado, pergunte:
"Descreva cada camada da sua arquitetura: o nome, o que pertence a ela e pelo que ela é responsável."

Perguntas de aprofundamento:
- Quantas camadas vocês têm?
- Há uma camada shared/common para preocupações transversais?
- Quais diretórios correspondem a cada camada?
- Existe uma camada mais interna clara, sem dependências para fora?

Registre: uma tabela com Nome da camada, Responsabilidade e mapeamento típico de diretório.
-->

| Camada | Responsabilidade | Diretório típico |
|--------|------------------|------------------|
| (preencher conforme a entrevista) | | |

### Directory Mapping

```
src/
├── (preencher conforme a entrevista)
```

---

## 2. Dependency Rules

<!-- INTERVIEW GUIDANCE:
Pergunte: "Quais camadas podem depender de quais? Qual é a direção da dependência?"

Mostre um diagrama ASCII como ponto de partida, conforme o estilo:

Para Hexagonal:
"Na arquitetura hexagonal, a regra típica é:
- Os Adapters dependem das Ports
- As Ports dependem do Core Domain
- O Core Domain não depende de nada
Isso corresponde ao seu projeto?"

Para Monolito modular:
"No monolito modular, as regras típicas são:
- Os módulos não devem depender dos internos uns dos outros
- Os módulos se comunicam por contratos públicos (APIs, eventos)
- Dentro de um módulo, as camadas internas não têm dependências para fora
Isso corresponde ao seu projeto?"

Para Personalizado:
"Descreva suas regras de dependência: quais camadas podem importar de quais?"

Perguntas de aprofundamento:
- Há uma regra estrita só para dentro, ou existem exceções?
- Como vocês tratam a inversão de dependência quando uma camada interna precisa acionar algo numa camada externa?
- Que formato vocês usam para os dados que cruzam fronteiras? (DTOs, eventos, objetos simples)

Registre: um diagrama ASCII mostrando a direção da dependência + regras em prosa.
-->

```
(preencher o diagrama ASCII de dependências conforme a entrevista)
```

**Dados que cruzam fronteiras**: (preencher conforme a entrevista: DTOs, eventos, objetos simples etc.)

---

## 3. Boundary Rules

<!-- INTERVIEW GUIDANCE:
Pergunte: "Como suas camadas se comunicam entre si?"

Perguntas de aprofundamento:
- As camadas se comunicam por interfaces, eventos, chamadas diretas de método ou uma mistura?
- Vocês usam injeção de dependência? Com qual mecanismo? (container de DI, manual, fornecido pelo framework)
- Há padrões específicos para cruzar fronteiras? (portas, mediators, barramentos de evento)
- A comunicação entre módulos é diferente da comunicação entre camadas?

Registre: os padrões de comunicação, a abordagem de DI e quaisquer convenções de travessia de fronteira.
-->

(preencher conforme a entrevista)

---

## 4. Per-Layer Rules

<!-- INTERVIEW GUIDANCE:
Percorra cada camada da §1, uma por vez. Para cada camada, pergunte:
"O que é permitido nesta camada? O que é proibido?"

Para cada camada, capture:
- O que pertence aqui (lista de itens)
- O que não pertence aqui (lista de itens)
- Violações comuns a vigiar (lista de itens)

Esta seção é crítica: ela dá o detalhe de imposição de que o átomo precisa.
-->

### (Nome da camada 1)

**O que pertence aqui:**
- (preencher conforme a entrevista)

**O que não pertence aqui:**
- (preencher conforme a entrevista)

**Violações comuns:**
- (preencher conforme a entrevista)

### (Nome da camada 2)

**O que pertence aqui:**
- (preencher conforme a entrevista)

**O que não pertence aqui:**
- (preencher conforme a entrevista)

**Violações comuns:**
- (preencher conforme a entrevista)

<!-- INTERVIEW GUIDANCE:
Repita o padrão de subseção para cada camada identificada na §1.
-->

---

## 5. Key Flows

<!-- INTERVIEW GUIDANCE:
Pergunte: "Pode me guiar por 1 a 2 fluxos representativos da sua arquitetura?"

Sugestões de pergunta:
- "Como uma operação de escrita (ex.: criar um recurso) atravessa suas camadas?"
- "Como uma operação de leitura atravessa suas camadas?"
- "Como funciona uma operação entre módulos ou entre fronteiras?"

Para cada fluxo, capture:
- Nome do fluxo (ex.: "Operação de escrita", "Operação de leitura")
- Caminho passo a passo pelas camadas
- Qual camada é responsável pelo quê em cada passo

Registre: fluxos nomeados com a travessia de camadas passo a passo, usando pseudocódigo ou diagramas de fluxo.
-->

### Fluxo 1: (Nome)

```
(preencher o fluxo passo a passo conforme a entrevista)
```

### Fluxo 2: (Nome)

```
(preencher o fluxo passo a passo conforme a entrevista)
```

---

## 6. Validation Checklist

<!-- INTERVIEW GUIDANCE:
Esta seção é OBRIGATÓRIA: o átomo de arquitetura a lê para rodar a verificação pós-geração.
O átomo usa linguagem imperativa de PARE-e-verifique com esta lista. Ela deve conter pelo menos 3 verificações concretas.

Pergunte: "O que a IA deve checar depois de gerar código para garantir que ele segue sua arquitetura?"

Comece com verificações estruturais universais adaptadas às camadas do usuário:
- Cada classe/módulo está na camada correta?
- A direção da dependência segue as regras da §2?
- Os dados que cruzam fronteiras usam os padrões da §3?

Depois pergunte por verificações específicas do estilo:
"Há verificações adicionais específicas do seu estilo de arquitetura?"

Formato: lista NUMERADA com itens rotulados (ex.: "1. POSICIONAMENTO DE CAMADA: ..."). NÃO checkboxes.
O átomo vai PARAR depois de gerar cada componente e percorrer esta lista em sequência.
Mínimo: 3 itens. Mire em 5 a 8 para cobertura abrangente.
-->

PARE depois de gerar cada componente. Verifique TODOS os itens a seguir antes de prosseguir:

1. (preencher conforme a entrevista, ex.: **POSICIONAMENTO DE CAMADA**: cada classe está na camada correta?)
2. (preencher conforme a entrevista, ex.: **DIREÇÃO DE DEPENDÊNCIA**: todas as dependências seguem as regras acima?)
3. (preencher conforme a entrevista, ex.: **DADOS DE FRONTEIRA**: os dados que cruzam camadas usam o formato correto?)

---

## 7. Anti-Patterns

<!-- INTERVIEW GUIDANCE:
Esta seção é OBRIGATÓRIA: o átomo de arquitetura a lê para fazer a varredura ativa de antipadrões.
O átomo varre o código gerado atrás de cada padrão listado aqui. Ela deve conter pelo menos 3 antipadrões.

Pergunte: "Quais são os erros arquiteturais mais comuns no seu estilo que a IA deve vigiar?"

Comece com antipadrões universais adaptados ao estilo do usuário:
- Lógica na camada errada
- Dependências fluindo na direção errada
- Violações de fronteira (tipos vazando entre camadas)
- Classes deus atravessando várias camadas

Depois pergunte por antipadrões específicos do estilo:
"Há padrões específicos de [hexagonal / monolito modular / seu estilo] que devam ser sinalizados?"

Para CADA antipadrão, pergunte: "Quando a IA achar este padrão, o que ela deve fazer para corrigir?"
Isso é crítico: o átomo precisa do sintoma (o que detectar) e da correção (o que fazer a respeito).

Formato: lista de checkboxes com nome do padrão, sintoma e ação de correção.
Mínimo: 3 antipadrões. Mire em 5 a 8 para cobertura abrangente.
-->

Depois de verificar o checklist acima, varra a saída atrás destes antipadrões. Se achar, corrija antes de apresentar.

- [ ] **(Nome do padrão)**: (sintoma) → (ação de correção)
- [ ] **(Nome do padrão)**: (sintoma) → (ação de correção)
- [ ] **(Nome do padrão)**: (sintoma) → (ação de correção)

---

## 8. Ambiguity Signals

<!-- INTERVIEW GUIDANCE:
Esta seção é opcional, mas recomendada. Ela ajuda a IA a saber quando perguntar em vez de escolher em silêncio.

Pergunte: "Há decisões arquiteturais no seu estilo em que existem várias abordagens válidas?
Por exemplo, um componente que poderia razoavelmente morar em duas camadas diferentes, ou um fluxo
que poderia ser implementado com chamadas diretas ou com eventos?"

Comece com ambiguidades arquiteturais universais:
- Um componente poderia pertencer à camada A ou à camada B: o que determina a resposta?
- Uma operação entre fronteiras poderia usar chamadas síncronas ou eventos: quando usar qual?
- Estruturas de dados poderiam ser compartilhadas entre camadas ou duplicadas: qual a preferência do time?

Depois pergunte por ambiguidades específicas do estilo:
"Em [hexagonal / monolito modular / seu estilo], quais são as zonas cinzentas em que engenheiros discordam?"

Formato: lista de itens descrevendo o cenário ambíguo e o que o torna uma decisão de julgamento.
Quando a IA encontrar um destes durante a geração, deve apresentar opções em vez de escolher em silêncio.
-->

Estas verificações costumam ter vários resultados válidos. Quando encontrar uma, apresente opções em vez de escolher em silêncio.

- (preencher conforme a entrevista, ex.: um componente que poderia morar em qualquer uma de duas camadas)

---

## New Sections

<!-- INTERVIEW GUIDANCE:
No fim da entrevista, pergunte:
"Há seções específicas do projeto que você gostaria de acrescentar? Adições comuns:
- Convenções de nomes (nomes de arquivo, padrões de nome de classe)
- Regras específicas de framework (ex.: estrutura de módulos do NestJS, convenções do Spring)
- Padrões de teste (como os testes se alinham às camadas arquiteturais)
- Padrões de tratamento de erro (como os erros se propagam entre camadas)
- Padrões de evento (nome de evento, estrutura do payload, quando usar eventos)"

Se o usuário quiser acrescentar seções, numere-as a partir de 9.
-->

---

## Rodapé

<!-- INTERVIEW GUIDANCE:
Inclua na saída o nome do projeto, a data de geração e o nome do estilo.
Exemplo:

---
*Gerado para [NOME DO PROJETO] em [DATA]. Estilo: [NOME DO ESTILO].*
*Produzido pela skill lt-architecture-refiner.*
-->
