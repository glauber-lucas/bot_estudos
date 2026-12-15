# Plano Base NotebookLM: Áudios para Tempos Mortos (TJ-SP · Edital nº 02/2026)

> **Objetivo:** Transformar deslocamentos, trânsito, caminhadas e academia em **+4h a +6h semanais extras** de exposição ativa à letra da lei e às pegadinhas da Vunesp, com **zero perda de tempo de cadeira**.

---

## 1. Triagem: O Que Entra vs. O Que é Proibido em Áudio

* **LIBERADO em Áudio (100% verbal, normativo e cheio de prazos/contrastes):**
  1. **Direito Constitucional** (`DC-01`, `DC-02`)
  2. **Direito Penal** (`DP-01`, `DP-02`)
  3. **Direito Administrativo** (`DA-01`, `DA-02`)
  4. **Direito Processual Penal e Processo Civil** (`DPP-01`, `DPP-02`, `DPC-01`, `DPC-02`)
  5. **Legislação Interna e Normas da Corregedoria** (`NC-01`, `NC-02`, `LI-01`, `LI-02`)
  6. **Estatuto da Pessoa com Deficiência** (`ATU-01`)
* **PROIBIDO em Áudio (fica 100% nos Sprints de cadeira com tela/papel):**
  * Matemática (`MAT-01`, `MAT-02`), Raciocínio Lógico (`RLM-01`, `RLM-02`), Excel/fórmulas/atalhos visuais (`INF-01`, `INF-02`) e Crase/Pontuação visual (`LP-03`).

---

## 2. Arquitetura dos 5 Cadernos e 19 Episódios

Nunca misture todas as disciplinas num único caderno. Crie **5 cadernos separados** no NotebookLM e gere **1 áudio por episódio (12 a 18 min)** selecionando apenas a fonte daquele episódio:

| Caderno no NotebookLM | Episódios de Áudio (12 a 18 min cada) | Melhor momento de uso |
| :--- | :--- | :--- |
| **1. Constitucional & PcD** | **Ep. 1:** `DC-01` — Art. 5º da CF/88 (Incisos campeões Vunesp + Remédios Constitucionais)<br>**Ep. 2:** `DC-01` — Direitos Sociais e Nacionalidade (Arts. 6º ao 13: Nato vs. Naturalizado)<br>**Ep. 3:** `DC-02` — Administração Pública na CF (Arts. 37 ao 41 + Art. 92)<br>**Ep. 4:** `ATU-01` — Estatuto da Pessoa com Deficiência (Lei nº 13.146/15, Arts. 1º ao 13 e 34 ao 38) | Deslocamento / Trânsito |
| **2. Direito Penal TJ-SP** | **Ep. 5:** `DP-01` — Crimes contra a Fé Pública (Moeda falsa, Falsidade documental vs. Ideológica, Certidões)<br>**Ep. 6:** `DP-02` — Peculato, Concussão, Corrupção Passiva/Ativa e Prevaricação<br>**Ep. 7:** `DP-02` — Crimes de particulares e contra a Administração da Justiça (Arts. 328 a 359) | Trânsito ou Academia (casos práticos) |
| **3. Administrativo SP** | **Ep. 8:** `DA-01` — Lei 10.261/68: Posse, Exercício, Reintegração, Reversão e Aproveitamento<br>**Ep. 9:** `DA-01` — Lei 10.261/68: Deveres, Proibições, Penalidades (Suspensão vs. Demissão) e Prescrição<br>**Ep. 10:** `DA-02` — Improbidade Administrativa (Lei 8.429/92 + Lei 14.230/21 + ADIs 7156/7236 STF 2026: dolo, Art. 11 e prescrição de 8 anos) | Academia (Quiz de prazos) ou Trânsito |
| **4. Processo Penal & Civil** | **Ep. 11:** `DPP-01` — CPP: Juiz, MP, Acusado/Defensor, Auxiliares, Citações e Intimações (Arts. 251–274 e 351–372)<br>**Ep. 12:** `DPP-02` — CPP: Processos, Nulidades, Recursos + JECRIM (Lei 9.099/95, Arts. 60–83, 88 e 89)<br>**Ep. 13:** `DPC-01` — CPC: Impedimento vs. Suspeição, Atos Processuais e Contagem de Prazos<br>**Ep. 14:** `DPC-02` — CPC: Tutela Provisória, Procedimento Comum, Recursos Cíveis e Juizados (Leis 9.099 e 12.153) | Trânsito (pré-estudo antes da lei seca) |
| **5. Legislação Interna & NSCGJ** | **Ep. 15:** `NC-01` — NSCGJ: Função Correicional e Ofícios de Justiça (Tomo I, Cap. II e Cap. III Seções I–VII)<br>**Ep. 16:** `NC-01` — NSCGJ: Mandados, Cartas, Atendimento e Escrituração (Cap. III Seções VIII–XIX)<br>**Ep. 17:** `NC-02` — NSCGJ: Processo Eletrônico (Cap. XI, Seções I–VII)<br>**Ep. 18:** `LI-01` — Res. TJSP nº 850/2021 (Teletrabalho) + Res. TJSP nº 963/2025 (Sistema eproc)<br>**Ep. 19:** `LI-02` — LC nº 1.111/2010 atualizada pela LC nº 1.441/2026 (AQ) + Regimento Interno TJSP | Trânsito + Academia (revisão contínua) |

---

## 3. Prompts Prontos para Colar no NotebookLM ("Personalizar Áudio")

Nunca clique apenas em *"Gerar"* no modo automático. Clique em **Personalizar (Customize)** no *Resumo em Áudio (Audio Overview)* e cole um dos dois prompts abaixo:

### Modo 1: Carro / Trânsito (Casos Práticos + Contraste de Pegadinhas)

```text
Falem em português do Brasil, direto ao ponto, sem introduções genéricas. Este áudio é para um candidato a Escrevente do TJ-SP (banca Vunesp). Expliquem exclusivamente os artigos da fonte usando exemplos rápidos da rotina de um fórum. Dêem foco total em: (1) diferenciar conceitos parecidos que a Vunesp troca nas alternativas, (2) destacar prazos exatos em dias, meses ou anos, e (3) alertar sempre que houver palavras como "salvo", "vedado", "exclusivamente" ou "independentemente". Não inventem regras nem usem doutrina fora do texto enviado.
```

### Modo 2: Academia / Caminhada (Pingue-Pongue de Quiz Oral)

```text
Falem em português do Brasil em ritmo dinâmico de treino de perguntas e respostas para a prova da Vunesp (Escrevente TJ-SP). Um apresentador lança uma afirmação curta estilo pegadinha da Vunesp sobre os artigos da fonte ("Certo ou errado: ...?"), faz uma breve pausa, e o outro apresentador corrige direto na lata dizendo onde está a troca de palavras ou de prazo e qual é a regra literal correta. Cubram o máximo possível de artigos e exceções da fonte sem enrolação.
```
