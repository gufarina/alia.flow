# Architecture Compass: Guia de entrevista

Este guia rege o Passo 3 da molécula `lt-architecture-compass`. Ele contém o framework de perguntas em quatro atos, como selecionar e adaptar perguntas a partir dos achados da varredura, como interpretar as respostas como insumos arquiteturais, os princípios de conversa e as bandeiras vermelhas a observar.

---

## O arco de quatro atos

A entrevista não é um questionário. É uma conversa com um arco narrativo. Cada ato tem um propósito distinto. A ordem importa: não reordene.

```
Ato 1 - Plataforma em chamas   Por que agora? Qual é a dor imediata?
Ato 2 - Histórico              Como vocês chegaram aqui? O que foi tentado?
Ato 3 - Visão                  O que vocês querem ser capazes de fazer?
Ato 4 - Guardas                O que não pode mudar? O que deve ser protegido?
```

**Os Atos 1 e 2 são sempre perguntados.** Estabelecem por que esta sessão existe e o que já falhou.  
**O Ato 3 é sempre perguntado.** É o ato mais importante: as respostas são insumos arquiteturais, não contexto leve.  
**O Ato 4 é seletivo**: pergunte apenas o que a varredura ainda não revelou.

**Total de perguntas na prática: 5 a 7.** Pule qualquer pergunta que a varredura já respondeu. Uma entrevista afiada de 5 perguntas rende mais que um formulário completo de 10.

---

## Ato 1: Plataforma em chamas

**Propósito:** entender por que o time está agindo agora. O que mudou ou o que finalmente quebrou?

**Banco de perguntas (escolha 1 a 2 conforme os achados da varredura):**

- "O que finalmente fez vocês decidirem agir nisso? O que mudou ou o que quebrou?"
- "Qual é a maior dor isolada que a arquitetura atual causa ao seu time toda semana?"
- "Se você pudesse consertar uma coisa estrutural neste código amanhã, qual seria?"

**Quando pular:** se o time já descreveu a dor ao acionar a molécula (ex.: "a nossa camada de serviços é uma bagunça e não conseguimos entregar sem quebrar coisas"), você já tem o Ato 1. Reconheça isso em vez de perguntar de novo.

**O que ouvir:**
- Dor de entrega ("não conseguimos entregar sem quebrar coisas") → isolamento de dependência é a prioridade
- Dor de onboarding ("devs novos levam 6 semanas para ficar produtivos") → camadas claras e dono de módulo importam mais
- Dor de manutenção ("toda mudança toca 8 arquivos") → acoplamento alto, precisa de identificação de seams
- Dor de coordenação do time ("a gente pisa no pé um do outro") → bounded contexts, fronteiras de propriedade

---

## Ato 2: Histórico

**Propósito:** entender como o código chegou aqui e o que já foi tentado. Tentativas anteriores são o sinal de risco mais importante.

**Banco de perguntas (escolha 1 a 2 conforme os achados da varredura):**

- "O time já tentou melhorar esta arquitetura antes? O que aconteceu?"
- "Que partes do código o time entende bem, e quais são tratadas como caixa-preta?"
- "Há áreas em que ninguém quer mexer, e vocês sabem por quê?"

**Quando pular:** se o código é relativamente novo (a varredura mostrou estrutura e nomenclatura consistentes), o histórico é menos relevante. Foque nos outros atos.

**O que ouvir:**
- "Tentamos isto há 18 meses e paramos" → existe um bloqueio específico. Pergunte o que parou. Esse bloqueio também vai parar esta tentativa, a menos que a direção recomendada o trate explicitamente.
- "Ninguém mexe no módulo de pagamentos" → ou é alto risco ou é pouca compreensão. Sinalize como zona de alto risco no documento de insights.
- "Temos muito código legado de um time anterior" → provavelmente existe um seam temporal. A varredura deveria tê-lo achado.

**Bandeira vermelha:** se o time menciona uma tentativa anterior que falhou mas não sabe dizer o que a interrompeu, é sinal de que a mesma coisa vai acontecer de novo. Sonde com delicadeza: "Foi complexidade técnica, restrição de tempo, mudança de time ou outra coisa?"

---

## Ato 3: Visão

**Propósito:** entender como é o sucesso. Este é o ato mais importante. As respostas aqui são insumos arquiteturais: moldam diretamente a direção recomendada.

**Banco de perguntas (escolha 1 a 2):**

- "O que vocês seriam capazes de fazer depois deste trabalho que não conseguem hoje?"
- "Como é o sucesso daqui a seis meses? O que o time comemoraria?"
- "Há um estilo de arquitetura específico em mente, ou devo recomendar com base no código e nos seus objetivos?"

**Nunca pule o Ato 3.** Uma direção recomendada proposta sem entender a visão do time será tecnicamente sólida e praticamente errada.

**Tabela de interpretação de respostas: a parte mais crítica deste guia:**

| O que o time diz | O que significa arquiteturalmente |
|---|---|
| "Queremos integrar devs novos em 2 semanas, não em 6" | Camadas explícitas e nomeadas. Dono de módulo claro. Nomenclatura consistente que revela a intenção. Nenhum conhecimento implícito necessário para navegar no código. |
| "Queremos que os times trabalhem de forma independente sem pisar uns nos outros" | Bounded contexts com seams de propriedade claros. Deploy separado por contexto, se possível. Contratos explícitos nas fronteiras de contexto. |
| "Queremos parar de entregar bugs quando mexemos em código não relacionado" | Inversão de dependência estrita. A infraestrutura depende do domínio, nunca o contrário. Módulos isolados com interfaces estreitas. |
| "Queremos adicionar features novas sem regressão completa" | Fronteiras testáveis. Padrão ports and adapters. Lógica de domínio sem efeitos colaterais. |
| "Queremos que o código seja mais fácil de raciocinar" | Reduzir acoplamento. Uma responsabilidade por módulo. Direção de dependência que casa com o modelo mental (de cima para baixo, não emaranhada). |
| "Queremos andar mais rápido" | Reduzir o acoplamento primeiro: acoplamento alto é o principal matador de velocidade. Depois fronteiras de camada claras para que o trabalho avance em paralelo. |
| "Queremos poder apagar código antigo com segurança" | Interfaces de módulo explícitas. Nada dependendo de internals. Propriedade clara, para que o raio de impacto seja conhecido antes da remoção. |
| "Queremos uma base limpa antes da próxima grande iniciativa" | Melhoria mínima viável de arquitetura: estrutura suficiente para construir com confiança, não uma reescrita completa. |

**Importante:** a direção recomendada no Passo 5 deve responder visivelmente ao que foi dito no Ato 3. Se o time disse "queremos integrar devs novos mais rápido", a direção recomendada deve declarar explicitamente como a estrutura proposta atende a isso. Propostas de arquitetura genéricas que ignoram a visão declarada não serão adotadas.

---

## Ato 4: Guardas

**Propósito:** entender o que não pode mudar. Perguntado por último: não porque importa menos, mas porque perguntar sobre restrições cedo demais faz os times se autolimitarem antes de articularem a visão.

**Banco de perguntas (escolha 1 a 2, só se não respondidas pela varredura):**

- "Há módulos ou áreas que são intencionalmente intocáveis para este trabalho?"
- "Há contratos implícitos com sistemas externos que não são visíveis no código: acordos verbais com outros times, bancos compartilhados, integrações não documentadas?"
- "O sistema deve permanecer totalmente implantável durante todo este trabalho, ou pode ficar num estado de transição?"

**Quando pular:** se a varredura achou pontos de integração externa claros e a estrutura de diretórios mostra propriedade óbvia, as perguntas do Ato 4 podem ser redundantes. Pule-as e confirme as premissas na apresentação do estado atual.

**O que ouvir:**
- "O módulo de pagamentos é intocável neste trimestre" → marque explicitamente na Gap Assessment como adiado, com o motivo.
- "Temos um acordo verbal com o Time X de que não vamos mudar a API de usuário" → contrato oculto: deve ser capturado no documento de insights como restrição.
- "Não podemos derrubar o sistema" → a abordagem strangler fig é necessária para qualquer mudança estrutural. Reescrita camada por camada não é opção.

---

## Princípios de conversa

**1. Chegue com opiniões, não com um formulário em branco.**
A varredura dá à IA uma hipótese antes de a entrevista começar. As perguntas devem soar como "achei X na varredura e quero entender se isso está correto", não como "me fale do seu código". Isso constrói confiança e deixa a conversa eficiente.

**2. Referencie a varredura nas perguntas.**
"Reparei que o seu diretório `services/` contém tanto lógica de negócio quanto chamadas de banco: isso é drift ou intencional?" é uma pergunta melhor do que "como a sua arquitetura é estruturada?" O time se sente ouvido em vez de interrogado.

**3. Ouça a dor real por trás da dor declarada.**
"Não conseguimos entregar sem quebrar coisas" muitas vezes significa "não temos seams: tudo depende de tudo". "Andamos devagar" muitas vezes significa "não entendemos o nosso próprio código bem o bastante para refatorar com confiança". Ouça a causa raiz estrutural, não só o sintoma.

**4. Não pergunte o que pode ser inferido.**
Se a linguagem e o framework são óbvios pela varredura, não pergunte. Se a estrutura de módulos é clara, não pergunte sobre ela. Reserve cada pergunta para o sinal que o código não consegue fornecer.

**5. Reconheça o que já foi dito.**
Se o time descreveu a dor ao acionar a molécula, referencie isso em vez de perguntar de novo. "Você mencionou que não consegue entregar sem quebrar coisas: pode me contar mais sobre o que costuma quebrar?" é melhor do que fazer uma versão nova da mesma pergunta.

**6. Mantenha os Atos 1 a 3 antes do Ato 4.**
Times a quem se perguntam as restrições primeiro vão se autolimitar. Deixe-os articular a dor e a visão primeiro, depois introduza as guardas. A ordem produz um pensamento melhor e menos restrito.

**7. Sonde respostas vagas uma vez.**
Se uma resposta não mapeia para nenhuma linha da tabela de interpretação (ex.: "está lento", "está bagunçado", "sim"), reformule com uma hipótese informada pela varredura: *"Quando você diz que está lento: quer dizer que o deploy é lento (acoplamento), o desenvolvimento local é lento (complexidade de build) ou entregar features é lento (propriedade pouco clara)?"* Aceite o que o usuário fornecer depois de uma sondagem: não interrogue. Se a resposta continuar vaga depois de uma sondagem, registre a resposta literal e siga adiante.

---

## Bandeiras vermelhas

Estes padrões nas respostas da entrevista sinalizam risco elevado. Registre-os explicitamente no documento de insights.

| Padrão de resposta | Risco | O que fazer |
|---|---|---|
| "Tentamos isto há X meses e não funcionou" | O mesmo bloqueio provavelmente vai se repetir | Pergunte o que parou. Nomeie o bloqueio explicitamente na direção recomendada. |
| "Ninguém entende de verdade aquele módulo" | Alto risco de regressão em qualquer mudança estrutural | Sinalize como zona de baixa compreensão. Recomende testes de caracterização antes de qualquer mudança nessa área. |
| "A gente refatora isso um dia, por ora está bom" | Baixa motivação: o trabalho vai empacar | Garanta que a plataforma em chamas (Ato 1) seja genuinamente dolorosa o bastante para sustentar o esforço. Se não, a sessão pode produzir um documento em que ninguém age. |
| "Só precisamos dar uma limpada" | Subestimação de escopo | Seja específico sobre o que "dar uma limpada" significa estruturalmente. Escopo vago produz direção vaga. |
| "O líder do time é o único que entende esta área" | Risco de bus factor e silo de conhecimento | Anote no documento de insights. Recomende transferência de conhecimento como pré-condição para mudanças estruturais nessa área. |
| "Estamos planejando uma reescrita completa de qualquer jeito" | Iniciativa concorrente: esta sessão pode ser redundante | Esclareça o prazo e o escopo da reescrita. Se for iminente e cobrir o mesmo terreno, esta sessão pode ser mais bem delimitada às fronteiras da reescrita. |
