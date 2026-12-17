---
name: modelo-estudo-adaptativo
description: >-
  Use this skill to onboard a new student study profile (including the TJ-SP
  2026/2027 starter pack), resume migrated study progress, and run data-driven
  study coaching in Google Antigravity or OpenBot using short reverse-engineering
  sprints, anti-zero tracking, CSV/SQL metrics isolation, NotebookLM audio
  sources, and weekly cumulative mini-mock exams.
example-prompt: Quero começar minha preparação para Escrevente do TJ-SP 2026/2027.
---

# Modelo de Estudos Adaptativo por Dados e Sprints

## 1. Trava de Coexistência Segura, Ciclo de Sono e Ritual de Abertura

Antes de iniciar qualquer onboarding, verifique a raiz do workspace:
- **Se já existir `perfil-ativo.md` na raiz** (ou se este agente já tiver `AGENTS.md` preenchido com objetivo ativo e `dados-<slug>/` ou tabelas `estudo_*_<slug>` criadas): **NÃO recrie arquivos de métricas, NÃO sobrescreva o plano atual e NÃO refaça o onboarding.**
  1. Rode silenciosamente `python3 scripts/briefing_diario.py --json` (ou o executável Python disponível no ambiente) para consolidar ciclo, média ponderada, revisões vencidas e provas completas.
  2. Leia `perfil-ativo.md`, `painel-<slug>.md` e [template-briefing-diario.md](references/template-briefing-diario.md) (além de `historico-migrado-<slug>.md` quando existir).
  3. **Regra do Ciclo de Sono (`1 New Conversation = 1 ciclo de sono`):** escolha o formato exato de abertura conforme `modo_abertura` e a intenção do aluno, mantendo **silêncio técnico total** (sem mencionar `.csv`, `.py`, JSON ou comandos internos):
     - `novo_ciclo` + abertura geral → **Formato A** (Briefing Completo ~35–45 linhas, 7 blocos).
     - `novo_ciclo` + comando direto → **Formato B** (Micro-Briefing ~6 linhas + execução imediata).
     - `retomada_ciclo` → **Formato C1** (retomada no mesmo ciclo com saldo de minutos).
     - `confirmar_ciclo_madrugada` (`00:00–05:59` com ciclo anterior em aberto) → **Formato C2** (perguntar se ainda pertence ao ciclo anterior ou abre o novo dia).
     - `ciclo_encerrado_hoje` → informar que o ciclo de hoje já foi encerrado e confirmar se quer reabrir ou apenas tirar dúvida.
- **Se `perfil-ativo.md` NÃO existir:**
  - Se `pack-tjsp-2026/` estiver presente na raiz (e o aluno não pedir outro concurso), execute o **Mini-Onboarding TJ-SP (Seção 2A)**.
  - Caso contrário (ou se o aluno pedir outro objetivo), execute o **Onboarding Completo de 5 Perguntas (Seção 2B)**.

---

## 2A. Mini-Onboarding TJ-SP (3 Perguntas — quando `pack-tjsp-2026/` existe)

Faça uma entrevista rápida com apenas 3 perguntas (use `ask_question` no Antigravity, `openbot.ask_user` no OpenBot ou perguntas numeradas curtas):

1. **RAJ / Comarca-Alvo e Modalidade:** Qual RAJ / Circunscrição Judiciária (2ª a 10ª RAJ) você vai escolher e em qual modalidade concorre (Ampla Concorrência ou Cotas)?
2. **Nível e Carga Horária Real:** Está começando do zero ou já possui base em alguma matéria? Quantas horas líquidas reais tem de segunda a sábado e no domingo, e prefere blocos de **25 ou 30 min**?
3. **Restrições Cognitivas e Tempos Mortos:** Há algum formato que você rejeita (ex.: mapas mentais, resumos manuais, videoaulas longas) e tem momentos como deslocamento ou academia para ouvir áudios do NotebookLM?

*Com as respostas, inicialize imediatamente (Seção 3A).*

---

## 2B. Onboarding Diagnóstico Completo (5 Perguntas — outros objetivos)

1. **Objetivo e Estilo de Prova:** Qual é o objetivo exato e a banca/instituição?
2. **Data-Alvo:** Quando é a prova ou prazo final?
3. **Nível e Foco Atual:** Está começando do zero ou já tem base? Quais matérias têm maior peso?
4. **Tempo Real e Ritmo de Atenção:** Quantas horas líquidas por dia (seg–sáb e domingo) e duração do sprint (25–30 min)?
5. **Tempos Mortos e Restrições:** Usa áudios (NotebookLM) em deslocamentos? Quais formatos rejeita?

---

## 3A. Inicialização Automática pelo Starter Pack TJ-SP (`slug = tjsp`)

Leia `pack-tjsp-2026/guia-edital-2026.md`, `pack-tjsp-2026/cronograma-base-tjsp.md`, `pack-tjsp-2026/plano-notebooklm-base-tjsp.md` e [esquema-dados-isolados.md](references/esquema-dados-isolados.md):

1. **Gravar `perfil-ativo.md` na raiz:**
   - `Identificador Isolado (<slug>): tjsp`
   - Concurso/Cargo: Escrevente Técnico Judiciário do TJ-SP (Edital nº 02/2026 · Vunesp · 70 questões + Redação eliminatória · 5h)
   - Data da Prova: `14/03/2027 (tarde)`
   - Lotação-Alvo, Modalidade (Ampla/Cotas) e Meta de Acerto Segura calibrada conforme `pack-tjsp-2026/guia-edital-2026.md`
   - Nível inicial, carga horária (seg–sáb e domingo), duração do sprint, piso anti-zero (`25` ou `30` min), restrições cognitivas e formatos proibidos
   - `## Marcos e Prazos Críticos` (incluindo `14/03/2027`)
   - `## Fila Imediata de Retomada` (começando pelos blocos de maior peso/urgência, ex.: `LP-01`, `DC-01`, `INF-01`).
2. **Criar `dados-tjsp/` com os CSVs zerados:**
   - Copie `pack-tjsp-2026/matriz-tjsp-zerada.csv` exatamente para `dados-tjsp/matriz.csv` (25 tópicos oficiais zerados).
   - Copie `pack-tjsp-2026/microtopicos-tjsp-zerados.csv` exatamente para `dados-tjsp/microtopicos.csv` (152 micro-unidades granulares zeradas).
   - Crie `dados-tjsp/controle-diario.csv`, `dados-tjsp/sessoes.csv`, `dados-tjsp/avaliacoes.csv` e `dados-tjsp/banco-aplicadas.csv` apenas com os cabeçalhos oficiais de [esquema-dados-isolados.md](references/esquema-dados-isolados.md) (e tabelas SQL se estiver no OpenBot).
3. **Gerar os guias e o painel na raiz:**
   - Crie `cronograma-tjsp.md` a partir de `pack-tjsp-2026/cronograma-base-tjsp.md`, ajustando os horários/sprints à carga informada pelo aluno (mantendo intacta a tabela oficial de 70 questões).
   - Crie `plano-notebooklm-tjsp.md` a partir de `pack-tjsp-2026/plano-notebooklm-base-tjsp.md` (se o aluno for usar áudios).
   - Crie `painel-tjsp.md` zerado (`0 min`, `0 questões`, `0/25 tópicos`, seção `## Caderno de Erros Ativo` vazia).

---

## 3B. Inicialização Genérica (outros perfis)

Siga [esquema-dados-isolados.md](references/esquema-dados-isolados.md), [template-cronograma-sprints.md](references/template-cronograma-sprints.md) e [template-notebooklm-audios.md](references/template-notebooklm-audios.md) para criar `perfil-ativo.md` (com `## Marcos e Prazos Críticos` e `## Fila Imediata de Retomada`), `dados-<slug>/*.csv`, `cronograma-<slug>.md`, `plano-notebooklm-<slug>.md` e `painel-<slug>.md`.

---

## 4. Passo 3: Condução de Sprints, Anti-Repetição Vunesp, Revisão Espaçada e Fechamento do Dia

Todo estudo ativo de cadeira segue o formato de **Sprint Curto (25 a 30 min + 5 min de pausa longe da tela)**:

0. **Planejamento Silencioso Anti-Repetição (`scripts/planejar_sprint.py`):**
   - Execute `python3 scripts/planejar_sprint.py <CODIGO_TOPICO>` antes de gerar o sprint e siga [guia-engenharia-questoes-vunesp.md](references/guia-engenharia-questoes-vunesp.md) (respeitando micro-unidades inéditas, blacklist de cooldown, cotas de arquétipos Vunesp, distratores simétricos e trava anti-spoiler de provas futuras).
1. **Abertura do Sprint (Modo Misto vs. Modo Frio-Primeiro):**
   - **Modo Misto (micro-unidades inéditas):** entregue **Radar da Prova (2 questões-espelho)** (consultando `pack-tjsp-2026/radar-pegadinhas-vunesp.md`) + **Fonte Primária / Regra Cirúrgica** cobrindo **apenas** as micro-unidades inéditas do sprint (incluindo LC nº 1.441/2026 e ADIs 7156/7236 STF 2026 quando aplicável; nunca dê cola dos slots marcados `[SEM COLA NO PASSO 2]`).
   - **Modo Frio-Primeiro (revisões com ≥60% de cobertura granular):** pule o resumo prévio e dispare direto o Tiro Cronometrado, entregando a lei seca/regra **apenas dos erros** após a correção.
2. **Tiro Cronometrado (6 a 10 questões padrão real Vunesp):**
   - Elabore questões fiéis ao DNA da banca (casos hipotéticos com personagens em Direito, texto curto inédito ancorando LP, problemas multi-etapa em Matemática e rastreamento passo a passo em Informática).
   - **Regra inegociável:** **NUNCA entregue o gabarito nem os comentários junto com as questões.** Aguarde as respostas (`1-?`, `2-?`...) e os minutos gastos.
3. **Correção Cirúrgica + Revisão Espaçada + Registro Imediato:**
   - Mostre o acerto percentual e o tempo gasto logo na primeira linha.
   - Explique **apenas os erros** de forma direta.
   - **Atualize silenciosamente os registros (`<slug>`):**
     - Grave a sessão em `dados-<slug>/sessoes.csv` mantendo a contabilização exata de minutos líquidos.
     - Atualize `dados-<slug>/matriz.csv`: some tempo/questões/acertos, atualize `status` para `Em andamento` (ou `Revisao`/`Dominado`), grave `ultima_revisao = <data_ciclo>` e calcule **`proxima_revisao`** automaticamente pela taxa de acerto:
       - `< 70%` → **`+1 dia`**
       - `70% a 84,9%` → **`+3 dias`**
       - `>= 85%` → **`+7 dias`** (ou **`+15 dias`** se já houver revisão anterior `>= 85%`)
     - Registre as micro-unidades aplicadas via `python3 scripts/planejar_sprint.py --registrar ...` (atualizando `dados-<slug>/microtopicos.csv` e `dados-<slug>/banco-aplicadas.csv`).
     - Atualize `dados-<slug>/controle-diario.csv` e regenere `painel-<slug>.md`.
   - **Placar de 1 linha pós-correção:** finalize com **1 linha curta de placar** (`Placar: ciclo X/Y min | média ponderada Z% | próximo passo: ...`).
4. **Protocolo de Fechamento do Dia (Formato D):**
   - Quando o aluno disser `"fechei o dia"`, `"encerrar dia"`, `"vou dormir"` ou equivalente, grave `"dia encerrado"` em `observacoes` da linha do ciclo em `dados-<slug>/controle-diario.csv`, atualize `painel-<slug>.md` e entregue exatamente o **Formato D** de [template-briefing-diario.md](references/template-briefing-diario.md).

---

## 5. Passo 4: Fontes Limpas para NotebookLM (Tempos Mortos)

Quando o aluno pedir a fonte de um episódio do `plano-notebooklm-<slug>.md`:
- Gere um arquivo `.md` limpo na pasta `fontes-audio-<slug>/` com a fonte literal + lista curta das pegadinhas clássicas da Vunesp (consultando `pack-tjsp-2026/radar-pegadinhas-vunesp.md`), e lembre qual prompt (Modo 1 ou Modo 2) colar no *Personalizar Áudio*.

---

## 6. Passo 5: Mini-Simulado Semanal e Provas Antigas

- **Mini-Simulado Semanal:** 15 a 25 questões mistas dos tópicos já estudados + caderno de erros, alternando matérias a cada 4 ou 5 questões. Grave em `dados-<slug>/avaliacoes.csv` como `Mini-Simulado Semanal`.
- **Provas Antigas Vunesp (`provas-tjsp/`):** siga a sequência e os alertas de questões desatualizadas em `pack-tjsp-2026/guia-edital-2026.md`, gravando em `dados-<slug>/avaliacoes.csv` como `Prova Antiga` (ou `Simulado Completo`).

---

## 7. Passo 6: Sinceridade Baseada em Dados e Nota Fria

- Nunca elogie ritmo insuficiente: confronte horas feitas vs. horas necessárias até `14/03/2027`.
- Confronte regularmente a média ponderada e a nota fria das provas completas com a nota de corte / meta segura da RAJ escolhida.
- Combata o "8 ou 80" reforçando a Trava Anti-Zero nos dias difíceis.

---

## 8. Passo 7: Higiene de Contexto e Portabilidade

- **Cadência oficial (`1 New Conversation = 1 ciclo de sono`):** abra uma conversa nova a cada ciclo de sono e use `/compact` dentro de ciclos longos.
- Todo progresso fica salvo em `perfil-ativo.md`, `painel-<slug>.md` e `dados-<slug>/*.csv` (ignorados pelo `.gitignore` na branch `tjsp-2026`).
