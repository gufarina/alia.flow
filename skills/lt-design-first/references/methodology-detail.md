# Detalhe da Metodologia Design-First

Referência expandida para a metodologia de design progressivo em 5 níveis. Use para o guia de notação, padrões de interface e para entender saída boa vs ruim em cada nível.

## Saída Boa vs Ruim por Nível

### Nível 1: Capacidades

**Boa**: delimitada, voltada ao usuário, sem detalhe de implementação:
1. Usuários recebem notificações por e-mail quando o pedido é enviado
2. Usuários podem ver o histórico de notificações na própria conta
3. Entregas que falharam são reenviadas automaticamente

**Ruim**: vaza detalhe de implementação ou expande o escopo:
1. Uma classe NotificationService envia e-mails via SendGrid
2. Uma fila baseada em Redis trata a retentativa com backoff exponencial
3. Usuários podem configurar preferências de notificação (SMS, e-mail, push)
4. Um painel de analytics acompanha as taxas de entrega

A versão ruim nomeia tecnologia (Nível 2+), descreve mecanismos internos (Nível 3+) e adiciona features não pedidas (expansão de escopo).

### Nível 2: Componentes

**Bom**: blocos de construção nomeados com responsabilidades únicas:
- **NotificationHandler**: recebe pedidos de notificação, valida o payload, enfileira para entrega
- **EmailDeliveryWorker**: processa as notificações enfileiradas, envia pelo provedor configurado
- **DeliveryTracker**: registra o status de entrega, expõe o histórico para consultas do usuário

**Ruim**: inclui padrões de interação ou implementação:
- **NotificationHandler**: recebe pedidos, valida o payload, *chama EmailDeliveryWorker.send()*, *grava o resultado no banco do DeliveryTracker*

A versão ruim descreve como os componentes conversam (Nível 3) e como armazenam dados (Nível 5).

### Nível 3: Interações

**Boa**: o que passa entre os componentes, não como:
1. Controller → NotificationHandler: `NotificationRequest` (destinatário, template, variáveis)
2. NotificationHandler → Queue: `DeliveryJob` (provedor, destinatário, conteúdo renderizado)
3. Queue → EmailDeliveryWorker: `DeliveryJob`
4. EmailDeliveryWorker → DeliveryTracker: `DeliveryResult` (status, timestamp, erro se falhou)

**Ruim**: inclui assinaturas de método ou implementação:
1. Controller chama `handler.processNotification(req: NotificationRequest): Promise<void>`
2. Handler chama `queue.add('email', job, { attempts: 3, backoff: { type: 'exponential' } })`

A versão ruim define assinaturas de função (Nível 4) e detalhe de configuração (Nível 5).

### Nível 4: Contratos

**Bons**: interfaces tipadas, sem corpos de função:
```typescript
interface NotificationPayload {
  recipient: string;
  template: string;
  variables: Record<string, string>;
}

interface DeliveryResult {
  status: 'sent' | 'failed' | 'pending';
  timestamp: Date;
  error?: string;
}

interface EmailProvider {
  send(payload: NotificationPayload): Promise<DeliveryResult>;
}
```

**Ruins**: incluem lógica de implementação:
```typescript
interface EmailProvider {
  send(payload: NotificationPayload): Promise<DeliveryResult>;
}

// Implementação
class SendGridProvider implements EmailProvider {
  async send(payload: NotificationPayload): Promise<DeliveryResult> {
    const response = await sendgrid.send({ to: payload.recipient, ... });
    return { status: 'sent', timestamp: new Date() };
  }
}
```

A versão ruim inclui o corpo da classe, que pertence ao Nível 5.

## Notação de Diagrama de Sequência

Para as interações do Nível 3, use ASCII ou Mermaid. Ambos são aceitáveis; escolha o mais claro para o design específico.

**Notação ASCII**:
```
Controller  →  Handler  →  Queue  →  Worker  →  Tracker
   |              |           |          |          |
   |--request---->|           |          |          |
   |              |--job----->|          |          |
   |              |           |--job---->|          |
   |              |           |          |--result->|
```

**Notação Mermaid**:
```mermaid
sequenceDiagram
    Controller->>Handler: NotificationRequest
    Handler->>Queue: DeliveryJob
    Queue->>Worker: DeliveryJob
    Worker->>Tracker: DeliveryResult
```

Rotule cada seta com o dado que passa, não com o nome do método nem detalhe de implementação. Foque no *que* se move entre os componentes.

## Padrões de Definição de Interface

No Nível 4, os contratos devem ser:

- **Mínimos**: só as interfaces necessárias para formalizar as interações acordadas. Sem tipos utilitários, sem interfaces auxiliares.
- **Autodocumentados**: nomes de tipos e de métodos tornam o propósito óbvio sem comentários.
- **Alinhados ao Nível 3**: toda interação do Nível 3 tem a interface ou tipo correspondente. Nenhuma interação nova aparece no Nível 4.
- **Apropriados à linguagem**: use as convenções da linguagem do projeto. Interfaces TypeScript para projetos TS, protocolos/ABCs para Python, interfaces Go para Go.
