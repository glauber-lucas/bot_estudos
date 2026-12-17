# Esquema de Dados Isolados por Indivíduo e Objetivo

Cada perfil recebe um identificador único curto sem espaços nem acentos: **`<slug>`** (letras minúsculas, números e sublinhado, ex.: `concurso_x`, `ana_oab`, `lucas_enem`). Todos os arquivos de dados ficam isolados e bloqueados pelo `.gitignore`.

---

## 1. Padrão Principal no Antigravity (4 CSVs Locais + `painel-<slug>.md`)

No **Google Antigravity** (sem dependência de Python, SQL ou servidor externo), mantenha os 4 arquivos CSV em UTF-8 dentro da pasta `dados-<slug>/` e atualize o resumo visual `painel-<slug>.md` na raiz do workspace após cada sessão ou simulado.

**Regras para escrita segura em CSV:**
- Sempre use separador vírgula (`,`).
- Coloque aspas duplas (`"..."`) em qualquer texto que contenha vírgulas ou aspas internas (escapando `"` como `""`).
- Use datas no formato `YYYY-MM-DD` e horários em ISO (`YYYY-MM-DDTHH:MM:SS-03:00` ou fuso local).
- **Silêncio técnico na conversa:** nunca exponha nomes de arquivos CSV, colunas ou comandos internos para o aluno (a menos que ele peça). Fale apenas dos números, tópicos e resultados.

### A. Matriz Verticalizada (`dados-<slug>/matriz.csv`)
Guarda todo o conteúdo programático e o progresso acumulado por microtópico.

```csv
bloco,disciplina,codigo_topico,topico,peso_relevancia,status,fontes_lidas,tempo_acumulado_min,questoes_feitas,questoes_certas,taxa_acerto_pct,ultima_revisao,proxima_revisao,observacoes
```
*Valores sugeridos para `status`:* `Pendente`, `Em andamento`, `Revisao`, `Dominado`.

### B. Controle Diário (`dados-<slug>/controle-diario.csv`)
Controla a carga líquida diária, a trava anti-zero e o saldo acumulado de cada dia.

```csv
data_referencia,dia_semana,meta_minutos,piso_emergencia_min,realizado_minutos,saldo_dia_minutos,status,observacoes,atualizado_em
```
*Valores sugeridos para `status`:* `Meta batida`, `Piso anti-zero cumprido`, `Parcial`, `Dia zerado`, `Falta`, `Em andamento`, `Descanso programado`.

### C. Sessões de Estudo (`dados-<slug>/sessoes.csv`)
Registra cada sprint, bateria de questões, revisão de erros ou áudio de tempo morto concluído.

```csv
data_estudo,sprint_ou_bloco,disciplina,codigo_topico,modalidade,tempo_minutos,questoes_feitas,questoes_certas,questoes_erradas,taxa_acerto_pct,motivo_principal_erro,pontos_fracos,registrado_em
```
*Valores sugeridos para `modalidade`:* `Sprint Engenharia Reversa`, `Teoria + Questoes`, `Lei Seca + Questoes`, `Caderno de Erros`, `Revisao de Erros`, `Audio Tempo Morto`, `Pratica/Exercicios`.

### D. Avaliações e Simulados (`dados-<slug>/avaliacoes.csv`)
Registra mini-simulados cumulativos semanais, provas antigas completas e treinos discursivos/práticos.

```csv
data_avaliacao,tipo,tema_ou_prova,tempo_gasto_min,questoes_total,questoes_certas,nota_objetiva,nota_discursiva,atingiu_corte,diagnostico
```
*Valores sugeridos para `tipo`:* `Mini-Simulado Semanal`, `Simulado Completo`, `Discursiva/Pratica`.

### E. Painel Visual (`painel-<slug>.md`)
Arquivo Markdown na raiz atualizado após cada sessão para leitura humana rápida pelo aluno:

```markdown
# Painel de Estudos: {{OBJETIVO}} ({{PERFIL_NOME}})

**Atualizado em:** {{DATA_HORA}} | **Dias até a prova:** {{DIAS_RESTANTES}}
**Tempo líquido total:** {{HORAS_TOTAIS}}h ({{MINUTOS_TOTAIS}} min) | **Questões:** {{QUESTOES_TOTAL}} | **Acertos:** {{ACERTOS_TOTAL}} ({{TAXA_GERAL_PCT}}%)

## Progresso por Disciplina
| Disciplina | Tópicos Iniciados / Total | Tempo Líquido | Questões | Acerto % |
| :--- | :---: | :---: | :---: | :---: |
| ... | ... | ... | ... | ... |

## Caderno de Erros Ativo
* ...
```

### F. Registros Granulares Anti-Repetição (Opcional / Recomendado)
Quando o perfil usa rotação de micro-unidades via `scripts/planejar_sprint.py`, mantém 2 CSVs auxiliares em `dados-<slug>/`:
- `microtopicos.csv`: `codigo_topico,codigo_micro,subtema_ou_artigos,peso_vunesp,vezes_cobrado,questoes_feitas,acertos,taxa_pct,ultima_vez,cooldown_ate,status_cobertura`
- `banco-aplicadas.csv`: `data,sprint,codigo_topico,codigo_micro,modo,arquetipo_vunesp,nucleo_cobrado,gabarito,acertou`

---

## 2. Padrão de Atualização Pós-Sessão

Ao corrigir uma bateria ou receber o relato de um sprint:
1. Acrescentar ou atualizar a linha do sprint em `dados-<slug>/sessoes.csv` com `tempo_minutos`, `questoes_feitas`, `questoes_certas`, `questoes_erradas`, `taxa_acerto_pct`, `motivo_principal_erro` e `pontos_fracos`.
2. Somar o tempo, questões feitas e acertos no tópico correspondente em `dados-<slug>/matriz.csv`, recalculando `taxa_acerto_pct`, incrementando `fontes_lidas` (quando houver leitura de fonte primária, lei seca ou documentação) e atualizando `ultima_revisao` e `proxima_revisao`.
3. Somar `tempo_minutos` na linha da data atual em `dados-<slug>/controle-diario.csv`, recalculando `saldo_dia_minutos` (`realizado_minutos - meta_minutos`) e classificando `status` (comparando com `meta_minutos` e `piso_emergencia_min`).
4. Registrar as questões aplicadas via `python3 scripts/planejar_sprint.py --registrar ...` (atualizando `microtopicos.csv` e `banco-aplicadas.csv`, quando ativos).
5. Atualizar o resumo e o caderno de erros em `painel-<slug>.md`.

---

## 3. Modo OpenBot SQLite (Quando Executado Dentro do OpenBot)

Se o ambiente possuir as ferramentas `openbot.list_tables`, `openbot.execute_data` e `openbot.query_data`, utilize as 4 tabelas equivalentes abaixo (1 comando SQL por chamada, sempre com `?` em `params` e `INSERT ... ON CONFLICT DO UPDATE`):

```sql
CREATE TABLE IF NOT EXISTS estudo_matriz_<slug> (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  bloco TEXT NOT NULL,
  disciplina TEXT NOT NULL,
  codigo_topico TEXT NOT NULL,
  topico TEXT NOT NULL,
  peso_relevancia TEXT,
  status TEXT NOT NULL DEFAULT 'Pendente',
  fontes_lidas INTEGER DEFAULT 0,
  tempo_acumulado_min INTEGER DEFAULT 0,
  questoes_feitas INTEGER DEFAULT 0,
  questoes_certas INTEGER DEFAULT 0,
  taxa_acerto_pct REAL DEFAULT 0.0,
  ultima_revisao TEXT,
  proxima_revisao TEXT,
  observacoes TEXT,
  UNIQUE(disciplina, codigo_topico)
)
```

```sql
CREATE TABLE IF NOT EXISTS estudo_diario_<slug> (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  data_referencia TEXT NOT NULL UNIQUE,
  dia_semana TEXT NOT NULL,
  meta_minutos INTEGER NOT NULL,
  piso_emergencia_min INTEGER NOT NULL DEFAULT 25,
  realizado_minutos INTEGER NOT NULL DEFAULT 0,
  saldo_dia_minutos INTEGER NOT NULL,
  status TEXT NOT NULL,
  observacoes TEXT,
  atualizado_em TEXT NOT NULL
)
```

```sql
CREATE TABLE IF NOT EXISTS estudo_sessoes_<slug> (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  data_estudo TEXT NOT NULL,
  sprint_ou_bloco TEXT NOT NULL,
  disciplina TEXT NOT NULL,
  codigo_topico TEXT NOT NULL,
  modalidade TEXT NOT NULL,
  tempo_minutos INTEGER NOT NULL DEFAULT 0,
  questoes_feitas INTEGER NOT NULL DEFAULT 0,
  questoes_certas INTEGER NOT NULL DEFAULT 0,
  questoes_erradas INTEGER NOT NULL DEFAULT 0,
  taxa_acerto_pct REAL NOT NULL DEFAULT 0.0,
  motivo_principal_erro TEXT,
  pontos_fracos TEXT,
  registrado_em TEXT NOT NULL,
  UNIQUE(data_estudo, sprint_ou_bloco, disciplina, codigo_topico, modalidade)
)
```

```sql
CREATE TABLE IF NOT EXISTS estudo_avaliacoes_<slug> (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  data_avaliacao TEXT NOT NULL,
  tipo TEXT NOT NULL,
  tema_ou_prova TEXT NOT NULL,
  tempo_gasto_min INTEGER DEFAULT 0,
  questoes_total INTEGER DEFAULT 0,
  questoes_certas INTEGER DEFAULT 0,
  nota_objetiva REAL,
  nota_discursiva REAL,
  atingiu_corte INTEGER,
  diagnostico TEXT,
  UNIQUE(data_avaliacao, tipo, tema_ou_prova)
)
```
