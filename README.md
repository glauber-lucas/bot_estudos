# Starter Pack TJ-SP 2026/2027 — Escrevente Técnico Judiciário (Vunesp)

Branch pronta do **Coach de Estudos Adaptativo** configurada com todo o conhecimento estrutural do **Edital nº 02/2026 do TJ-SP (prova em 14/03/2027)** — mantendo **zero dados pessoais** no repositório (cada aluno começa zerado em 2 minutos).

---

## Comece em 2 Minutos

1. Clone esta branch (ou baixe o ZIP da branch `tjsp-2026`):
   ```bash
   git clone -b tjsp-2026 <URL-do-repositorio>
   ```
2. Abra a pasta no **Google Antigravity** (ou **OpenBot**) e envie:
   ```text
   Oi, quero começar meus estudos para o TJ-SP.
   ```
3. Responda apenas às **3 perguntas do Mini-Onboarding** (RAJ/Comarca + cota, nível + carga horária e restrições/NotebookLM).
4. O agente gera automaticamente o seu ambiente local zerado (`perfil-ativo.md`, `cronograma-tjsp.md`, `plano-notebooklm-tjsp.md`, `painel-tjsp.md` e os 4 CSVs em `dados-tjsp/`) e já inicia o 1º Sprint.

---

## O Que Vem Pronto na Pasta `pack-tjsp-2026/`

| Arquivo | Conteúdo Técnico Reutilizável (100% Impessoal) |
| :--- | :--- |
| [guia-edital-2026.md](pack-tjsp-2026/guia-edital-2026.md) | Regras do Edital nº 02/2026 (70q + Redação eliminatória, 2ª a 10ª RAJ), atualizações críticas (**LC 1.441/2026** e **STF ADIs 7156/7236**), histórico de notas de corte (2014–2025) e sequência de provas antigas com lista do que pular |
| [matriz-tjsp-zerada.csv](pack-tjsp-2026/matriz-tjsp-zerada.csv) | Matriz verticalizada oficial com os **25 microtópicos** do Anexo VIII (incluindo LC 1.441/2026 e ADIs STF 2026), todos zerados (`Pendente`) |
| [microtopicos-tjsp-zerados.csv](pack-tjsp-2026/microtopicos-tjsp-zerados.csv) | Mapa granular com **152 micro-unidades reais do edital** (zeradas) para rotação anti-repetição e cobertura completa sem buracos cegos |
| [cronograma-base-tjsp.md](pack-tjsp-2026/cronograma-base-tjsp.md) | Tabela oficial de pesos (70 questões + Redação), 3 pilares do método (Engenharia Reversa Vunesp, NotebookLM, Mini-Simulado Semanal) e grade semanal de referência |
| [plano-notebooklm-base-tjsp.md](pack-tjsp-2026/plano-notebooklm-base-tjsp.md) | Arquitetura em **5 Cadernos e 19 Episódios** para tempos mortos + prompts prontos (*Modo 1 Deslocamento* e *Modo 2 Academia*) |
| [radar-pegadinhas-vunesp.md](pack-tjsp-2026/radar-pegadinhas-vunesp.md) | Guia condensado das pegadinhas clássicas e trocas literais da Vunesp por tópico (`LP`, `DC`, `DA`, `DP`, `DPP`, `DPC`, `LI/NC`, `INF`, `RLM`, `MAT`, `ATU`) |

---

## Rotina Diária, Motor Anti-Repetição e Privacidade

- **Ciclo de Sono (`1 New Conversation = 1 ciclo de sono`):** abra uma conversa nova ao iniciar seu ciclo de estudos. O motor em `scripts/briefing_diario.py` calcula dinamicamente sua média ponderada (base 70q), cobertura granular de micro-unidades, revisões espaçadas vencidas (`+1d / +3d / +7d / +15d`), provas completas e saldo semanal nos **Formatos A, B, C e D**.
- **Motor Anti-Repetição & Padrão Real Vunesp:** antes de cada sprint ou mini-simulado, `scripts/planejar_sprint.py` e o guia [guia-engenharia-questoes-vunesp.md](.agents/skills/modelo-estudo-adaptativo/references/guia-engenharia-questoes-vunesp.md) garantem rotação das 152 micro-unidades com cooldown, alternância entre **Modo Misto** (inéditas + frias sem cola) e **Modo Frio-Primeiro** (revisões), cotas de arquétipos Vunesp (casos hipotéticos com personagens em Direito, texto curto inédito ancorando LP, multi-etapa em Matemática, rastreamento passo a passo em Informática), distratores simétricos e trava anti-spoiler de provas antigas.
- **Provas Antigas Vunesp:** baixe os PDFs oficiais diretamente da Vunesp/TJ-SP e salve em `provas-tjsp/`.
- **Privacidade garantida pelo `.gitignore`:** todos os arquivos gerados para você (`perfil-ativo.md`, `dados-tjsp/`, `painel-tjsp.md`, `cronograma-tjsp.md`, `plano-notebooklm-tjsp.md`, `fontes-audio-tjsp/`, `provas-tjsp/`) são bloqueados pelo `.gitignore` e nunca sobem para esta branch pública.
- **Sync entre Celular e PC (opcional):** se quiser estudar pelo **Antigravity Remote** no celular, crie um repositório privado ou uma branch pessoal isolada (`pessoal/tjsp`) conforme o `AGENTS.md`.
