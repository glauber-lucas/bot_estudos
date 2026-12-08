# Template de Cronograma e Método em Sprints

Use este modelo para gerar o arquivo `cronograma-{{PERFIL_SLUG}}.md` na raiz do workspace do novo aluno após o Onboarding. Substitua todos os marcadores `{{...}}` pelos dados coletados na entrevista diagnóstica.

---

```markdown
# Cronograma e Método Oficial: {{OBJETIVO}} ({{PERFIL_NOME}})

**Perfil:** {{NIVEL_ATUAL}} | **Estilo de cobrança / Banca:** {{BANCA_OU_ESTILO}} | **Data-alvo:** {{DATA_ALVO}} ({{DIAS_RESTANTES}} dias restantes)
**Meta diária:** {{META_HORAS_DIA}} líquidas ({{SPRINTS_DIA}} Sprints de {{DURACAO_SPRINT_MIN}} min) | **Avaliação semanal:** {{DIA_SIMULADO}} (Mini-Simulado Cumulativo + {{COMPONENTE_PRATICO}})
**Trava de Emergência Anti-Zero:** Mínimo inegociável de **1 Sprint ({{DURACAO_SPRINT_MIN}} min)** em dias caóticos (proibido zerar o dia).
**Regras de Ouro:** {{REGRAS_EXCLUSAO_METODO}} *(padrão: zero mapa mental, zero resumo manual demorado, zero videoaula passiva como regra).*

---

## 1. Peso das Disciplinas e Meta por Bloco

| Bloco / Área | Disciplina | Peso / Questões | Meta de Acerto | Caráter |
| :--- | :--- | :---: | :---: | :--- |
| {{BLOCO_1}} | {{DISC_1}} | {{PESO_1}} | {{META_PCT_1}} | {{CARATER_1}} |
| {{BLOCO_2}} | {{DISC_2}} | {{PESO_2}} | {{META_PCT_2}} | {{CARATER_2}} |
| {{BLOCO_3}} | {{DISC_3}} | {{PESO_3}} | {{META_PCT_3}} | {{CARATER_3}} |

*(Preencher com todas as disciplinas reais do objetivo, destacando pesos eliminatórios ou de maior retorno na nota final.)*

---

## 2. Os 3 Pilares do Método + Sprints Anti-Dispersão

Para evitar queda de atenção e fadiga mental, todo estudo de mesa roda em **Sprints de {{DURACAO_SPRINT_MIN}} minutos líquidos + 5 minutos de pausa longe da tela** (água, alongamento, sem redes sociais):

1. **Pilar 1: Engenharia Reversa {{BANCA_OU_ESTILO}} (Dentro de cada Sprint):**
   * **5 min (Radar da Prova):** Analisar 2 questões-espelho ou problemas reais resolvidos para enxergar exatamente o que a prova cobra e quais pegadinhas costuma armar.
   * **10 min (Fonte Primária / Regra Cirúrgica):** Leitura ativa apenas da fonte essencial do microtópico (lei seca, documentação oficial, fórmula ou regra direta, sem teoria prolixa).
   * **15 min (Tiro Cronometrado):** Resolver **{{QTD_QUESTOES_SPRINT}} questões/exercícios no nível real** e corrigir apenas os erros na hora.
   * *(Alternar disciplinas a cada 2 ou 3 sprints para manter o foco alto ao longo do dia.)*

2. **Pilar 2: NotebookLM nos Tempos Mortos (Deslocamento e Atividades Mecânicas):**
   * Detalhado em `plano-notebooklm-{{PERFIL_SLUG}}.md`. Exclusivo para conteúdos verbais/conceituais em formato de casos práticos e quiz oral, gerando horas extras semanais sem gastar tempo de mesa.

3. **Pilar 3: Mini-Simulado Semanal Cumulativo + Troca Deliberada de Foco:**
   * Todo(a) {{DIA_SIMULADO}}: **{{QTD_MINI_SIMULADO}} questões misturadas** de todos os tópicos já estudados + revisão do caderno de erros da semana, cronometradas e sem consulta.
   * **Treino Anti-Fadiga:** Alternar blocos curtos de matérias diferentes (ex.: 5 questões da Área A -> 5 questões da Área B -> micro-pausa de 30 segundos respirando), evitando o "piloto automático" em provas ou sessões longas.

---

## 3. Grade Semanal por Sprints ({{SPRINTS_DIA}} Sprints/dia)

| Dia | Parte 1 ({{SPRINTS_P1}} Sprints) | Parte 2 ({{SPRINTS_P2}} Sprints) | Parte 3 ({{SPRINTS_P3}} Sprints) |
| :--- | :--- | :--- | :--- |
| **Segunda** | {{SEG_1}} | {{SEG_2}} | {{SEG_3}} |
| **Terça** | {{TER_1}} | {{TER_2}} | {{TER_3}} |
| **Quarta** | {{QUA_1}} | {{QUA_2}} | {{QUA_3}} |
| **Quinta** | {{QUI_1}} | {{QUI_2}} | {{QUI_3}} |
| **Sexta** | {{SEX_1}} | {{SEX_2}} | {{SEX_3}} |
| **Sábado** | {{SAB_1}} | {{SAB_2}} | Revisão dos Erros da Semana |
| **Domingo** | **Mini-Simulado Cumulativo** | {{DOM_PRATICA}} | *Descanso ou compensação* |
```
