#!/usr/bin/env python3
"""Planejador determinístico anti-repetição e registrador de micro-unidades (Multi-Slug · Padrão Vunesp TJ-SP).

Lê automaticamente o `<slug>` em `perfil-ativo.md` (ou usa `--slug`) e opera sobre
`dados-<slug>/microtopicos.csv`, `dados-<slug>/banco-aplicadas.csv` e `dados-<slug>/sessoes.csv`.

Uso:
  python3 scripts/planejar_sprint.py DP-02
  python3 scripts/planejar_sprint.py MAT-01,MAT-02 --qtd 8 --modo auto
  python3 scripts/planejar_sprint.py --simulado --qtd 20
  python3 scripts/planejar_sprint.py --registrar --data 2026-12-16 --sprint "16/12 · Sprint 1/9 · DP-02" --modo misto --itens '[...]'
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
import re
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

BRT = timezone(timedelta(hours=-3))

MICRO_FIELDS = [
    "codigo_topico",
    "codigo_micro",
    "subtema_ou_artigos",
    "peso_vunesp",
    "vezes_cobrado",
    "questoes_feitas",
    "acertos",
    "taxa_pct",
    "ultima_vez",
    "cooldown_ate",
    "status_cobertura",
]

BANCO_FIELDS = [
    "data",
    "sprint",
    "codigo_topico",
    "codigo_micro",
    "modo",
    "arquetipo_vunesp",
    "nucleo_cobrado",
    "gabarito",
    "acertou",
]

PESO_RANK = {"Alto": 0, "Médio-Alto": 1, "Médio": 2}


def detect_slug(root: Path, slug_override: str | None = None) -> str:
    if slug_override:
        return slug_override.strip()
    perfil = root / "perfil-ativo.md"
    if perfil.exists():
        text = perfil.read_text(encoding="utf-8", errors="ignore")
        m = re.search(r"slug[^:\n]*:\s*`?([a-zA-Z0-9_-]+)`?", text, flags=re.IGNORECASE)
        if m:
            return m.group(1).strip()
    for p in sorted(root.glob("dados-*")):
        if p.is_dir():
            return p.name.replace("dados-", "", 1)
    return "tjsp"


def read_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def parse_date(val: str) -> date | None:
    val = (val or "").strip()
    if not val:
        return None
    try:
        return date.fromisoformat(val[:10])
    except ValueError:
        return None


def get_block_type(topicos: list[str]) -> str:
    if len(topicos) == 1:
        t0 = topicos[0].upper()
        if t0 in ("INF-01", "INF-02", "RLM-01", "RLM-02"):
            return t0
    t0 = topicos[0].upper()
    if t0.startswith("LP"):
        return "LP"
    if t0.startswith(("DC", "DA", "DP", "DPP", "DPC", "LI", "NC")):
        return "DIREITO"
    if t0.startswith("MAT"):
        return "MAT"
    if t0.startswith("RLM"):
        return "RLM"
    if t0.startswith("INF"):
        return "INF"
    if t0.startswith("ATU"):
        return "ATU"
    return "GERAL"


def archetype_plan(block_type: str, qtd: int) -> tuple[list[str], list[str]]:
    """Retorna (lista de arquétipos por slot, regras obrigatórias da disciplina)."""
    if block_type == "DIREITO":
        base = [
            "caso_hipotetico_personagens",
            "caso_hipotetico_personagens",
            "caso_hipotetico_personagens",
            "caso_hipotetico_personagens",
            "caso_hipotetico_personagens",
            "literal_paragrafo_excecao",
            "literal_comparativo",
            "comando_invertido_ou_complemento",
        ]
        rules = [
            "Mínimo 5/8 CASOS HIPOTÉTICOS concretos com personagens, datas, valores ou atos (padrão Vunesp TJ-SP).",
            "Explorar parágrafos, exceções e consequências práticas — nunca ficar só no caput óbvio.",
            "Distratores simétricos em tamanho usando trocas cirúrgicas (exonerado↔sem efeito, suspende↔interrompe, prazo vizinho).",
            "TRAVA ANTI-SPOILER: proibido copiar ou parafrasear questões de provas reais antigas ainda não realizadas pelo aluno.",
        ]
    elif block_type == "LP":
        base = [
            "texto_compreensao_ou_inferencia",
            "texto_lacunas_triplas_regencia_crase",
            "texto_vocabulario_ou_sentido_figurado",
            "texto_pontuacao_funcao_equivalente",
            "texto_conectivos_ou_reescrita",
            "gramatica_concordancia_regencia_colocacao",
            "gramatica_verbos_derivados_ou_pronomes",
            "gramatica_concordancia_nominal_pegadinha",
        ]
        rules = [
            "Abrir o Tiro com 1 TEXTO CURTO INÉDITO (12–18 linhas, estilo editorial/crônica/notícia de ciência, cultura ou sociedade — proibido usar 'o escrevente/o cartório' em todas as frases).",
            "Ancorar 4 a 5 questões diretamente em passagens desse texto.",
            "Incluir pelo menos 1 questão de preenchimento de lacunas triplas e 1 de função equivalente de vírgula ou combinação concordância+regência+colocação.",
            "TRAVA ANTI-SPOILER: proibido copiar textos ou questões de provas reais antigas ainda não realizadas pelo aluno.",
        ]
    elif block_type == "MAT":
        base = [
            "multietapa_razao_ou_conjuntos",
            "multietapa_porcentagem_taxa_diaria",
            "multietapa_geometria_figura_composta",
            "multietapa_media_sequencial",
            "multietapa_equacao_ou_sistema",
            "direto_regra_de_tres_composta",
            "direto_pitagoras_ou_volume",
            "direto_juros_ou_mmc_mdc",
        ]
        rules = [
            "Mínimo 5/8 problemas MULTI-ETAPA combinando 2 conceitos (ex.: razão+interseção, área remanescente, média sequencial).",
            "Variar o comando final no padrão Vunesp ('algarismo das unidades', 'diferença entre', 'perímetro restante').",
            "Validar passo a passo toda aritmética antes de publicar (zero erro de conta no gabarito).",
            "TRAVA ANTI-SPOILER: proibido copiar enunciados de provas reais antigas ainda não realizadas pelo aluno.",
        ]
    elif block_type == "RLM-01":
        base = [
            "negacao_condicional_antecedente_composto",
            "tabela_verdade_condicional_falsa",
            "equivalencia_contrapositiva_ou_neymar",
            "negacao_de_morgan_composta",
            "quantificadores_negacao_equivalencia",
            "bicondicional_e_ou_exclusivo",
            "argumentacao_silogismo_encadeado",
            "deducao_valores_logicos_multiplos",
        ]
        rules = [
            "Combinar proposições compostas (ex.: condicional com 'ou' no antecedente, dedução quando p→~q é falsa).",
            "Validar tabela-verdade completa antes de publicar.",
            "TRAVA ANTI-SPOILER: proibido copiar questões de provas reais antigas ainda não realizadas pelo aluno.",
        ]
    elif block_type in ("RLM-02", "RLM"):
        base = [
            "sequencia_digitos_ou_intercalada",
            "mesa_circular_restricoes",
            "verdades_mentiras_ranking",
            "associacao_logica_matriz_numerica",
            "diagramas_venn_quantificadores",
            "sequencia_ciclica_ou_figural",
            "argumentacao_silogismo_encadeado",
            "casa_dos_pombos_ou_deducao",
        ]
        rules = [
            "Incluir puzzles reais Vunesp (mesa circular com esquerda/direita, verdades/mentiras com posições, sequência por dígitos ou intercalada, associação com restrições numéricas).",
            "Validar unicidade da solução antes de publicar.",
            "TRAVA ANTI-SPOILER: proibido copiar puzzles de provas reais antigas ainda não realizadas pelo aluno.",
        ]
    elif block_type == "INF-01":
        base = [
            "rastreamento_word_cliques_formatacao",
            "rastreamento_excel_procv_referencia_mista",
            "rastreamento_excel_se_maior_menor",
            "cenario_windows_busca_curinga_arquivos",
            "operacional_word_listas_tabelas_revisao",
            "operacional_excel_graficos_filtros_macros",
            "cenario_windows_arrastar_atalhos",
            "rastreamento_excel_ordenacao_ou_soma",
        ]
        rules = [
            "Mínimo 4/8 questões de RASTREAMENTO PASSO A PASSO (sequência numerada de ações no Word 365, mini-planilha Excel com arraste de referência mista/fórmula aninhada, busca curinga no Windows 11).",
            "Simular exatamente o estado final de cada célula/palavra/arquivo antes de fechar o gabarito.",
            "TRAVA ANTI-SPOILER: proibido copiar planilhas/enunciados de provas reais antigas ainda não realizadas pelo aluno.",
        ]
    elif block_type in ("INF-02", "INF"):
        base = [
            "rastreamento_email_responder_todos_cco",
            "cenario_onedrive_sincronizacao_espaco",
            "operacional_google_operadores_busca",
            "operacional_teams_mencoes_canais_reunioes",
            "cenario_email_anexos_protocolos",
            "operacional_navegador_cookies_atalhos",
            "cenario_onedrive_compartilhamento_permissoes",
            "cenario_teams_onedrive_vs_sharepoint",
        ]
        rules = [
            "Incluir rastreamento de cadeia de e-mails com Cco + Responder a Todos, operadores avançados de busca, comportamento de Arquivos Sob Demanda do OneDrive e cenários reais de Teams.",
            "Validar contagem exata de e-mails/permissões antes de fechar o gabarito.",
            "TRAVA ANTI-SPOILER: proibido copiar enunciados de provas reais antigas ainda não realizadas pelo aluno.",
        ]
    elif block_type == "ATU":
        base = [
            "caso_hipotetico_longo_pcd_curatela_direitos",
            "caso_hipotetico_pcd_avaliacao_barreiras",
            "caso_hipotetico_pcd_trabalho_discriminacao",
            "literal_pcd_prioridade_acompanhante",
            "noticia_atualidade_economia_tributos",
            "noticia_atualidade_geopolitica",
            "noticia_atualidade_tecnologia_seguranca",
            "noticia_atualidade_politicas_publicas",
        ]
        rules = [
            "No Estatuto PCD, construir casos hipotéticos integrando múltiplos artigos (ex.: curatela + adoção + atendimento prioritário + pesquisa científica).",
            "Nas atualidades, usar texto-base jornalístico curto seguido de pergunta factual objetiva.",
        ]
    else:
        base = ["caso_hipotetico_personagens"] * 4 + ["literal_comparativo"] * 4
        rules = ["Alternar contextos e evitar distratores caricatos."]

    if qtd <= len(base):
        return base[:qtd], rules
    extended = (base * ((qtd // len(base)) + 1))[:qtd]
    return extended, rules


def balanced_answer_budget(qtd: int, seed_str: str) -> list[str]:
    letters = ["A", "B", "C", "D", "E"]
    rng = random.Random(hashlib.sha256(seed_str.encode()).hexdigest())
    pool = (letters * ((qtd // 5) + 1))[:qtd]
    if qtd % 5:
        extra = rng.sample(letters, qtd % 5)
        pool = (letters * (qtd // 5)) + extra
    rng.shuffle(pool)
    return pool


def recent_errors_for_topics(topicos: list[str], sessoes: list[dict[str, str]]) -> list[str]:
    found: list[str] = []
    for s in reversed(sessoes):
        top_field = (s.get("codigo_topico") or "").upper()
        if any(t in top_field for t in topicos):
            motivo = (s.get("motivo_principal_erro") or "").strip()
            if motivo and "nenhum erro" not in motivo.lower():
                found.append(f"[{s.get('data_estudo')}] {motivo}")
        if len(found) >= 4:
            break
    return found


def recent_nucleos(topicos: list[str], banco: list[dict[str, str]], hoje: date) -> list[str]:
    cutoff = hoje - timedelta(days=7)
    recent: list[str] = []
    for b in reversed(banco):
        if b.get("codigo_topico") not in topicos:
            continue
        if b.get("modo") == "historico":
            continue
        dt = parse_date(b.get("data", ""))
        if dt and dt >= cutoff:
            recent.append(f"{b.get('codigo_micro')}: {b.get('nucleo_cobrado')}")
        if len(recent) >= 12:
            break
    return recent


def resolve_micro_path(root: Path, dados_dir: Path) -> Path:
    micro_path = dados_dir / "microtopicos.csv"
    if micro_path.exists():
        return micro_path
    starter = root / "pack-tjsp-2026" / "microtopicos-tjsp-zerados.csv"
    if starter.exists():
        return starter
    return micro_path


def plan_sprint(
    root: Path,
    dados_dir: Path,
    topicos: list[str],
    qtd: int,
    modo_req: str,
    hoje: date,
) -> dict[str, Any]:
    micro_path = resolve_micro_path(root, dados_dir)
    micros = read_csv(micro_path)
    banco = read_csv(dados_dir / "banco-aplicadas.csv")
    sessoes = read_csv(dados_dir / "sessoes.csv")

    pool = [m for m in micros if m["codigo_topico"] in topicos]
    if not pool:
        raise SystemExit(f"Nenhuma micro-unidade encontrada para {topicos} em {micro_path}")

    ineditos: list[dict[str, str]] = []
    frageis: list[dict[str, str]] = []
    vistos_livres: list[dict[str, str]] = []
    em_cooldown: list[dict[str, str]] = []

    for m in pool:
        vezes = int(m["vezes_cobrado"] or 0)
        cd = parse_date(m["cooldown_ate"])
        taxa = float(m["taxa_pct"] or 0.0)
        status = m["status_cobertura"]

        if vezes == 0:
            ineditos.append(m)
        elif status == "Fragil" or taxa < 70.0:
            frageis.append(m)
        elif cd and cd > hoje:
            em_cooldown.append(m)
        else:
            vistos_livres.append(m)

    ineditos.sort(key=lambda x: (PESO_RANK.get(x["peso_vunesp"], 9), x["codigo_micro"]))
    frageis.sort(key=lambda x: (float(x["taxa_pct"] or 0.0), x["ultima_vez"] or "0000-00-00"))
    vistos_livres.sort(key=lambda x: (x["ultima_vez"] or "0000-00-00", int(x["vezes_cobrado"] or 0)))
    em_cooldown.sort(key=lambda x: (x["cooldown_ate"] or "9999-99-99", int(x["vezes_cobrado"] or 0)))

    total_micros = len(pool)
    cobertos = total_micros - len(ineditos)
    cobertura_pct = round((cobertos / total_micros) * 100.0, 1) if total_micros else 0.0

    if modo_req == "auto":
        if len(ineditos) >= 2 or cobertura_pct < 60.0:
            modo = "misto"
        else:
            modo = "frio"
    else:
        modo = modo_req

    slots: list[dict[str, Any]] = []
    used_codes: set[str] = set()

    def push_slot(item: dict[str, str], papel: str, sem_cola: bool, nota: str = "") -> None:
        used_codes.add(item["codigo_micro"])
        slots.append({
            "codigo_topico": item["codigo_topico"],
            "codigo_micro": item["codigo_micro"],
            "subtema": item["subtema_ou_artigos"],
            "papel": papel,
            "sem_cola_passo2": sem_cola,
            "vezes_anterior": int(item["vezes_cobrado"] or 0),
            "taxa_anterior": float(item["taxa_pct"] or 0.0),
            "nota": nota,
        })

    if modo == "misto":
        alvo_inedito = min(len(ineditos), max(1, qtd - 3))
        alvo_resgate = min(len(frageis), 2)
        alvo_frio = max(0, qtd - alvo_inedito - alvo_resgate)

        for item in ineditos[:alvo_inedito]:
            push_slot(item, "INEDITO", False, "Cobrir no Passo 2 em formato lei seca/regra pura (sem copiar alternativas).")

        for item in vistos_livres:
            if len([s for s in slots if s["papel"] == "FRIO"]) >= alvo_frio:
                break
            if item["codigo_micro"] not in used_codes:
                push_slot(item, "FRIO", True, "NÃO INCLUIR NA COLA DO PASSO 2 (evocação real).")

        for item in frageis[:alvo_resgate]:
            if item["codigo_micro"] not in used_codes and len(slots) < qtd:
                push_slot(item, "RESGATE_ERRO", True, "NÃO INCLUIR NA COLA DO PASSO 2; exigir NOVO cenário hipotético.")

    elif modo == "frio":
        for item in ineditos[: min(len(ineditos), 2)]:
            push_slot(item, "FRIO_INEDITO", True, "Sem cola prévia — testar inferência/base e ensinar na correção se errar.")
        for item in frageis[: min(len(frageis), 2)]:
            if item["codigo_micro"] not in used_codes and len(slots) < qtd:
                push_slot(item, "FRIO_RESGATE", True, "Resgate a frio em NOVO cenário hipotético.")
        for item in vistos_livres:
            if len(slots) >= qtd:
                break
            if item["codigo_micro"] not in used_codes:
                push_slot(item, "FRIO_RETENCAO", True, "Retenção espaçada a frio.")

    else:
        for item in frageis[: min(len(frageis), 4)]:
            push_slot(item, "RESGATE_ERRO", True, "Resgate em NOVO cenário hipotético.")
        for item in ineditos[: min(len(ineditos), 2)]:
            if item["codigo_micro"] not in used_codes and len(slots) < qtd:
                push_slot(item, "INEDITO", False, "Expandir cobertura do tópico.")
        for item in vistos_livres:
            if len(slots) >= qtd:
                break
            if item["codigo_micro"] not in used_codes:
                push_slot(item, "FRIO_RETENCAO", True, "Retenção espaçada.")

    fallback_order = [
        (ineditos, "INEDITO", modo == "frio", "Completar cota com subtema inédito."),
        (vistos_livres, "FRIO_RETENCAO", True, "NÃO INCLUIR NA COLA DO PASSO 2."),
        (frageis, "RESGATE_ERRO", True, "Novo cenário/ângulo diferente do erro anterior."),
        (em_cooldown, "SUBANGULO_COOLDOWN", True, "Micro em cooldown reutilizada por falta de alternativas: OBRIGATÓRIO cobrar inciso/parágrafo/ângulo DIFERENTE do histórico!"),
    ]
    for bucket, papel, sem_cola, nota in fallback_order:
        for item in bucket:
            if len(slots) >= qtd:
                break
            if item["codigo_micro"] not in used_codes:
                push_slot(item, papel, sem_cola, nota)

    if len(slots) < qtd:
        extra_candidates = ineditos + frageis + vistos_livres + em_cooldown
        idx = 0
        while len(slots) < qtd and extra_candidates:
            item = extra_candidates[idx % len(extra_candidates)]
            idx += 1
            slots.append({
                "codigo_topico": item["codigo_topico"],
                "codigo_micro": item["codigo_micro"],
                "subtema": item["subtema_ou_artigos"],
                "papel": "SEGUNDO_ANGULO",
                "sem_cola_passo2": (modo == "frio") or (int(item["vezes_cobrado"] or 0) > 0),
                "vezes_anterior": int(item["vezes_cobrado"] or 0),
                "taxa_anterior": float(item["taxa_pct"] or 0.0),
                "nota": "2ª questão nesta micro-unidade: OBRIGATÓRIO cobrar outro artigo/exceção/formato.",
            })

    block_type = get_block_type(topicos)
    archetypes, rules = archetype_plan(block_type, qtd)
    seed = f"{hoje.isoformat()}-{','.join(topicos)}-{len(banco)}"
    gabaritos = balanced_answer_budget(qtd, seed)

    for i, s in enumerate(slots):
        s["questao"] = i + 1
        s["arquetipo_vunesp"] = archetypes[i]
        s["gabarito_sugerido"] = gabaritos[i]

    blacklist = [
        {
            "codigo_micro": m["codigo_micro"],
            "cooldown_ate": m["cooldown_ate"],
            "vezes": int(m["vezes_cobrado"] or 0),
            "subtema": m["subtema_ou_artigos"],
        }
        for m in em_cooldown
        if m["codigo_micro"] not in {s["codigo_micro"] for s in slots}
    ]

    return {
        "data": hoje.isoformat(),
        "topicos": topicos,
        "bloco_tipo": block_type,
        "modo_sprint": modo,
        "cobertura_micro": {
            "cobertos": cobertos,
            "total": total_micros,
            "pct": cobertura_pct,
            "ineditos_restantes": len(ineditos),
            "em_cooldown": len(em_cooldown),
            "frageis": len(frageis),
        },
        "slots": slots,
        "blacklist_cooldown": blacklist,
        "erros_recentes_topico": recent_errors_for_topics(topicos, sessoes),
        "nucleos_recentes_7d": recent_nucleos(topicos, banco, hoje),
        "regras_vunesp": rules,
    }


def plan_simulado(root: Path, dados_dir: Path, qtd: int, hoje: date) -> dict[str, Any]:
    """Monta blueprint cumulativo alternando disciplinas a cada 4 questões."""
    micros = read_csv(resolve_micro_path(root, dados_dir))
    q1 = max(4, round(qtd * 0.25))
    q2 = max(4, round(qtd * 0.20))
    q3 = max(4, round(qtd * 0.15))
    q4 = max(4, round(qtd * 0.15))
    q5 = max(4, qtd - (q1 + q2 + q3 + q4))
    grupos = [
        (["LP-01", "LP-02", "LP-03"], q1),
        (["DC-01", "DC-02", "DA-01", "DA-02"], q2),
        (["DP-01", "DP-02", "DPP-01", "DPP-02"], q3),
        (["DPC-01", "DPC-02", "LI-01", "LI-02", "NC-01", "NC-02"], q4),
        (["INF-01", "INF-02", "MAT-01", "MAT-02", "RLM-01", "RLM-02", "ATU-01"], q5),
    ]
    all_slots: list[dict[str, Any]] = []
    q_num = 1
    for tops, sub_qtd in grupos:
        if sub_qtd <= 0:
            continue
        sub = plan_sprint(root, dados_dir, tops, sub_qtd, "frio", hoje)
        for s in sub["slots"]:
            s["questao"] = q_num
            q_num += 1
            all_slots.append(s)
    return {
        "data": hoje.isoformat(),
        "tipo": "MINI_SIMULADO_CUMULATIVO",
        "modo_sprint": "frio",
        "total_questoes": len(all_slots),
        "total_micros_edital": len(micros),
        "slots": all_slots,
    }


def register_results(
    root: Path,
    dados_dir: Path,
    data_str: str,
    sprint_name: str,
    modo: str,
    itens_json: str,
) -> dict[str, Any]:
    itens = json.loads(itens_json)
    if not isinstance(itens, list) or not itens:
        raise SystemExit("--itens deve ser um array JSON não vazio")

    hoje = parse_date(data_str) or datetime.now(BRT).date()
    micro_path = dados_dir / "microtopicos.csv"
    banco_path = dados_dir / "banco-aplicadas.csv"

    # Se dados-<slug>/microtopicos.csv ainda não existir, copia do starter pack zerado
    if not micro_path.exists():
        starter = root / "pack-tjsp-2026" / "microtopicos-tjsp-zerados.csv"
        if starter.exists():
            write_csv(micro_path, MICRO_FIELDS, read_csv(starter))

    micros = read_csv(micro_path)
    banco = read_csv(banco_path)
    by_micro = {m["codigo_micro"]: m for m in micros}

    last_hit: dict[str, str] = {}
    for b in banco:
        last_hit[b["codigo_micro"]] = b.get("acertou", "")

    novas_linhas: list[dict[str, str]] = []
    atualizados: list[str] = []

    for it in itens:
        cod_micro = str(it["micro"]).strip()
        cod_top = str(it.get("topico") or cod_micro.split(".")[0]).strip()
        acertou = 1 if int(it["acertou"]) else 0
        arq = str(it.get("arquetipo") or "padrao").strip()
        nucleo = str(it.get("nucleo") or "").strip()
        gab = str(it.get("gabarito") or "-").strip().upper()

        novas_linhas.append({
            "data": hoje.isoformat(),
            "sprint": sprint_name,
            "codigo_topico": cod_top,
            "codigo_micro": cod_micro,
            "modo": modo,
            "arquetipo_vunesp": arq,
            "nucleo_cobrado": nucleo,
            "gabarito": gab,
            "acertou": str(acertou),
        })

        if cod_micro in by_micro:
            m = by_micro[cod_micro]
            prev_ok = last_hit.get(cod_micro) == "1"
            vezes = int(m["vezes_cobrado"] or 0) + 1
            qf = int(m["questoes_feitas"] or 0) + 1
            ac = int(m["acertos"] or 0) + acertou
            taxa = round((ac / qf) * 100.0, 1)

            if acertou == 1:
                cd_days = 10 if prev_ok else 4
                cd_str = (hoje + timedelta(days=cd_days)).isoformat()
                status = "Cooldown" if taxa >= 70.0 else "Fragil"
            else:
                cd_str = ""
                status = "Fragil"

            m["vezes_cobrado"] = str(vezes)
            m["questoes_feitas"] = str(qf)
            m["acertos"] = str(ac)
            m["taxa_pct"] = f"{taxa:.1f}"
            m["ultima_vez"] = hoje.isoformat()
            m["cooldown_ate"] = cd_str
            m["status_cobertura"] = status
            last_hit[cod_micro] = str(acertou)
            atualizados.append(f"{cod_micro} ({status}, cd={cd_str or 'sem'})")

    banco.extend(novas_linhas)
    write_csv(banco_path, BANCO_FIELDS, banco)
    if micros:
        write_csv(micro_path, MICRO_FIELDS, micros)
    return {"registradas": len(novas_linhas), "micros_atualizadas": atualizados}


def render_plan_markdown(plan: dict[str, Any]) -> str:
    lines: list[str] = []
    if plan.get("tipo") == "MINI_SIMULADO_CUMULATIVO":
        lines.append(f"# Blueprint Mini-Simulado Cumulativo — {plan['data']} ({plan['total_questoes']}q · Modo Frio)")
        for s in plan["slots"]:
            lines.append(
                f"- **Q{s['questao']:02d} [{s['codigo_micro']}]** ({s['papel']} · `{s['arquetipo_vunesp']}` · Gab: `{s['gabarito_sugerido']}`): {s['subtema']}"
            )
        return "\n".join(lines)

    cov = plan["cobertura_micro"]
    modo_label = (
        "MISTO (Passo 2 só nos INÉDITOS; slots marcados [SEM COLA] vão a frio)"
        if plan["modo_sprint"] == "misto"
        else ("FRIO-PRIMEIRO (sem Radar/Passo 2 antes; entregar Lei Seca apenas dos erros após corrigir)"
              if plan["modo_sprint"] == "frio"
              else "RESGATE (foco em erros com novos cenários)")
    )
    lines.append(f"# Blueprint Anti-Repetição — {', '.join(plan['topicos'])} ({plan['data']})")
    lines.append(f"- **Modo recomendado:** `{plan['modo_sprint'].upper()}` — {modo_label}")
    lines.append(
        f"- **Cobertura granular:** **{cov['cobertos']}/{cov['total']}** micro-unidades ({cov['pct']}%) | "
        f"Inéditos: **{cov['ineditos_restantes']}** | Frágeis: **{cov['frageis']}** | Em cooldown: **{cov['em_cooldown']}**"
    )
    lines.append("")
    lines.append("## Alocação Obrigatória dos Slots")
    for s in plan["slots"]:
        cola_tag = "❄️ [SEM COLA NO PASSO 2]" if s["sem_cola_passo2"] else "📖 [PASSO 2 PERMITIDO - SEM COPIAR ALTERNATIVAS]"
        lines.append(
            f"- **Q{s['questao']} · `{s['codigo_micro']}`** ({s['papel']} · {cola_tag} · Arq: `{s['arquetipo_vunesp']}` · Gab: `{s['gabarito_sugerido']}`)"
        )
        lines.append(f"  - Tema/Artigos: {s['subtema']}")
        if s["nota"]:
            lines.append(f"  - Diretriz: {s['nota']}")

    lines.append("")
    lines.append("## Blacklist da Rodada (Em Cooldown — Proibido Repetir)")
    if plan["blacklist_cooldown"]:
        for b in plan["blacklist_cooldown"]:
            lines.append(f"- 🚫 `{b['codigo_micro']}` (até {b['cooldown_ate']}, já cobrado {b['vezes']}x): {b['subtema']}")
    else:
        lines.append("- Nenhuma micro-unidade em cooldown fora da alocação.")

    if plan["erros_recentes_topico"]:
        lines.append("")
        lines.append("## Erros Recentes do Tópico (Usar apenas nos slots RESGATE com novo cenário)")
        for e in plan["erros_recentes_topico"]:
            lines.append(f"- {e}")

    if plan["nucleos_recentes_7d"]:
        lines.append("")
        lines.append("## Núcleos Aplicados nos Últimos 7 Dias (Não Repetir Enunciado)")
        for n in plan["nucleos_recentes_7d"]:
            lines.append(f"- {n}")

    lines.append("")
    lines.append("## Regras Obrigatórias Padrão Vunesp TJ-SP")
    for r in plan["regras_vunesp"]:
        lines.append(f"- {r}")

    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Planejador anti-repetição de sprints Vunesp TJ-SP (multi-slug)")
    parser.add_argument("topicos", nargs="?", help="Código(s) do tópico separados por vírgula (ex.: DP-02 ou MAT-01,MAT-02)")
    parser.add_argument("--qtd", type=int, default=8, help="Quantidade de questões (padrão: 8)")
    parser.add_argument("--modo", choices=["auto", "misto", "frio", "resgate"], default="auto")
    parser.add_argument("--data", help="Data de referência YYYY-MM-DD (padrão: hoje BRT)")
    parser.add_argument("--root", default=".", help="Diretório raiz do workspace")
    parser.add_argument("--slug", help="Slug do perfil (padrão: detectado de perfil-ativo.md)")
    parser.add_argument("--simulado", action="store_true", help="Planeja Mini-Simulado Cumulativo misto")
    parser.add_argument("--json", action="store_true", help="Saída em JSON")
    parser.add_argument("--registrar", action="store_true", help="Registra questões aplicadas em banco-aplicadas.csv e atualiza microtopicos.csv")
    parser.add_argument("--sprint", help="Nome do sprint (usado com --registrar)")
    parser.add_argument("--itens", help="JSON array de itens aplicados (usado com --registrar)")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    slug = detect_slug(root, args.slug)
    dados_dir = root / f"dados-{slug}"
    hoje = parse_date(args.data) if args.data else datetime.now(BRT).date()

    if args.registrar:
        if not args.sprint or not args.itens:
            parser.error("--registrar exige --sprint e --itens")
        res = register_results(root, dados_dir, hoje.isoformat(), args.sprint, args.modo, args.itens)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0

    if args.simulado:
        plan = plan_simulado(root, dados_dir, args.qtd if args.qtd != 8 else 20, hoje)
    else:
        if not args.topicos:
            parser.error("Informe o código do tópico (ex.: DP-02) ou use --simulado / --registrar")
        top_list = [t.strip().upper() for t in args.topicos.split(",") if t.strip()]
        plan = plan_sprint(root, dados_dir, top_list, args.qtd, args.modo, hoje)

    if args.json:
        print(json.dumps(plan, ensure_ascii=False, indent=2))
    else:
        print(render_plan_markdown(plan))
    return 0


if __name__ == "__main__":
    sys.exit(main())
