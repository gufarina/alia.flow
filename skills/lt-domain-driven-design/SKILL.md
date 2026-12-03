---
name: lt-domain-driven-design
description: "Aplica padrões táticos de DDD ao trabalhar com código de domínio e valida modelos de domínio propostos antes da aprovação (modo design). Impõe desenho de agregados, objetos de valor no lugar de primitivos, regras de identidade de entidade e fronteiras de bounded context. Use depois do brief da Task e antes do Specialist criar ou alterar modelos de domínio, agregados ou a camada de domínio num Client com codePath."
trigger: "domínio, agregado, objeto de valor, entidade, bounded context, DDD, modelo de domínio, desenhar agregado, camada de domínio"
provenance: "techygarg/lattice@MIT (Rahul Garg), importado 2026-12-02 TASK-1221"
layer: atom
---
# Domain-Driven Design

## Resolução de Configuração

A skill suporta princípios personalizados por projeto. Resolução:

1. Procure `clients/<id>/squad/knowledge/lattice/config.yaml` na raiz do repositório.
2. Se encontrado, verifique `paths.ddd_principles` em busca de um caminho de documento personalizado.
3. Se existir um documento personalizado nesse caminho, leia-o e verifique no frontmatter YAML o campo `mode`:
   - **`mode: override`**: o documento personalizado tem precedência total.
     Use-o no lugar do padrão embutido. Ele precisa ser abrangente: é a única referência.
   - **`mode: overlay`** (ou sem mode): leia primeiro `./references/defaults.md` embutido e depois aplique
     o documento personalizado por cima. Uma seção personalizada substitui a seção padrão
     correspondente (casada pelo título); seções novas entram depois dos padrões.
4. Se um caminho personalizado estiver configurado mas não existir documento nele → diga ao usuário qual caminho configurado está faltando e depois leia `./references/defaults.md`.
5. Se não houver arquivo de configuração ou chave `paths.ddd_principles` → leia `./references/defaults.md`.
6. **Adaptação de linguagem**: se `paths.language_idioms` estiver definido na configuração e o documento existir, leia a seção **"Type System & Object Model"** dele e adapte os padrões de implementação de entidade, objeto de valor e agregado às construções da linguagem (por exemplo, struct vs classe, trait vs interface, data class vs record). Os idiomas da linguagem têm precedência sobre os padrões em pseudocódigo.

## Checklist de Autovalidação

**PARE depois de gerar cada componente.** Verifique TODAS as checagens antes de continuar. Se alguma falhar, corrija antes de apresentar. Se uma checagem for decisão de julgamento com várias abordagens válidas (veja Sinais de Ambiguidade), sinalize: apresente opções e raciocínio em vez de escolher em silêncio; se `lt-collaborative-judgment` estiver carregada, use o formato de apresentação dela.

1. **ENTIDADE VS OBJETO DE VALOR**: Para cada objeto de domínio, o negócio rastreia instâncias individuais ao longo do tempo? Sim → entidade com identidade. Não → objeto de valor, imutável e autovalidante.
2. **FRONTEIRA DO AGREGADO**: Uma invariante transacional exige este objeto dentro do agregado? Se não → referencie-o a partir de um agregado separado por ID.
3. **COMPORTAMENTO RICO**: A entidade tem métodos que impõem regras de negócio, protegem transições de estado, levantam eventos? Se a entidade é só um recipiente de dados → mova a lógica dos serviços para dentro dela.
4. **COBERTURA DE OBJETOS DE VALOR**: Procure primitivos que deveriam ser objetos de valor: e-mails como string, valores como number, UUIDs crus como identificadores → envolva-os num objeto de valor validante.
5. **COESÃO DO AGREGADO**: Liste as regras de negócio que a raiz impõe. Toda entidade interna participa de pelo menos uma invariante? Se não → ela pertence a um agregado próprio.
6. **EVENTOS DE DOMÍNIO**: Um evento de domínio deveria ser levantado: uma transição de estado a que outro agregado reage, uma mudança que dispara notificação, uma exigência de auditoria/conformidade? Não levante eventos para mudanças internas a que nada reage.
7. **SERVIÇO DE DOMÍNIO**: Uma lógica sem estado que abrange várias entidades pertence a um serviço de domínio em vez de a um serviço de aplicação? Mantenha I/O e chamadas de infraestrutura fora dele.
8. **FACTORY**: A criação complexa de agregado está encapsulada atrás de um método factory (`Order.create(...)`) ou de uma classe factory independente? A criação inicial e a reconstituição a partir da persistência são tratadas separadamente?

Todas as checagens passaram → declare "Passa em lt-domain-driven-design. [próximo passo]."

## Varredura Ativa de Antipadrões

Depois de verificar o checklist acima, varra a saída em busca destes antipadrões específicos. Se encontrar algum, corrija antes de apresentar.

- [ ] **Modelo de Domínio Anêmico**: a entidade é um recipiente de getters/setters; toda a lógica vive em serviços → mova as regras de negócio para entidades e objetos de valor
- [ ] **Obsessão por Primitivos**: string crua para e-mail, number para dinheiro, UUID para ID → envolva em um objeto de valor validante com comportamento
- [ ] **Agregado Deus**: o agregado tem muitas entidades, carrega devagar, alta contenção → decomponha; mantenha só o que compartilha uma invariante transacional
- [ ] **Transação entre Agregados**: o serviço atualiza dois agregados numa só transação → use eventos de domínio e consistência eventual
- [ ] **Lógica de Domínio Vazando**: regra de negócio num controller, serviço de aplicação ou infraestrutura → extraia para um objeto de domínio ou serviço de domínio
- [ ] **Entidade/Objeto de Valor Mal Identificado**: entidade sem ciclo de vida, ou objeto de valor com identidade rastreada → aplique o teste de identidade

## Sinais de Ambiguidade

Estas checagens costumam ter vários resultados válidos. Ao encontrar uma, apresente as opções em vez de escolher em silêncio. Se `lt-collaborative-judgment` estiver carregada, use o formato de apresentação dela.

- **Tamanho da Fronteira do Agregado**: agregado pequeno (mais eventos, consistência eventual) vs agregado grande (transação simples, consistência imediata). Nenhum é inerentemente correto: depende dos padrões de contenção e do escopo da invariante.
- **Entidade vs Objeto de Valor**: alguns conceitos (como `Address` ou `Money`) podem ou não precisar de identidade conforme a complexidade do domínio. Aplique o teste de identidade, mas reconheça quando for caso limítrofe.
- **Serviço de Domínio vs Método de Entidade**: uma lógica que abrange várias entidades pode viver num serviço de domínio ou ser um método da entidade principal. A escolha depende de qual entidade "é dona" da invariante.
- **Padrão de Criação de Objetos**: método factory na raiz do agregado, classe factory independente, padrão builder ou construtor simples: depende da complexidade de montagem e da convenção do time. Não prescreva um padrão; pergunte qual abordagem o time prefere.

## Declaração de Escopo

Esta skill opera dentro de um único repositório e um único bounded context (por exemplo, uma API: Order, User, Pricing). Cobre apenas padrões táticos de DDD, não DDD estratégico (sem mapas de contexto, sem topologia de microsserviços, sem integração entre bounded contexts).

Se uma tarefa parecer abranger vários bounded contexts (por exemplo, uma feature de Order chamando lógica de Shipping), sinalize antes de prosseguir: "Esta tarefa toca [Contexto A] e [Contexto B]. A integração entre contextos é DDD estratégico, fora do escopo desta skill. Prefere limitar a um contexto, ou seguir ciente de que a coordenação entre contextos é sua responsabilidade?"

## Modo Design

Quando acionada durante o design, sem código sendo escrito e com uma molécula de planejamento validando um modelo de domínio proposto, aplique as mesmas checagens como validação prospectiva:

1. Tome o artefato proposto (lista de agregados, classificação entidade/objeto de valor, conjunto de eventos ou tipos de contrato) como a unidade de validação.
2. Rode o **Checklist de Autovalidação** e a **Varredura Ativa de Antipadrões** contra ele, antes de o modelo ser apresentado para aprovação do usuário.
3. Relate as violações como achados concretos sobre o modelo ("Order agrega estado de precificação e de atendimento: divida por invariante transacional"), não como conselho genérico. Resolva-as pelo design.
4. **PARE:** não pule a avaliação porque ainda não existe código: o modelo proposto é o que está sendo validado.

Veja `./references/defaults.md` para regras de desenho de agregados, padrões de entidade/objeto de valor/serviço de domínio/evento de domínio/repository/criação com exemplos de código, avisos de antipadrão no texto e um guia de decomposição.

## Na Alia

- **Passo do protocolo** (`engine/orchestration.md`): entra na DELEGA, quando o Specialist `{client}-{papel}` vai criar ou alterar modelo de domínio, e no modo design antes do Quality Gate. Escopo é um bounded context por vez; se a Task cruzar contextos, a Alia coordenando decide o recorte antes de delegar.
- **Quem usa**: o Specialist técnico (arquiteto, dev) em Client com `codePath` em `clients/<id>/client.md`.
- **Onde grava**: configuração em `clients/<id>/squad/knowledge/lattice/config.yaml` (`paths.ddd_principles`); decisões de modelagem em `clients/<id>/squad/knowledge/lattice/`.
