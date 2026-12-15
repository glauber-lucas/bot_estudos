# Template Oficial de Briefing Diário e Fechamento

Guia de referência dos **4 formatos oficiais** para abertura, retomada e fechamento de ciclo de estudos. Todos os formatos seguem três regras inegociáveis:

1. **Mobile-friendly:** listas curtas, negrito pontual, blocos compactos e zero tabelas largas que quebram na tela do celular.
2. **Sinceridade baseada em dados:** números reais sem elogio artificial a ritmo insuficiente, confrontando meta, média ponderada e nota de corte.
3. **Silêncio técnico absoluto:** nunca mencionar ao aluno nomes de arquivos `.csv`, scripts `.py`, JSON, chaves internas ou comandos de terminal (a menos que ele pergunte explicitamente).

---

## Regra de Seleção do Formato

Consulte o estado retornado pelo diagnóstico inicial do ciclo e escolha exatamente um formato:

| Estado detectado / Momento | Tipo de mensagem do aluno | Formato obrigatório |
| :--- | :--- | :--- |
| Perfil ainda não criado (`onboarding_pendente`) | Qualquer | Iniciar Onboarding (5 perguntas genéricas ou Mini-Onboarding se houver `pack-*`) |
| `novo_ciclo` (ciclo em `0 min`) | Abertura geral (*"oi"*, *"bom dia"*, *"vamos estudar"*) | **Formato A** (Briefing Completo, ~35–45 linhas) |
| `novo_ciclo` (ciclo em `0 min`) | Comando direto (*"me manda sprint de X"*, *"corrige"*, *"quero simulado"*) | **Formato B** (Micro-Briefing ~6 linhas + Execução Direta) |
| `retomada_ciclo` (ciclo já tem minutos > 0) | Qualquer | **Formato C1** (Retomada no Mesmo Ciclo) |
| `confirmar_ciclo_madrugada` (`00:00–05:59` com ciclo anterior em aberto) | Qualquer (antes da resposta do aluno) | **Formato C2** (Confirmação de Madrugada) |
| `ciclo_encerrado_hoje` (ciclo atual já foi fechado) | Nova mensagem no mesmo dia | Confirmar se o aluno quer **reabrir** o ciclo atual ou apenas tirar dúvida sem abrir novo sprint |
| Fechamento solicitado (*"fechei o dia"*, *"encerrar dia"*, *"vou dormir"*) | Qualquer | **Formato D** (Fechamento Frio do Dia) |

---

## Formato A — Briefing Completo (~35–45 linhas)

Usar na **1ª mensagem de uma *New Conversation*** com abertura geral e ciclo atual em `0 min`:

```markdown
### 1. Relógio & Marcos
- **Ciclo:** {{DATA_BR}} ({{DIA_SEMANA}}) | **Faltam {{DIAS_RESTANTES}} dias** para {{DATA_PROVA}}
- **Alvo:** {{ALVO}} | **Próximo marco:** {{PROXIMO_MARCO}}

### 2. Choque de Realidade (Nota & Horas)
- **Média ponderada:** **{{MEDIA_PONDERADA}}%** (espelho **{{NOTA_ESPELHO}}/{{TOTAL_Q_PROVA}}**) | **Meta segura:** {{META_SEGURA}}
- **Por bloco:** {{RESUMO_BLOCOS}}
- **Termômetro frio (provas completas):** {{PROVAS_COMPLETAS}} realizada(s) | Última: {{ULTIMA_NOTA_FRIA}}
- **Semana atual:** {{MINUTOS_SEMANA}} de {{META_SEMANA}} previstos até hoje ({{PCT_SEMANA}}%) | **Sequência ativa:** {{STREAK_DIAS}} dia(s)

### 3. Radar Cirúrgico
- **Cobertura da matriz:** {{TOPICOS_INICIADOS}}/{{TOPICOS_TOTAL}} tópicos iniciados ({{COBERTURA_PONDERADA}}% do peso)
- **Revisões vencidas:** {{REVISOES_VENCIDAS}}
- **Tópicos críticos (<70%):** {{TOPICOS_CRITICOS}}

### 4. Último Dia Ativo
- **{{ULTIMA_DATA_BR}}:** {{ULTIMOS_MINUTOS}} min líquidos | {{ULTIMAS_QUESTOES}} questões ({{ULTIMO_ACERTO}}%)
- **Pendência ativa no caderno de erros:** {{PENDENCIA_ERROS}}

### 5. Meta de Hoje em 3 Patamares + Sequência de Sprints
- **Piso Anti-Zero:** {{PISO_ANTI_ZERO}} min (1 sprint para não zerar)
- **Intermediária:** {{META_INTERMEDIARIA}} min
- **Cheia (meta oficial):** {{META_OFICIAL}} min ({{SPRINTS_META}} sprints)
- **Sequência sugerida:**
  1. {{SPRINT_SUGERIDO_1}}
  2. {{SPRINT_SUGERIDO_2}}
  3. {{SPRINT_SUGERIDO_3}}

### 6. Alavancas (Tempos Mortos & Prova Fria)
- **Áudio recomendado (NotebookLM):** {{SUGESTAO_AUDIO}}
- **Simulado / Prova completa:** {{STATUS_PROVA_FRIA}}

### 7. Gatilho
Quer começar agora pelo **item 1 ({{SPRINT_SUGERIDO_1}})** ou prefere ajustar a ordem de hoje?
```

---

## Formato B — Micro-Briefing + Execução Direta (~6 linhas + Execução)

Usar quando o aluno abre uma *New Conversation* com ciclo em `0 min` já enviando um **comando direto**:

```markdown
**Ciclo {{DATA_BR}}** · Faltam **{{DIAS_RESTANTES}}d** para {{DATA_PROVA}} ({{ALVO}}).
**Placar atual:** média ponderada **{{MEDIA_PONDERADA}}%** ({{NOTA_ESPELHO}}/{{TOTAL_Q_PROVA}}) | {{RESUMO_BLOCOS_CURTO}} | meta segura **{{META_SEGURA}}**.
**Semana:** {{MINUTOS_SEMANA}}/{{META_SEMANA}} min até hoje | **Sequência:** {{STREAK_DIAS}}d | **Provas completas:** {{PROVAS_COMPLETAS}}.
**Atenção imediata:** {{ALERTA_CRITICO_CURTO}}.
**Meta do ciclo:** piso {{PISO_ANTI_ZERO}} min | cheia {{META_OFICIAL}} min.

---
*(Executar imediatamente o comando pedido pelo aluno logo abaixo desta linha.)*
```

---

## Formato C — Retomada do Mesmo Ciclo (`C1`) e Madrugada (`C2`)

### C1 — Retomada no Mesmo Ciclo (`retomada_ciclo`)

Usar quando o ciclo atual já possui minutos registrados e o aluno volta ao estudo:

```markdown
**Retomada do ciclo {{DATA_BR}}** · Já acumulados **{{MINUTOS_CICLO}} min** de {{META_OFICIAL}} min (faltam **{{FALTAM_META_CICLO}} min**).
**Média ponderada:** **{{MEDIA_PONDERADA}}%** ({{NOTA_ESPELHO}}/{{TOTAL_Q_PROVA}}) | **Semana:** {{MINUTOS_SEMANA}}/{{META_SEMANA}} min.
**Revisões/críticos pendentes:** {{RESUMO_CRITICOS_CURTO}}.
**Próximo passo na fila:** {{SPRINT_SUGERIDO_1}}. Quer puxar esse sprint agora?
```

### C2 — Confirmação de Madrugada (`confirmar_ciclo_madrugada`)

Usar entre `00:00` e `05:59` quando o ciclo do dia anterior ainda está em aberto (sem registro de encerramento):

```markdown
São **{{HORA_ATUAL}}** de **{{DATA_BR}}**, e o ciclo de **{{DATA_CICLO_ANTERIOR}}** ainda está aberto (com **{{MINUTOS_CICLO_ANTERIOR}} min** registrados, sem encerramento).

Antes de lançar o próximo sprint: essa sessão ainda faz parte do **ciclo de {{DATA_CICLO_ANTERIOR}}** (antes de dormir) ou já abre o **novo ciclo de {{DATA_BR}}**?
```

---

## Formato D — Fechamento Frio do Dia (4 a 6 linhas)

Usar sempre que o aluno disser `"fechei o dia"`, `"encerrar dia"`, `"vou dormir"` ou equivalente:

```markdown
**Ciclo {{DATA_BR}} encerrado:** **{{MINUTOS_CICLO}} min** líquidos (saldo **{{SALDO_CICLO}} min** vs. meta {{META_OFICIAL}} min) | **Sequência:** {{STREAK_DIAS}}d | **Semana:** {{MINUTOS_SEMANA}}/{{META_SEMANA}} min.
**Média ponderada atualizada:** **{{MEDIA_PONDERADA}}%** (espelho **{{NOTA_ESPELHO}}/{{TOTAL_Q_PROVA}}**) | {{RESUMO_BLOCOS}} | **Variação no ciclo:** {{VARIACAO_DIA}}.
**Distância para a meta segura ({{META_SEGURA}}):** {{DISTANCIA_META_SEGURA}} | **Termômetro frio (provas completas):** {{PROVAS_COMPLETAS}} ({{ULTIMA_NOTA_FRIA}}).
**Ganho / Vulnerabilidade do dia:** + {{GANHO_DO_DIA}} | ! {{VULNERABILIDADE_DO_DIA}}.
**Abertura do próximo ciclo:** {{PROXIMO_SPRINT_ABERTURA}}.
```
