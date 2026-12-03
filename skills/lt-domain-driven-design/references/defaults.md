# Domain-Driven Design: Princípios Padrão

Padrões embutidos de padrões táticos de DDD. Guardrails opinativos, sobrescrevíveis pela Resolução de Configuração do SKILL.md.

## 1. Regras de Desenho de Agregados

### Fronteira de Consistência

Agregado = objetos que **precisam** estar imediatamente consistentes após cada transação. Não são "coisas relacionadas". Especificamente: objetos cujo estado combinado deve satisfazer uma invariante verificada de forma atômica.

Pergunte: *"Se a entidade mudar, o que mais PRECISA estar válido no mesmo instante?"* Só isso pertence ao mesmo agregado.

### Heurística de Dimensionamento

Comece pelo **menor agregado possível**: entidade raiz + objetos de valor. Adicione entidades internas só quando uma invariante transacional forçar. Está em dúvida se algo pertence? Quase certamente não pertence.

**Antipadrão: Agregado Deus**: muitas entidades internas, carga lenta, alta contenção → decomponha. Mantenha só o que compartilha uma invariante transacional.

### Referência por Identidade

Agregados referenciam outros agregados apenas por ID, nunca por referência direta ao objeto.

```
class Order
  customerId: CustomerId      // referência por ID, não o objeto Customer
```

### Regra de Uma Transação

Uma única operação de negócio modifica no máximo um agregado por transação. Precisa atualizar dois agregados de forma atômica? A fronteira está errada (una-os) ou aceite consistência eventual via eventos de domínio.

**Antipadrão: Transação entre Agregados**: atualizar dois agregados numa transação → use evento de domínio + consistência eventual.

### Posse da Invariante

Toda regra de negócio pertence a exatamente um agregado. A regra abrange dois agregados?
1. A fronteira está errada: deveria ser um só agregado.
2. Um agregado é dono da regra ao receber o estado do outro como valor (não como referência).
3. A regra é uma preocupação de consistência eventual: imponha via eventos de domínio + ações compensatórias.

### Exemplo de Código: Agregado Order

```
class Order                                   // Raiz do Agregado
  id: OrderId
  customerId: CustomerId                      // referência por ID
  status: OrderStatus
  lineItems: List<LineItem>                   // interno: compartilha a invariante transacional

  static create(customerId, items):
    guard items is not empty
    order = new Order(OrderId.generate(), customerId, DRAFT, [])
    for each item in items:
      order.addLineItem(item.productId, item.quantity, item.unitPrice)
    return order

  addLineItem(productId, quantity, unitPrice):
    guard status is DRAFT
    guard quantity > 0
    lineItems.add(new LineItem(LineItemId.generate(), productId, quantity, unitPrice))

  confirm():
    guard lineItems is not empty
    guard status is DRAFT
    status = CONFIRMED
    raise OrderConfirmed(id, customerId, total(), now())

  total(): Money
    return lineItems.sum(item => item.subtotal())
```

---

## 2. Padrões de Entidade

A entidade tem identidade persistente que sobrevive a mudanças de estado. Duas entidades são iguais se e somente se têm a mesma identidade, independentemente dos valores dos atributos.

### Entidades Ricas em Comportamento

Entidades encapsulam regras de negócio como métodos. Protegem transições de estado, levantam eventos, impõem invariantes.

**Antipadrão: Modelo de Domínio Anêmico**: a entidade é só um recipiente de dados com getter/setter; toda a lógica nos serviços → mova as regras de negócio para dentro da entidade.

```
class Account
  balance: Money
  status: AccountStatus

  withdraw(amount):
    guard status is ACTIVE
    guard balance >= amount
    balance = balance.subtract(amount)
    raise FundsWithdrawn(id, amount, balance)
```

---

## 3. Padrões de Objeto de Valor

Objetos de valor: sem identidade, definidos pelos atributos, imutáveis, autovalidantes na construção. As operações devolvem novas instâncias.

### Autovalidação

O construtor teve sucesso? O valor é válido. Estados inválidos tornam-se irrepresentáveis.

```
class Email
  address: String

  constructor(raw):
    guard raw matches email pattern
    address = lowercase(trim(raw))
```

### Catálogo Comum de Objetos de Valor

Envolva primitivos que carregam significado de domínio, exigem validação ou previnem bugs de confusão de tipo. Não envolva valores de baixa significância (tamanhos de paginação, contagens de retentativa).

| Conceito | Em vez de | Por quê |
|---------|-----------|-----|
| **Money** | number/decimal | Carrega a moeda, previne aritmética com moedas misturadas |
| **Email** | string | Autovalida o formato, normaliza a caixa |
| **Address** | várias strings | Agrupa campos relacionados, valida completude |
| **DateRange** | duas datas | Impõe início < fim, oferece lógica de sobreposição |
| **Quantity** | inteiro | Impõe não negativo, oferece aritmética |
| **ID tipado** (OrderId, CustomerId) | string/UUID | Previne passar o tipo de ID errado |
| **Status** | string/enum | Encapsula as transições válidas |

**Antipadrão: Obsessão por Primitivos**: string crua para e-mail, number para dinheiro, UUID para ID → envolva em objeto de valor.

**Antipadrão: Entidade/Objeto de Valor Mal Identificado**: aplique o teste de identidade: *"O negócio rastreia instâncias individuais ao longo do tempo?"* Mesmos atributos = mesma coisa? Objeto de valor. Ciclo de vida diferente por instância? Entidade.

---

## 4. Regras de Serviço de Domínio

Serviço de domínio: lógica de negócio sem estado que **abrange várias entidades/objetos de valor** e não tem casa natural em nenhum deles.

### Quando Usar vs NÃO Usar

| Use Serviço de Domínio | NÃO Use: em vez disso |
|---|---|
| A lógica opera sobre dados de vários agregados | Lógica de uma só entidade → método da entidade |
| Computação de negócio pura, sem I/O | Orquestração/fluxo de trabalho → serviço de aplicação |
| Nenhuma entidade "é dona" da computação | Operações de I/O → infraestrutura |

### Domínio Puro: Sem I/O

O serviço de domínio faz computação pura. O serviço de aplicação busca os dados e os passa ao serviço de domínio.

```
// Serviço de Domínio: computação pura
class PricingService
  calculatePrice(product, customerTier, discountRules): Money
    basePrice = product.basePrice()
    tierDiscount = customerTier.discountPercentage()
    price = basePrice.multiply(1 - tierDiscount.value)
    for each rule in discountRules:
      if rule.appliesTo(product): price = rule.apply(price)
    guard price.isPositive()
    return price
```

**Antipadrão: Lógica de Domínio Vazando**: regra de negócio no controller ou no serviço de aplicação → extraia para objeto de domínio ou serviço de domínio.

---

## 5. Padrões de Evento de Domínio

Eventos de domínio: no passado, descrevem o que já aconteceu. Fatos, não comandos.

### Payload

O evento carrega o ID do agregado, os valores relevantes que descrevem a mudança e o timestamp. Não ponha o estado inteiro do agregado: inclua só o que os consumidores precisam.

### Quando Levantar

- Coordenação entre agregados (OrderConfirmed → reservar estoque)
- Preocupações de notificação (PaymentReceived → e-mail de confirmação)
- Trilha de auditoria para mudanças de estado significativas
- Consistência eventual entre agregados

Não levante eventos para mudanças internas triviais a que nada reage.

### Não é Event Sourcing

Padrão: eventos de domínio para comunicação e coordenação, não como mecanismo de persistência. Agregados são persistidos por repositories. Event sourcing é uma escolha arquitetural separada: não as confunda.

```
class Order
  domainEvents: List<DomainEvent>

  confirm():
    guard status is DRAFT
    guard lineItems is not empty
    status = CONFIRMED
    domainEvents.add(new OrderConfirmed(id, customerId, total(), now()))

  pullDomainEvents(): List<DomainEvent>
    events = copy(domainEvents)
    domainEvents.clear()
    return events
```

---

## 6. Padrões de Repository

### Regras Centrais

- **Um por raiz de agregado**, não por entidades internas/objetos de valor
- **Semântica de coleção**: a interface parece uma coleção em memória, não consultas SQL
- **Interface no domínio, implementação na infraestrutura**
- **Devolve agregados totalmente constituídos**: nunca objetos parciais, DTOs ou linhas cruas do banco

### O Que NÃO Pertence

Consultas complexas de relatório, operações em lote, busca com filtros complexos → use Provider (fluxo de consulta). O trabalho do Repository é persistir e reconstituir agregados para operações de comando.

```
// Repository: fluxo de comando, objetos de domínio
interface OrderRepository
  save(order: Order): void
  findById(id: OrderId): Order or null
  remove(order: Order): void

// Provider: fluxo de consulta, DAOs
class OrderProvider
  findOrderSummaries(customerId, page, size): List<OrderSummaryDAO>
```

---

## 7. Padrões de Criação de Objetos

A criação complexa de agregado deve encapsular validação e montagem. Existem várias abordagens válidas: a escolha do padrão de criação (método factory, factory independente, builder) depende da complexidade de montagem e das convenções do time. Veja os Sinais de Ambiguidade do SKILL.md.

### Método Factory Estático (Mais Comum)

```
class Order
  static create(customerId, items):
    guard items is not empty
    order = new Order(OrderId.generate(), customerId, DRAFT, [])
    for each item in items:
      order.addLineItem(item.productId, item.quantity, item.unitPrice)
    return order
```

### Reconstituição

As implementações de repository reconstroem agregados a partir de dados armazenados, contornando a validação de tempo de criação (os dados já eram válidos quando foram persistidos pela primeira vez).

```
class Order
  static reconstitute(id, customerId, status, lineItems, createdAt): Order
    return new Order(id, customerId, status, lineItems, createdAt)
```

---

## 8. Guia de Decomposição

### Sinais de Alerta

1. **Entidades internas demais** (>3-5): questione se todas compartilham a invariante transacional.
2. **Várias invariantes não relacionadas**: regras que nunca referenciam as entidades umas das outras.
3. **Métodos tocam só um subconjunto**: os métodos da raiz só operam algumas entidades internas.
4. **Carga lenta / Alta contenção**: fronteira grossa demais.

### Passos

1. Liste todas as invariantes que a raiz impõe.
2. Agrupe as entidades por participação nas invariantes.
3. Identifique grupos independentes: candidatos à extração.
4. Extraia para um novo agregado, trocando a referência por ID.
5. Adicione eventos de domínio para a coordenação entre agregados.
6. Verifique que cada agregado pode ser carregado/salvo de forma independente.

### Exemplo

```
// Antes: Course gerencia matrícula + notas
class Course
  enrollments: List<Enrollment>    // invariante: contagem <= maxEnrollment
  gradebook: Gradebook             // preocupação separada: nunca toca a matrícula

// Depois: agregados separados
class Course                        // Agregado de matrícula
  enrollments: List<Enrollment>
  enroll(studentId):
    guard enrollments.count < maxEnrollment
    raise StudentEnrolled(id, studentId)

class CourseGradebook               // Agregado de notas
  courseId: CourseId                 // referência por ID
  assignments: List<Assignment>
  grades: List<Grade>
```

---

*Os padrões sintetizam Domain-Driven Design de Evans, Implementing Domain-Driven Design de Vernon e heurísticas práticas de desenho de agregados.*
