---
name: lt-skill-review
description: "Auditoria comportamental profunda de uma skill do Lattice: propõe 3 personas de revisão relevantes, roda análise de cenários independente de cada ponto de vista e funde só os achados práticos de alta confiança num relatório de lacunas ordenado por severidade, com correções propostas. A validação estrutural é da lt-skill-validate; esta acha lacunas que aparecem no uso real (cenário sem tratamento, instrução ambígua, falha silenciosa, inconsistência de comportamento). Use depois de escrever ou mudar bastante uma skill da oficina, com o weaver coordenando."
trigger: "revise esta skill, revisão profunda, esta skill funciona, ache lacunas nesta skill, teste de estresse da skill, revise de ângulos diferentes, skill review"
provenance: "techygarg/lattice@MIT (Rahul Garg), importado 2026-12-02 TASK-1221"
layer: dev
---

# Skill Review

## Na Alia

- **Passo:** entra no passo de verificação (passo 4, antes do Quality Gate de `engine/quality-gate.md`) de qualquer Task que escreveu ou mudou uma skill em `clients/alia-flow-lab/skills/`. Quem usa: o Specialist `alia-flow-lab-weaver`; a Alia só coordena e delega.
- **Quando usar a da casa em vez desta:** esta revisão é comportamental e serve a skills (a persona do revisor é quem usa a skill). Para validar conferência de artefato em disco ou entrega de Client, use `validate-artifact`. Para conferência estrutural de convenções de skill, use `lt-skill-validate`.
- **Onde grava:** o relatório vai na resposta ao coordenador; correções aprovadas são aplicadas direto no arquivo da skill. Nada é gravado em `clients/<id>/squad/knowledge/lattice/` por esta skill.

---

**Responsabilidade central:** Achar lacunas comportamentais reais numa skill do Lattice, revisando-a por meio de três personas independentes. Cada persona enxerga a skill com olhos diferentes, se importa com coisas diferentes e pode revelar lacunas diferentes. Os achados combinados devem ser mais práticos e completos do que qualquer revisão isolada.

**Entrada:** Um caminho de skill ou o nome de uma skill.

**Saída:** Um relatório unificado de achados: só as lacunas práticas de alta confiança das três personas, fundidas, deduplicadas, podadas e ordenadas por severidade, com correções propostas.

**Padrão de revisão:** Prefira omitir a especular. Reporte somente achados dos quais você tenha alta confiança de que apareceriam no uso normal, que pertencem à responsabilidade desta skill e que melhorariam materialmente o resultado se corrigidos. Uma revisão válida pode concluir que não restam lacunas práticas materiais.

**Como verificar que esta skill cumpriu o papel:**
- Todo achado reportado está ancorado num cenário realista e ligado a evidência específica na skill
- Zero achados é aceitável se não restarem lacunas práticas de alta confiança
- Toda lacuna tem uma correção proposta específica, não apenas um alerta
- Achados sobrepostos de várias personas são fundidos numa só entrada, com nota de que várias perspectivas concordam
- A concordância de várias personas só eleva a confiança depois que o achado sobrevive ao filtro de praticidade
- O relatório final é ordenado: lacunas críticas primeiro, avisos depois, observações por último, ou diz explicitamente que não foram achadas lacunas práticas materiais
- Depois de aplicadas as correções, uma segunda execução desta skill sobre o mesmo arquivo não mostra lacunas práticas de alta confiança

---

## Passo 1: Ler a skill

Leia o SKILL.md inteiro e todos os arquivos referenciados (defaults.md, template.md, references/). Para cada linha `<!-- include: {name} -->`, leia também `source/shared/{name}.md`: o `tools/install.sh` o coloca naquele ponto.

Forme um entendimento claro de:
- O que a skill diz fazer e quem a usa
- O que ela produz (documentos, relatórios, código, mudanças)
- Quais são suas entradas e em que estados elas podem estar
- Onde ela se situa no pipeline do Lattice (conexões a montante e a jusante)

Se a skill é composta por molecules, consome saída de refiner ou depende de outras skills, leia também os arquivos relevantes a montante e a jusante. Revise contra o uso real em execução, não contra um caso de uso isolado imaginado.

---

## Passo 2: Propor 3 personas de revisão

Com base no que a skill faz e a quem ela serve, proponha 3 personas cujas perspectivas revelariam as lacunas mais úteis.

**Lógica de seleção de personas:**

| Se a skill... | Considere personas como... |
|---|---|
| É uma molecule usada por gente de produto/BA | PM sênior, analista de negócios, desenvolvedor líder que consome a saída |
| É um atom que impõe qualidade de código | Revisor de código, desenvolvedor júnior seguindo as regras, arquiteto checando lacunas estruturais |
| É um refiner que configura padrões | Líder de time definindo padrões, novo membro em onboarding, assistente de IA que consome o documento de padrões |
| É uma skill de ferramenta de dev (forge, validator, sync) | Mantenedor do Lattice, criador de skill de primeira viagem, desenvolvedor experiente novo no Lattice |
| Abrange público de produto + técnico | Uma persona de produto, uma de praticante, uma técnica |

Apresente 3 personas propostas com uma justificativa de uma linha para cada:

*"Para [nome-da-skill], eu revisaria destas três perspectivas:*
*1. [Persona A] porque [por que esta skill importa para ela / o que ela procuraria]*
*2. [Persona B] porque [ângulo diferente que esta persona traz]*
*3. [Persona C] porque [terceiro ângulo, idealmente o consumidor da saída da skill]*

*Quer usar estas, trocar alguma ou acrescentar as suas?"*

Espere o usuário confirmar ou ajustar antes de prosseguir.

**STOP: NÃO avance para o Passo 3 até as personas estarem combinadas.**

---

## Passo 3: Análise por persona (rode as três de forma independente)

Para cada persona, em sequência, habite por completo aquela perspectiva. Esqueça as outras personas enquanto estiver em uma.

### Para cada persona, rode esta análise:

**3a: Geração de cenários**

Gere o menor conjunto de cenários realistas necessário para estressar esta skill (tipicamente 4 a 6; não force todos os tipos de cenário). Considere:
- O caso ideal (tudo como a skill espera)
- Primeiro uso (sem setup existente, sem conhecimento prévio)
- Retomada de trabalho interrompido (parte da saída já existe)
- Entrada mínima (o usuário dá o mínimo possível)
- Entrada máxima / complexa (escopo grande, muitos itens, material bagunçado)
- A entrada "errada" (material na granularidade errada, no formato errado, um conceito mal entendido)
- Recusa do caminho recomendado (o usuário pula uma sugestão e quer seguir de outro jeito)
- Entradas conflitantes (duas fontes que dizem coisas diferentes)

Use apenas os cenários que realmente se aplicam a esta skill. Pule qualquer caso que não se encaixe. Melhor 4 cenários relevantes com achados reais do que 8 cenários forçados com achados especulativos.

Para cada cenário escolhido, siga as instruções da skill ao pé da letra. Trate o silêncio como lacuna somente se TODAS as condições forem verdadeiras:
- O cenário é realista no uso normal
- A decisão pertence a esta skill, e não a outra skill ou etapa do pipeline
- A falta de orientação provavelmente causaria falha real, confusão ou desvio

**STOP: se qualquer uma destas for falsa, não registre um achado.**

**3b: Preocupações específicas da persona**

Use como prompts de atenção, não como cotas de achados. Eles ajudam a notar classes de problemas; não garantem que exista um achado real.

Cada persona se importa com coisas que as outras podem perder:

- **Uma persona praticante ou usuária** pergunta: "Esta skill me diz o que fazer em cada ponto de decisão? Ou estou adivinhando?" Pode revelar: lacunas na orientação de decisão, tratamento de erro ausente, instruções ambíguas.
- **Uma persona de qualidade ou padrões** pergunta: "As regras aqui são verificáveis? Consigo distinguir passa de falha?" Pode revelar: critérios vagos, condições de fronteira ausentes, regras que se contradizem.
- **Uma persona técnica ou arquitetural** pergunta: "Isto compõe corretamente? Fica na própria faixa?" Pode revelar: referências cruzadas ausentes, vazamento de escopo, passagens de bastão quebradas a montante/jusante, lógica de retomada ausente.
- **Uma persona de produto ou de saída** pergunta: "O que isto produz é realmente útil?" Pode revelar: saídas incompletas, ligações ausentes com o próximo passo do pipeline, resultados sem explicação.
- **Uma persona novata** pergunta: "Eu saberia o que fazer sem ler o framework inteiro?" Pode revelar: conhecimento assumido, contexto ausente, jargão sem definição.
- **Uma persona mantenedora** pergunta: "Esta skill vai se desgastar ou quebrar conforme o Lattice cresce?" Pode revelar: listas fixas que vão envelhecer, leituras dinâmicas de inventário ausentes, suposições fortemente acopladas.

**3c: Registrar achados desta persona**

Antes de registrar qualquer achado, rode este filtro:

1. **Evidência**: você consegue apontar a linha, seção ou instrução exata que causa o problema?
2. **Praticidade**: isto provavelmente aconteceria numa sessão real com um usuário real?
3. **Posse**: a skill revisada é de fato responsável por prevenir ou tratar isto?
4. **Materialidade**: corrigir melhoraria materialmente os resultados?
5. **Confiança**: você tem pelo menos 90% de confiança de que é uma lacuna real?

Se qualquer resposta for "não", descarte o achado. Mera possibilidade não basta.

Formato de cada achado:
```
[Persona: {nome}]
Scenario: {qual cenário realista revelou isto}
Evidence: {linha/seção/instrução exata que sustenta a lacuna}
Type: CRITICAL | WARNING | OBSERVATION
Gap: {sobre o que a skill é silenciosa ou o que trata incorretamente, de forma específica}
Fix: {adição ou mudança específica no SKILL.md, exata o bastante para ser escrita}
Confidence: {90%+ e por quê}
```

---

## Passo 4: Fundir e deduplicar

Depois que as três personas terminarem a análise:

1. **Reúna** todos os achados das três personas
2. **Funda** achados que descrevem a mesma lacuna de ângulos diferentes: combine numa só entrada e anote quais personas concordam: `(Found by: Persona A, Persona C)`
3. **Deduplique**: se dois achados tratam do mesmo problema, mantenha o mais específico e anote a sobreposição
4. **Pode** usando este filtro:
   - **Praticidade**: aconteceria no uso normal?
   - **Previsibilidade**: é provável o bastante para se repetir, e não uma cadeia empilhada de eventos improváveis?
   - **Posse**: a skill revisada é de fato responsável?
   - **Materialidade**: corrigir melhoraria materialmente os resultados?
   - Mera possibilidade é insuficiente: descarte achados puramente teóricos
5. **Reavalie a confiança**: a concordância de várias personas eleva a confiança só depois da poda; concordância sozinha não torna um achado real
6. **Ordene** por severidade: CRITICAL primeiro, depois WARNING, depois OBSERVATION
7. **Conte** os totais: quantas lacunas críticas, avisos e observações foram retidos; quantos foram corroborados por várias personas

---

## Passo 5: Apresentar o relatório unificado

Definições de severidade:
- **CRITICAL**: provável no uso normal e que bloqueia, desvia ou invalida materialmente o resultado pretendido da skill
- **WARNING**: problema prático provavelmente causador de confusão, inconsistência, desvio ou saída degradada
- **OBSERVATION**: melhoria real, porém de menor impacto; omita se for especulativa, trivial ou improvável

**STOP: não force todos os níveis de severidade a ficarem preenchidos.** É válido reportar zero observações, zero avisos ou nenhum achado.

```
## Skill Review: {skill-name}
Personas: {Persona A} | {Persona B} | {Persona C}

Se não restar nenhum achado depois da poda:

No material practical gaps found.

Caso contrário, apresente:

### Critical Gaps (must fix before using this skill)

GAP-1: {título da lacuna}
Found by: {Persona A, Persona C}
Scenario: {qual cenário a revelou}
Evidence: {linha/seção/instrução exata}
Problem: {sobre o que a skill é silenciosa ou o que trata incorretamente}
Fix: {mudança específica}
Confidence: {90%+ e por quê}

GAP-2: ...

### Warnings (should fix: will cause confusion or inconsistency)

WARN-1: ...

### Observations (consider: not blocking)

OBS-1: ...

---
Summary: {N} critical, {M} warnings, {P} observations
Highest-confidence findings (after pruning and corroboration): GAP-1, WARN-2
Recommended fix order: [lista ordenada]
```

Se restarem achados, pergunte: *"Quais achados devo corrigir? Recomendo começar pelas lacunas críticas, principalmente as que são ao mesmo tempo práticas e corroboradas."*

Se não restar nenhum achado, declare que nenhuma correção é recomendada e pare.

---

## Passo 6: Aplicar as correções combinadas

Para cada correção confirmada:
- Faça a menor mudança que resolve a lacuna. **STOP: não reescreva o conteúdo ao redor.**
- O texto dentro de um include pertence a `source/shared/{name}.md`: edite lá, nunca o coloque inline numa skill só; a mudança chega a todas as skills que fazem o include.
- Depois de cada edição, declare: o que mudou, qual lacuna ela fecha, qual(is) persona(s) a levantou(aram)
- **STOP: não corrija avisos nem observações a menos que o usuário peça explicitamente.**

Depois de todas as correções: apresente um breve resumo de encerramento: lacunas fechadas, lacunas adiadas, o que uma segunda execução desta skill provavelmente acharia.
