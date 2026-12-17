#!/usr/bin/env python3
"""Diagnostico dinamico de ciclo de sono, metricas e briefing diario.

Le exclusivamente os arquivos do workspace ativo (perfil-ativo.md,
cronograma-<slug>.md, plano-notebooklm-<slug>.md, painel-<slug>.md e
dados-<slug>/*.csv), sem dependencias externas e sem regras fixas de concurso.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import re
import sys
import unicodedata
from pathlib import Path
from typing import Any


WEEKDAYS_PT = [
    "Segunda-feira",
    "Terça-feira",
    "Quarta-feira",
    "Quinta-feira",
    "Sexta-feira",
    "Sábado",
    "Domingo",
]

STOPWORDS = {
    "de",
    "da",
    "do",
    "das",
    "dos",
    "e",
    "ou",
    "em",
    "no",
    "na",
    "nos",
    "nas",
    "com",
    "para",
    "por",
    "ref",
    "no",
    "bloco",
}


def strip_accents(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text or "")
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


def norm_text(text: str) -> str:
    cleaned = strip_accents(text).lower().strip()
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned


def clean_md_cell(text: str) -> str:
    cleaned = re.sub(r"[*_`]", "", text or "").strip()
    return re.sub(r"\s+", " ", cleaned)


def tokenize_meaningful(text: str) -> set[str]:
    no_parens = re.sub(r"\([^)]*\)", " ", norm_text(text))
    tokens = re.findall(r"[a-z0-9]+", no_parens)
    return {t for t in tokens if len(t) >= 3 and t not in STOPWORDS}


def parse_date_flex(value: str) -> dt.date | None:
    raw = (value or "").strip()
    if not raw:
        return None
    for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return dt.datetime.strptime(raw, fmt).date()
        except ValueError:
            continue
    match_iso = re.search(r"(\d{4}-\d{2}-\d{2})", raw)
    if match_iso:
        try:
            return dt.date.fromisoformat(match_iso.group(1))
        except ValueError:
            pass
    match_br = re.search(r"(\d{2}/\d{2}/\d{4})", raw)
    if match_br:
        try:
            return dt.datetime.strptime(match_br.group(1), "%d/%m/%Y").date()
        except ValueError:
            pass
    return None


def fmt_date_br(date_obj: dt.date | None) -> str:
    return date_obj.strftime("%d/%m/%Y") if date_obj else "N/D"


def parse_int_safe(value: Any, default: int = 0) -> int:
    if value is None:
        return default
    raw = str(value).strip()
    if not raw:
        return default
    try:
        return int(float(raw.replace(",", ".")))
    except ValueError:
        return default


def parse_float_safe(value: Any, default: float = 0.0) -> float:
    if value is None:
        return default
    raw = str(value).strip().replace("%", "").replace(",", ".")
    if not raw:
        return default
    try:
        return float(raw)
    except ValueError:
        return default


def parse_duration_to_minutes(text: str) -> int | None:
    if not text:
        return None
    normalized = norm_text(text)

    # Soma duracoes no padrao XhYY ou Xh (ex.: "1h + 1h30" -> 150)
    hours_matches = re.findall(r"(\d+)\s*h\s*(\d{1,2})?", normalized)
    if hours_matches:
        total = 0
        for h_str, m_str in hours_matches:
            total += int(h_str) * 60 + (int(m_str) if m_str else 0)
        if total > 0:
            return total

    # Padrao "N sprints de M min"
    sprint_match = re.search(r"(\d+)\s*sprints?\s*(?:de\s*)?(\d+)\s*min", normalized)
    if sprint_match:
        return int(sprint_match.group(1)) * int(sprint_match.group(2))

    # Padrao em minutos ("25 a 30 min" -> pega o primeiro numero)
    min_match = re.search(r"(\d+)\s*(?:a\s*\d+\s*)?min", normalized)
    if min_match:
        return int(min_match.group(1))

    return None


def extract_sections(md_text: str) -> dict[str, str]:
    sections: dict[str, list[str]] = {}
    current = "_root"
    sections[current] = []
    for line in md_text.splitlines():
        heading = re.match(r"^#{1,3}\s+(.+)$", line.strip())
        if heading:
            current = heading.group(1).strip()
            sections.setdefault(current, [])
        else:
            sections[current].append(line)
    return {k: "\n".join(v).strip() for k, v in sections.items()}


def parse_perfil_ativo(path: Path, data_ciclo: dt.date) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    sections = extract_sections(text)

    slug = ""
    slug_patterns = [
        r"Identificador[^:\n]*:\*?\*?\s*`?([a-z0-9_-]+)`?",
        r"\*\*Slug[^:\n]*:\*\*\s*`?([a-z0-9_-]+)`?",
        r"(?im)^[-*]?\s*slug\s*[:=]\s*`?([a-z0-9_-]+)`?",
    ]
    for pat in slug_patterns:
        m = re.search(pat, text, flags=re.IGNORECASE)
        if m:
            slug = m.group(1).strip().lower()
            break

    def find_field(keywords: list[str]) -> str:
        for line in text.splitlines():
            clean = clean_md_cell(line)
            norm_line = norm_text(clean)
            for kw in keywords:
                if re.search(rf"(?:^|\b){re.escape(kw)}\b[^:\n]*:", norm_line):
                    parts = clean.split(":", 1)
                    if len(parts) == 2:
                        return parts[1].strip()
        return ""

    objetivo = find_field(["objetivo", "concurso", "exame"])
    alvo = find_field(["lotacao-alvo", "lotacao", "alvo", "area-alvo"])
    banca = find_field(["banca", "estilo"])

    # Data da prova
    data_prova_raw = find_field(["data da prova", "data-alvo", "data alvo", "prazo final"])
    data_prova = parse_date_flex(data_prova_raw)
    if data_prova is None:
        # Busca primeiro DD/MM/AAAA em linhas com "prova" ou "data-alvo"
        for line in text.splitlines():
            if any(k in norm_text(line) for k in ("data da prova", "data-alvo", "data alvo")):
                data_prova = parse_date_flex(line)
                if data_prova:
                    break

    dias_restantes = (data_prova - data_ciclo).days if data_prova else None

    # Meta segura
    meta_segura_raw = find_field(["meta de acerto segura", "meta segura", "nota de corte"])
    nums_meta = [parse_float_safe(n) for n in re.findall(r"(\d+(?:[.,]\d+)?)\s*%", meta_segura_raw)]
    meta_segura_min = min(nums_meta) if nums_meta else None
    meta_segura_max = max(nums_meta) if nums_meta else None

    # Carga horaria, domingo, piso, duracao sprint
    meta_diaria_min = 0
    meta_domingo_min = 0
    piso_emergencia_min = 25
    duracao_sprint_min = 30

    for line in text.splitlines():
        nline = norm_text(clean_md_cell(line))
        if "segunda a sabado" in nline or "seg-sab" in nline or "meta diaria" in nline:
            val = parse_duration_to_minutes(line)
            if val:
                meta_diaria_min = val
            sprint_d = re.search(r"sprints?\s+de\s+(\d+)\s*min", nline)
            if sprint_d:
                duracao_sprint_min = int(sprint_d.group(1))
        elif "domingo" in nline:
            if "descanso" in nline and "simulado" not in nline and "pratica" not in nline:
                meta_domingo_min = 0
            else:
                val = parse_duration_to_minutes(line)
                if val is not None:
                    meta_domingo_min = val
        elif "piso de emergencia" in nline or "trava anti-zero" in nline or "piso anti-zero" in nline:
            val = parse_duration_to_minutes(line)
            if val:
                piso_emergencia_min = val
        elif "duracao do sprint" in nline or "duracao padrao" in nline:
            val = parse_duration_to_minutes(line)
            if val:
                duracao_sprint_min = val

    if meta_diaria_min == 0:
        for line in text.splitlines():
            nline = norm_text(line)
            if "horas liquidas" in nline or "carga horaria" in nline:
                val = parse_duration_to_minutes(line)
                if val:
                    meta_diaria_min = val
                    break

    # Marcos e Prazos Criticos
    marcos: list[dict[str, Any]] = []
    for sec_name, sec_body in sections.items():
        nsec = norm_text(sec_name)
        if "marco" in nsec or "prazo" in nsec:
            for line in sec_body.splitlines():
                sline = line.strip()
                if not sline or sline.startswith("|---") or sline.startswith("| :---"):
                    continue
                if sline.startswith(("-", "*")) or re.match(r"^\d+\.", sline) or "|" in sline:
                    m_date = parse_date_flex(sline)
                    desc = clean_md_cell(re.sub(r"^[-*\d.\s|]+", "", sline)).strip("| ")
                    if desc:
                        marcos.append(
                            {
                                "descricao": desc,
                                "data": m_date.isoformat() if m_date else None,
                                "dias_restantes": (m_date - data_ciclo).days if m_date else None,
                            }
                        )

    if data_prova and not any(m.get("data") == data_prova.isoformat() for m in marcos):
        marcos.append(
            {
                "descricao": f"Prova / Data-Alvo ({fmt_date_br(data_prova)})",
                "data": data_prova.isoformat(),
                "dias_restantes": dias_restantes,
            }
        )

    futuros = [m for m in marcos if m.get("dias_restantes") is not None and m["dias_restantes"] >= 0]
    futuros.sort(key=lambda x: x["dias_restantes"])
    proximo_marco = futuros[0] if futuros else (marcos[0] if marcos else None)

    # Fila Imediata de Retomada
    fila_retomada: list[str] = []
    for sec_name, sec_body in sections.items():
        if "fila" in norm_text(sec_name) or "proximos passos" in norm_text(sec_name):
            for line in sec_body.splitlines():
                sline = line.strip()
                if re.match(r"^(?:\d+\.|[-*])\s+", sline):
                    cleaned = clean_md_cell(re.sub(r"^(?:\d+\.|[-*])\s+", "", sline))
                    if cleaned:
                        fila_retomada.append(cleaned)

    return {
        "slug": slug,
        "objetivo": objetivo,
        "alvo": alvo,
        "banca": banca,
        "data_prova": data_prova.isoformat() if data_prova else None,
        "data_prova_br": fmt_date_br(data_prova),
        "dias_restantes": dias_restantes,
        "meta_segura_texto": meta_segura_raw,
        "meta_segura_min": meta_segura_min,
        "meta_segura_max": meta_segura_max,
        "meta_diaria_min": meta_diaria_min,
        "meta_domingo_min": meta_domingo_min,
        "piso_emergencia_min": piso_emergencia_min,
        "duracao_sprint_min": duracao_sprint_min,
        "marcos": marcos,
        "proximo_marco": proximo_marco,
        "fila_retomada": fila_retomada,
    }


def parse_markdown_tables(md_text: str) -> list[list[list[str]]]:
    tables: list[list[list[str]]] = []
    current: list[list[str]] = []
    for line in md_text.splitlines():
        stripped = line.strip()
        if stripped.startswith("|") and stripped.endswith("|"):
            cells = [clean_md_cell(c) for c in stripped.strip("|").split("|")]
            # Ignora linha separadora
            if all(re.match(r"^:?-{2,}:?$", c.replace(" ", "")) for c in cells if c):
                continue
            current.append(cells)
        else:
            if current:
                tables.append(current)
                current = []
    if current:
        tables.append(current)
    return tables


def parse_cronograma(path: Path, weekday_idx: int) -> dict[str, Any]:
    if not path.exists():
        return {
            "encontrado": False,
            "pesos_disciplinas": [],
            "total_q_prova": 0,
            "grade_semanal": {},
            "disciplinas_planejadas_ciclo": [],
        }

    text = path.read_text(encoding="utf-8")
    tables = parse_markdown_tables(text)

    pesos_disciplinas: list[dict[str, Any]] = []
    grade_semanal: dict[str, list[str]] = {}

    for table in tables:
        if len(table) < 2:
            continue
        header = [norm_text(h) for h in table[0]]

        # Detecta tabela de pesos/questoes por disciplina
        has_disc = any("disciplina" in h or "materia" in h or "area" in h for h in header)
        has_weight = any("quest" in h or "peso" in h for h in header)
        if has_disc and has_weight and not pesos_disciplinas:
            bloco_idx = next((i for i, h in enumerate(header) if "bloco" in h), 0)
            disc_idx = next((i for i, h in enumerate(header) if "disciplina" in h or "materia" in h), 1 if len(header) > 1 else 0)
            weight_idx = next((i for i, h in enumerate(header) if "quest" in h or "peso" in h), 2 if len(header) > 2 else 1)

            for row in table[1:]:
                if len(row) <= max(bloco_idx, disc_idx, weight_idx):
                    continue
                bloco = row[bloco_idx]
                disc = row[disc_idx]
                w_cell = row[weight_idx]
                nbloco = norm_text(bloco)
                ndisc = norm_text(disc)
                if any(skip in nbloco or skip in ndisc for skip in ("discursiva", "redacao", "total")):
                    continue
                # Extrai numero de questoes (evita pegar porcentagem pura como 22,8%)
                m_q = re.match(r"^\s*(\d+)\b(?!\s*%)", w_cell)
                if not m_q:
                    m_q = re.search(r"(\d+)\s*q\b", norm_text(w_cell))
                if m_q:
                    q_val = int(m_q.group(1))
                    if q_val > 0:
                        pesos_disciplinas.append(
                            {
                                "bloco": bloco,
                                "disciplina": disc,
                                "questoes": q_val,
                            }
                        )

        # Detecta grade semanal
        if header and header[0] in ("dia", "dia da semana"):
            for row in table[1:]:
                if not row:
                    continue
                dia_norm = norm_text(row[0])
                slots = [c for c in row[1:] if c]
                grade_semanal[dia_norm] = slots

    total_q_prova = sum(item["questoes"] for item in pesos_disciplinas)

    day_key_short = norm_text(WEEKDAYS_PT[weekday_idx].split("-")[0])
    disciplinas_planejadas: list[str] = []
    for k, slots in grade_semanal.items():
        if k.startswith(day_key_short):
            disciplinas_planejadas = slots
            break

    return {
        "encontrado": True,
        "pesos_disciplinas": pesos_disciplinas,
        "total_q_prova": total_q_prova,
        "grade_semanal": grade_semanal,
        "disciplinas_planejadas_ciclo": disciplinas_planejadas,
    }


def match_discipline(target: str, candidates: list[str]) -> str | None:
    if not candidates:
        return None
    ntarget = norm_text(target)
    ntarget_clean = norm_text(re.sub(r"\([^)]*\)", "", target))

    for cand in candidates:
        ncand = norm_text(cand)
        ncand_clean = norm_text(re.sub(r"\([^)]*\)", "", cand))
        if ntarget == ncand or (ntarget_clean and ntarget_clean == ncand_clean):
            return cand

    for cand in candidates:
        ncand_clean = norm_text(re.sub(r"\([^)]*\)", "", cand))
        if ntarget_clean and ncand_clean and (
            ntarget_clean.startswith(ncand_clean) or ncand_clean.startswith(ntarget_clean)
        ):
            return cand

    t_tokens = tokenize_meaningful(target)
    best_cand = None
    best_score = 0.0
    for cand in candidates:
        c_tokens = tokenize_meaningful(cand)
        if not t_tokens or not c_tokens:
            continue
        inter = len(t_tokens & c_tokens)
        union = len(t_tokens | c_tokens)
        score = inter / union if union else 0.0
        if inter >= 1 and score > best_score:
            best_score = score
            best_cand = cand
    return best_cand if best_score >= 0.25 else None


def read_csv_rows(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        return [dict(row) for row in reader]


def analyze_matriz(
    rows: list[dict[str, str]],
    cronograma: dict[str, Any],
    data_ciclo: dt.date,
) -> dict[str, Any]:
    por_disciplina: dict[str, dict[str, Any]] = {}
    por_bloco: dict[str, dict[str, Any]] = {}
    revisoes_vencidas: list[dict[str, Any]] = []
    topicos_criticos: list[dict[str, Any]] = []
    topicos_pendentes: list[dict[str, Any]] = []

    topicos_iniciados = 0
    fontes_lidas_total = 0
    tempo_total_min = 0
    questoes_total = 0
    acertos_total = 0
    codigos_conhecidos: dict[str, dict[str, str]] = {}

    for row in rows:
        bloco = (row.get("bloco") or "").strip() or "Geral"
        disc = (row.get("disciplina") or "").strip() or "Geral"
        cod = (row.get("codigo_topico") or "").strip()
        topico = (row.get("topico") or "").strip()
        status = (row.get("status") or "").strip() or "Pendente"
        fontes = parse_int_safe(row.get("fontes_lidas"))
        tempo = parse_int_safe(row.get("tempo_acumulado_min"))
        q_feitas = parse_int_safe(row.get("questoes_feitas"))
        q_certas = parse_int_safe(row.get("questoes_certas"))
        taxa = parse_float_safe(row.get("taxa_acerto_pct"))
        if q_feitas > 0 and taxa == 0.0 and q_certas > 0:
            taxa = round((q_certas / q_feitas) * 100.0, 1)

        if cod:
            codigos_conhecidos[cod.upper()] = {"disciplina": disc, "bloco": bloco, "topico": topico}

        iniciado = norm_text(status) != "pendente" or q_feitas > 0 or tempo > 0 or fontes > 0
        if iniciado:
            topicos_iniciados += 1
        else:
            topicos_pendentes.append({"codigo": cod, "disciplina": disc, "bloco": bloco, "topico": topico})

        fontes_lidas_total += fontes
        tempo_total_min += tempo
        questoes_total += q_feitas
        acertos_total += q_certas

        d_stat = por_disciplina.setdefault(
            disc,
            {
                "bloco": bloco,
                "disciplina": disc,
                "topicos_total": 0,
                "topicos_iniciados": 0,
                "fontes_lidas": 0,
                "tempo_min": 0,
                "questoes": 0,
                "acertos": 0,
                "taxa_acerto_pct": 0.0,
            },
        )
        d_stat["topicos_total"] += 1
        if iniciado:
            d_stat["topicos_iniciados"] += 1
        d_stat["fontes_lidas"] += fontes
        d_stat["tempo_min"] += tempo
        d_stat["questoes"] += q_feitas
        d_stat["acertos"] += q_certas

        b_stat = por_bloco.setdefault(
            bloco,
            {
                "bloco": bloco,
                "topicos_total": 0,
                "topicos_iniciados": 0,
                "questoes": 0,
                "acertos": 0,
                "taxa_acerto_pct": 0.0,
            },
        )
        b_stat["topicos_total"] += 1
        if iniciado:
            b_stat["topicos_iniciados"] += 1
        b_stat["questoes"] += q_feitas
        b_stat["acertos"] += q_certas

        prox_rev = parse_date_flex(row.get("proxima_revisao") or "")
        if prox_rev and prox_rev <= data_ciclo:
            revisoes_vencidas.append(
                {
                    "codigo": cod,
                    "disciplina": disc,
                    "proxima_revisao": prox_rev.isoformat(),
                    "dias_atraso": (data_ciclo - prox_rev).days,
                    "taxa_acerto_pct": round(taxa, 1),
                }
            )

        if q_feitas > 0 and taxa < 70.0:
            topicos_criticos.append(
                {
                    "codigo": cod,
                    "disciplina": disc,
                    "taxa_acerto_pct": round(taxa, 1),
                    "questoes": q_feitas,
                    "acertos": q_certas,
                }
            )

    for d_stat in por_disciplina.values():
        d_stat["taxa_acerto_pct"] = round((d_stat["acertos"] / d_stat["questoes"]) * 100.0, 1) if d_stat["questoes"] > 0 else 0.0

    for b_stat in por_bloco.values():
        b_stat["taxa_acerto_pct"] = round((b_stat["acertos"] / b_stat["questoes"]) * 100.0, 1) if b_stat["questoes"] > 0 else 0.0

    revisoes_vencidas.sort(key=lambda x: (x["proxima_revisao"], x["taxa_acerto_pct"]))
    topicos_criticos.sort(key=lambda x: (x["taxa_acerto_pct"], -x["questoes"]))

    # Ponderacao dinamica via cronograma-<slug>.md (ou fallback pela matriz)
    total_q_prova = cronograma.get("total_q_prova", 0)
    pesos = cronograma.get("pesos_disciplinas", [])
    matriz_discs = list(por_disciplina.keys())

    metodo_ponderacao = "cronograma" if total_q_prova > 0 and pesos else "fallback_matriz"
    media_ponderada_pct = 0.0
    nota_espelho = 0.0
    nota_espelho_fria = 0.0
    cobertura_ponderada_pct = 0.0
    blocos_ponderados: dict[str, dict[str, Any]] = {}

    if metodo_ponderacao == "cronograma":
        peso_iniciado = 0
        pontos_ponderados_iniciados = 0.0
        pontos_frios = 0.0

        for p_item in pesos:
            q_peso = p_item["questoes"]
            bloco_nome = p_item["bloco"]
            matched_disc = match_discipline(p_item["disciplina"], matriz_discs)
            d_info = por_disciplina.get(matched_disc) if matched_disc else None

            b_acc = blocos_ponderados.setdefault(
                bloco_nome,
                {"bloco": bloco_nome, "peso_total": 0, "peso_iniciado": 0, "soma_ponderada": 0.0, "media_pct": 0.0},
            )
            b_acc["peso_total"] += q_peso

            if d_info and d_info["questoes"] > 0:
                taxa_d = d_info["taxa_acerto_pct"]
                peso_iniciado += q_peso
                pontos_ponderados_iniciados += q_peso * taxa_d
                pontos_frios += q_peso * (taxa_d / 100.0)
                b_acc["peso_iniciado"] += q_peso
                b_acc["soma_ponderada"] += q_peso * taxa_d

        cobertura_ponderada_pct = round((peso_iniciado / total_q_prova) * 100.0, 1) if total_q_prova > 0 else 0.0
        media_ponderada_pct = round(pontos_ponderados_iniciados / peso_iniciado, 1) if peso_iniciado > 0 else 0.0
        nota_espelho = round((media_ponderada_pct / 100.0) * total_q_prova, 1)
        nota_espelho_fria = round(pontos_frios, 1)

        for b_acc in blocos_ponderados.values():
            b_acc["media_pct"] = round(b_acc["soma_ponderada"] / b_acc["peso_iniciado"], 1) if b_acc["peso_iniciado"] > 0 else 0.0
    else:
        # Fallback dinamico usando blocos/topicos da matriz.csv
        taxa_global = round((acertos_total / questoes_total) * 100.0, 1) if questoes_total > 0 else 0.0
        media_ponderada_pct = taxa_global
        total_q_prova = len(rows)
        nota_espelho = round((media_ponderada_pct / 100.0) * total_q_prova, 1) if total_q_prova > 0 else 0.0
        cobertura_ponderada_pct = round((topicos_iniciados / len(rows)) * 100.0, 1) if rows else 0.0
        nota_espelho_fria = round((topicos_iniciados * (media_ponderada_pct / 100.0)), 1) if rows else 0.0
        for b_info in por_bloco.values():
            blocos_ponderados[b_info["bloco"]] = {
                "bloco": b_info["bloco"],
                "peso_total": b_info["topicos_total"],
                "peso_iniciado": b_info["topicos_iniciados"],
                "soma_ponderada": 0.0,
                "media_pct": b_info["taxa_acerto_pct"],
            }

    return {
        "total_topicos": len(rows),
        "topicos_iniciados": topicos_iniciados,
        "fontes_lidas_total": fontes_lidas_total,
        "tempo_total_min": tempo_total_min,
        "questoes_total": questoes_total,
        "acertos_total": acertos_total,
        "taxa_geral_pct": round((acertos_total / questoes_total) * 100.0, 1) if questoes_total > 0 else 0.0,
        "metodo_ponderacao": metodo_ponderacao,
        "total_q_prova": total_q_prova,
        "media_ponderada_pct": media_ponderada_pct,
        "nota_espelho": nota_espelho,
        "nota_espelho_fria": nota_espelho_fria,
        "cobertura_ponderada_pct": cobertura_ponderada_pct,
        "por_disciplina": list(por_disciplina.values()),
        "por_bloco": list(por_bloco.values()),
        "blocos_ponderados": list(blocos_ponderados.values()),
        "revisoes_vencidas": revisoes_vencidas,
        "topicos_criticos": topicos_criticos,
        "topicos_pendentes": topicos_pendentes,
        "codigos_conhecidos": codigos_conhecidos,
    }


def is_dia_encerrado(row: dict[str, str] | None) -> bool:
    if not row:
        return False
    obs = norm_text(row.get("observacoes") or "")
    status = norm_text(row.get("status") or "")
    return "dia encerrado" in obs or "dia encerrado" in status


def analyze_controle_diario(
    rows: list[dict[str, str]],
    perfil: dict[str, Any],
    data_ref: dt.date,
    hora_ref: dt.time,
    ciclo_override: dt.date | None,
) -> dict[str, Any]:
    by_date: dict[dt.date, dict[str, str]] = {}
    for row in rows:
        d = parse_date_flex(row.get("data_referencia") or "")
        if d:
            by_date[d] = row

    # Deteccao do Ciclo de Sono
    ciclo_anterior_aberto: dict[str, Any] | None = None
    if ciclo_override is not None:
        data_ciclo = ciclo_override
        row_ciclo = by_date.get(data_ciclo)
        if row_ciclo and is_dia_encerrado(row_ciclo):
            modo_abertura = "ciclo_encerrado_hoje"
        elif row_ciclo and parse_int_safe(row_ciclo.get("realizado_minutos")) > 0:
            modo_abertura = "retomada_ciclo"
        else:
            modo_abertura = "novo_ciclo"
    else:
        data_ciclo = data_ref
        row_hoje = by_date.get(data_ref)
        ontem = data_ref - dt.timedelta(days=1)
        row_ontem = by_date.get(ontem)

        if row_hoje and is_dia_encerrado(row_hoje):
            modo_abertura = "ciclo_encerrado_hoje"
        elif row_hoje and parse_int_safe(row_hoje.get("realizado_minutos")) > 0:
            modo_abertura = "retomada_ciclo"
        elif (
            0 <= hora_ref.hour < 6
            and row_ontem is not None
            and not is_dia_encerrado(row_ontem)
            and (
                parse_int_safe(row_ontem.get("realizado_minutos")) > 0
                or "andamento" in norm_text(row_ontem.get("status") or "")
            )
        ):
            modo_abertura = "confirmar_ciclo_madrugada"
            ciclo_anterior_aberto = {
                "data": ontem.isoformat(),
                "data_br": fmt_date_br(ontem),
                "realizado_min": parse_int_safe(row_ontem.get("realizado_minutos")),
                "status": (row_ontem.get("status") or "").strip(),
            }
        else:
            modo_abertura = "novo_ciclo"

    def default_meta_for_day(d: dt.date) -> int:
        if d.weekday() == 6:
            return perfil.get("meta_domingo_min") or 0
        return perfil.get("meta_diaria_min") or 0

    row_atual = by_date.get(data_ciclo)
    realizado_ciclo = parse_int_safe(row_atual.get("realizado_minutos")) if row_atual else 0
    meta_ciclo = parse_int_safe(row_atual.get("meta_minutos")) if row_atual else 0
    if meta_ciclo <= 0:
        meta_ciclo = default_meta_for_day(data_ciclo)
    piso_ciclo = parse_int_safe(row_atual.get("piso_emergencia_min")) if row_atual else 0
    if piso_ciclo <= 0:
        piso_ciclo = perfil.get("piso_emergencia_min") or 25

    # Semana atual (Segunda -> Domingo contendo data_ciclo)
    inicio_semana = data_ciclo - dt.timedelta(days=data_ciclo.weekday())
    fim_semana = inicio_semana + dt.timedelta(days=6)
    realizado_semana_min = 0
    meta_ate_hoje_min = 0
    meta_semana_total_min = 0

    for offset in range(7):
        d_cur = inicio_semana + dt.timedelta(days=offset)
        r_cur = by_date.get(d_cur)
        meta_d = parse_int_safe(r_cur.get("meta_minutos")) if r_cur else 0
        if meta_d <= 0:
            meta_d = default_meta_for_day(d_cur)
        meta_semana_total_min += meta_d
        if d_cur <= data_ciclo:
            meta_ate_hoje_min += meta_d
            if r_cur:
                realizado_semana_min += parse_int_safe(r_cur.get("realizado_minutos"))

    pct_ate_hoje = round((realizado_semana_min / meta_ate_hoje_min) * 100.0, 1) if meta_ate_hoje_min > 0 else 0.0
    pct_semana_total = round((realizado_semana_min / meta_semana_total_min) * 100.0, 1) if meta_semana_total_min > 0 else 0.0

    # Ultimo dia ativo (estritamente anterior ao ciclo se ciclo zerado, ou proprio ciclo se >0)
    dias_ativos = [
        (d, r)
        for d, r in by_date.items()
        if d <= data_ciclo and parse_int_safe(r.get("realizado_minutos")) > 0
    ]
    dias_ativos.sort(key=lambda x: x[0])

    ultimo_ativo_anterior = [item for item in dias_ativos if item[0] < data_ciclo]
    ref_ultimo = ultimo_ativo_anterior[-1] if ultimo_ativo_anterior else (dias_ativos[-1] if dias_ativos else None)

    ultimo_dia_ativo = None
    dias_desde_ultimo_estudo = None
    dias_zerados_seguidos = 0
    if ref_ultimo:
        d_ult, r_ult = ref_ultimo
        ultimo_dia_ativo = {
            "data": d_ult.isoformat(),
            "data_br": fmt_date_br(d_ult),
            "realizado_min": parse_int_safe(r_ult.get("realizado_minutos")),
            "status": (r_ult.get("status") or "").strip(),
            "observacoes": (r_ult.get("observacoes") or "").strip(),
        }
        dias_desde_ultimo_estudo = (data_ciclo - d_ult).days
        if realizado_ciclo == 0:
            dias_zerados_seguidos = max(0, dias_desde_ultimo_estudo - 1)

    # Streak (dias consecutivos com realizado >= piso)
    def hit_piso(d: dt.date) -> bool:
        r = by_date.get(d)
        if not r:
            return False
        piso_d = parse_int_safe(r.get("piso_emergencia_min")) or piso_ciclo
        return parse_int_safe(r.get("realizado_minutos")) >= piso_d

    streak_dias = 0
    streak_em_risco_hoje = False
    if hit_piso(data_ciclo):
        cur = data_ciclo
        while hit_piso(cur):
            streak_dias += 1
            cur -= dt.timedelta(days=1)
    elif not is_dia_encerrado(row_atual) and hit_piso(data_ciclo - dt.timedelta(days=1)):
        streak_em_risco_hoje = True
        cur = data_ciclo - dt.timedelta(days=1)
        while hit_piso(cur):
            streak_dias += 1
            cur -= dt.timedelta(days=1)

    return {
        "data_ciclo": data_ciclo.isoformat(),
        "data_ciclo_br": fmt_date_br(data_ciclo),
        "dia_semana_ciclo": WEEKDAYS_PT[data_ciclo.weekday()],
        "modo_abertura": modo_abertura,
        "ciclo_anterior_aberto": ciclo_anterior_aberto,
        "ciclo_atual": {
            "realizado_min": realizado_ciclo,
            "meta_min": meta_ciclo,
            "piso_min": piso_ciclo,
            "meta_intermediaria_min": max(piso_ciclo, (meta_ciclo // 2 // 5) * 5) if meta_ciclo > 0 else piso_ciclo,
            "saldo_min": realizado_ciclo - meta_ciclo,
            "faltam_meta_min": max(0, meta_ciclo - realizado_ciclo),
            "encerrado": is_dia_encerrado(row_atual),
            "status": (row_atual.get("status") or "").strip() if row_atual else "Sem registro",
        },
        "semana_atual": {
            "inicio": inicio_semana.isoformat(),
            "fim": fim_semana.isoformat(),
            "realizado_min": realizado_semana_min,
            "meta_ate_hoje_min": meta_ate_hoje_min,
            "meta_semana_total_min": meta_semana_total_min,
            "pct_ate_hoje": pct_ate_hoje,
            "pct_semana_total": pct_semana_total,
        },
        "streak_dias": streak_dias,
        "streak_em_risco_hoje": streak_em_risco_hoje,
        "ultimo_dia_ativo": ultimo_dia_ativo,
        "dias_desde_ultimo_estudo": dias_desde_ultimo_estudo,
        "dias_zerados_seguidos": dias_zerados_seguidos,
    }


def analyze_sessoes(rows: list[dict[str, str]], data_ciclo: dt.date, ultima_data: str | None) -> dict[str, Any]:
    total_tempo = 0
    total_q = 0
    total_acertos = 0
    sessoes_ciclo: list[dict[str, Any]] = []
    sessoes_ultimo_dia: list[dict[str, Any]] = []

    for row in rows:
        d = parse_date_flex(row.get("data_estudo") or "")
        tempo = parse_int_safe(row.get("tempo_minutos"))
        qf = parse_int_safe(row.get("questoes_feitas"))
        qc = parse_int_safe(row.get("questoes_certas"))
        total_tempo += tempo
        total_q += qf
        total_acertos += qc

        item = {
            "data": d.isoformat() if d else "",
            "sprint": (row.get("sprint_ou_bloco") or "").strip(),
            "disciplina": (row.get("disciplina") or "").strip(),
            "topico": (row.get("codigo_topico") or "").strip(),
            "tempo_min": tempo,
            "questoes": qf,
            "acertos": qc,
            "taxa_pct": parse_float_safe(row.get("taxa_acerto_pct")),
        }
        if d == data_ciclo:
            sessoes_ciclo.append(item)
        if ultima_data and d and d.isoformat() == ultima_data:
            sessoes_ultimo_dia.append(item)

    ultimo_q = sum(s["questoes"] for s in sessoes_ultimo_dia)
    ultimo_c = sum(s["acertos"] for s in sessoes_ultimo_dia)

    return {
        "total_sessoes": len(rows),
        "tempo_total_min": total_tempo,
        "questoes_total": total_q,
        "acertos_total": total_acertos,
        "sessoes_ciclo_atual": sessoes_ciclo,
        "ultimo_dia_questoes": ultimo_q,
        "ultimo_dia_acertos": ultimo_c,
        "ultimo_dia_acerto_pct": round((ultimo_c / ultimo_q) * 100.0, 1) if ultimo_q > 0 else 0.0,
    }


def analyze_avaliacoes(rows: list[dict[str, str]]) -> dict[str, Any]:
    provas_completas: list[dict[str, Any]] = []
    mini_simulados: list[dict[str, Any]] = []
    outras: list[dict[str, Any]] = []
    todas: list[dict[str, Any]] = []

    for row in rows:
        tipo_raw = (row.get("tipo") or "").strip()
        ntipo = norm_text(tipo_raw)
        item = {
            "data": (row.get("data_avaliacao") or "").strip(),
            "tipo": tipo_raw,
            "tema": (row.get("tema_ou_prova") or "").strip(),
            "tempo_min": parse_int_safe(row.get("tempo_gasto_min")),
            "questoes_total": parse_int_safe(row.get("questoes_total")),
            "questoes_certas": parse_int_safe(row.get("questoes_certas")),
            "nota_objetiva": parse_float_safe(row.get("nota_objetiva")),
            "nota_discursiva": parse_float_safe(row.get("nota_discursiva")),
            "atingiu_corte": (row.get("atingiu_corte") or "").strip(),
            "diagnostico": (row.get("diagnostico") or "").strip(),
        }
        todas.append(item)
        if "mini-simulado" in ntipo or "mini simulado" in ntipo:
            mini_simulados.append(item)
        elif "prova antiga" in ntipo or "prova completa" in ntipo or "simulado completo" in ntipo:
            provas_completas.append(item)
        else:
            outras.append(item)

    ultima_prova_completa = provas_completas[-1] if provas_completas else None
    ultima_avaliacao = todas[-1] if todas else None

    return {
        "provas_completas": len(provas_completas),
        "mini_simulados": len(mini_simulados),
        "ultima_prova_completa": ultima_prova_completa,
        "ultima_avaliacao": ultima_avaliacao,
    }


def parse_notebooklm(path: Path, matriz: dict[str, Any], fila_retomada: list[str]) -> dict[str, Any]:
    if not path.exists():
        return {"encontrado": False, "cadernos": [], "episodios": [], "sugestoes_audio": []}

    text = path.read_text(encoding="utf-8")
    tables = parse_markdown_tables(text)
    codigos_map: dict[str, dict[str, str]] = matriz.get("codigos_conhecidos", {})
    disc_names = [d["disciplina"] for d in matriz.get("por_disciplina", [])]

    cadernos: list[str] = []
    episodios: list[dict[str, Any]] = []

    for table in tables:
        if len(table) < 2:
            continue
        header = [norm_text(h) for h in table[0]]
        if any("caderno" in h for h in header) and any("episodio" in h for h in header):
            cad_idx = next(i for i, h in enumerate(header) if "caderno" in h)
            ep_idx = next(i for i, h in enumerate(header) if "episodio" in h)
            mom_idx = next((i for i, h in enumerate(header) if "momento" in h), None)

            for row in table[1:]:
                if len(row) <= max(cad_idx, ep_idx):
                    continue
                cad_nome = row[cad_idx]
                cadernos.append(cad_nome)
                momento = row[mom_idx] if mom_idx is not None and len(row) > mom_idx else ""
                ep_col = row[ep_idx]
                chunks = re.split(r"<br\s*/?>|\n", ep_col, flags=re.IGNORECASE)
                for chunk in chunks:
                    c_clean = clean_md_cell(chunk)
                    m_ep = re.match(r"^(Ep\.?\s*\d+)\s*:\s*(.+)$", c_clean, flags=re.IGNORECASE)
                    if not m_ep:
                        continue
                    ep_id = m_ep.group(1)
                    ep_desc = m_ep.group(2).strip()

                    # Associacao dinamica por codigo explicito (ex.: DC-01) ou tokens da disciplina/topico
                    codes_found = [
                        c.upper()
                        for c in re.findall(r"\b([A-Z]{2,4}-\d{2})\b", ep_desc.upper())
                        if c.upper() in codigos_map
                    ]
                    discs_found: list[str] = []
                    for c in codes_found:
                        d_name = codigos_map[c]["disciplina"]
                        if d_name not in discs_found:
                            discs_found.append(d_name)

                    if not discs_found:
                        cad_plus_ep = f"{cad_nome} {ep_desc}"
                        ep_tokens = tokenize_meaningful(cad_plus_ep)
                        for d_name in disc_names:
                            d_tokens = tokenize_meaningful(d_name)
                            if d_tokens and len(ep_tokens & d_tokens) >= 1:
                                discs_found.append(d_name)

                    episodios.append(
                        {
                            "episodio": ep_id,
                            "caderno": cad_nome,
                            "titulo": ep_desc,
                            "momento": momento,
                            "codigos_associados": codes_found,
                            "disciplinas_associadas": discs_found,
                        }
                    )

    # Sugestoes dinamicas alinhadas com revisoes vencidas, criticos e fila de retomada
    alvos_codigos = {r["codigo"].upper() for r in matriz.get("revisoes_vencidas", []) if r.get("codigo")}
    alvos_codigos.update(c["codigo"].upper() for c in matriz.get("topicos_criticos", []) if c.get("codigo"))
    for item in fila_retomada:
        alvos_codigos.update(c.upper() for c in re.findall(r"\b([A-Z]{2,4}-\d{2})\b", item.upper()))

    alvos_discs = {r["disciplina"] for r in matriz.get("revisoes_vencidas", [])}
    alvos_discs.update(c["disciplina"] for c in matriz.get("topicos_criticos", []))

    scored: list[tuple[int, dict[str, Any]]] = []
    for ep in episodios:
        score = 0
        if any(c in alvos_codigos for c in ep["codigos_associados"]):
            score += 3
        if any(d in alvos_discs for d in ep["disciplinas_associadas"]):
            score += 2
        if score > 0:
            scored.append((score, ep))
    scored.sort(key=lambda x: -x[0])

    sugestoes = [item[1] for item in scored[:3]]
    if not sugestoes and episodios:
        sugestoes = episodios[:2]

    return {
        "encontrado": True,
        "total_cadernos": len(cadernos),
        "total_episodios": len(episodios),
        "cadernos": cadernos,
        "episodios": episodios,
        "sugestoes_audio": sugestoes,
    }


def parse_caderno_erros(path: Path) -> list[str]:
    if not path.exists():
        return []
    text = path.read_text(encoding="utf-8")
    items: list[str] = []
    in_erros = False
    for line in text.splitlines():
        s = line.strip()
        if re.match(r"^##\s+.*caderno de erros", norm_text(s)):
            in_erros = True
            continue
        if in_erros and re.match(r"^##\s+", s):
            break
        if in_erros and re.match(r"^###\s+b\.", norm_text(s)):
            break
        if in_erros and s.startswith(("*", "-")):
            items.append(clean_md_cell(s.lstrip("*- ")))
    return items[:8]


def build_briefing(
    root: Path,
    data_ref: dt.date,
    hora_ref: dt.time,
    ciclo_override: dt.date | None,
) -> dict[str, Any]:
    perfil_path = root / "perfil-ativo.md"
    packs_disponiveis = sorted(p.name for p in root.glob("pack-*") if p.is_dir())

    if not perfil_path.exists():
        return {
            "perfil_encontrado": False,
            "modo_abertura": "onboarding_pendente",
            "data_referencia": data_ref.isoformat(),
            "hora_referencia": hora_ref.strftime("%H:%M"),
            "packs_disponiveis": packs_disponiveis,
            "mensagem": "Perfil ativo nao encontrado. Iniciar onboarding do aluno.",
        }

    data_ciclo_base = ciclo_override or data_ref
    perfil = parse_perfil_ativo(perfil_path, data_ciclo_base)
    slug = perfil.get("slug") or ""

    dados_dir = root / f"dados-{slug}" if slug else None
    matriz_rows = read_csv_rows(dados_dir / "matriz.csv") if dados_dir else []
    diario_rows = read_csv_rows(dados_dir / "controle-diario.csv") if dados_dir else []
    sessoes_rows = read_csv_rows(dados_dir / "sessoes.csv") if dados_dir else []
    avaliacoes_rows = read_csv_rows(dados_dir / "avaliacoes.csv") if dados_dir else []
    micro_rows = read_csv_rows(dados_dir / "microtopicos.csv") if dados_dir else []

    controle = analyze_controle_diario(diario_rows, perfil, data_ref, hora_ref, ciclo_override)
    data_ciclo = dt.date.fromisoformat(controle["data_ciclo"])

    cronograma = parse_cronograma(root / f"cronograma-{slug}.md", data_ciclo.weekday()) if slug else {}
    matriz = analyze_matriz(matriz_rows, cronograma, data_ciclo)
    ultima_data = controle["ultimo_dia_ativo"]["data"] if controle.get("ultimo_dia_ativo") else None
    sessoes = analyze_sessoes(sessoes_rows, data_ciclo, ultima_data)
    avaliacoes = analyze_avaliacoes(avaliacoes_rows)
    notebooklm = (
        parse_notebooklm(root / f"plano-notebooklm-{slug}.md", matriz, perfil.get("fila_retomada", []))
        if slug
        else {"encontrado": False, "cadernos": [], "episodios": [], "sugestoes_audio": []}
    )
    erros_ativos = parse_caderno_erros(root / f"painel-{slug}.md") if slug else []

    micro_cobertura = None
    if micro_rows:
        total_m = len(micro_rows)
        cobertos_m = sum(1 for m in micro_rows if parse_int_safe(m.get("vezes_cobrado")) > 0)
        ineditos_m = total_m - cobertos_m
        buracos = sorted(
            (
                {
                    "codigo_topico": cod,
                    "ineditos": sum(
                        1 for m in micro_rows
                        if m.get("codigo_topico") == cod and parse_int_safe(m.get("vezes_cobrado")) == 0
                    ),
                    "total": sum(1 for m in micro_rows if m.get("codigo_topico") == cod),
                }
                for cod in sorted({m.get("codigo_topico", "") for m in micro_rows if m.get("codigo_topico")})
            ),
            key=lambda x: (-x["ineditos"], x["codigo_topico"]),
        )[:5]
        micro_cobertura = {
            "total": total_m,
            "cobertos": cobertos_m,
            "ineditos": ineditos_m,
            "pct": round((cobertos_m / total_m) * 100.0, 1) if total_m else 0.0,
            "buracos_cegos": [b for b in buracos if b["ineditos"] > 0],
        }

    return {
        "perfil_encontrado": True,
        "modo_abertura": controle["modo_abertura"],
        "data_referencia": data_ref.isoformat(),
        "hora_referencia": hora_ref.strftime("%H:%M"),
        "packs_disponiveis": packs_disponiveis,
        "perfil": perfil,
        "ciclo": controle,
        "cronograma": {
            "encontrado": cronograma.get("encontrado", False),
            "total_q_prova": cronograma.get("total_q_prova", 0),
            "disciplinas_planejadas_ciclo": cronograma.get("disciplinas_planejadas_ciclo", []),
        },
        "matriz": {
            key: val
            for key, val in matriz.items()
            if key not in ("codigos_conhecidos", "topicos_pendentes")
        }
        | {"total_pendentes": len(matriz.get("topicos_pendentes", [])), "micro_cobertura": micro_cobertura},
        "sessoes": sessoes,
        "avaliacoes": avaliacoes,
        "notebooklm": {
            "encontrado": notebooklm.get("encontrado", False),
            "total_cadernos": notebooklm.get("total_cadernos", 0),
            "total_episodios": notebooklm.get("total_episodios", 0),
            "sugestoes_audio": notebooklm.get("sugestoes_audio", []),
        },
        "caderno_erros_ativo": erros_ativos,
    }


def format_text_report(payload: dict[str, Any]) -> str:
    if not payload.get("perfil_encontrado"):
        packs = ", ".join(payload.get("packs_disponiveis") or []) or "nenhum"
        return (
            f"modo_abertura: {payload['modo_abertura']}\n"
            f"data_referencia: {payload['data_referencia']} {payload['hora_referencia']}\n"
            f"packs_disponiveis: {packs}\n"
            "perfil-ativo.md nao encontrado. Execute o onboarding do aluno."
        )

    p = payload["perfil"]
    c = payload["ciclo"]
    m = payload["matriz"]
    a = payload["avaliacoes"]
    s = payload["sessoes"]
    sem = c["semana_atual"]
    cic = c["ciclo_atual"]

    blocos_str = " | ".join(
        f"{b['bloco']}: {b['media_pct']}%" for b in m.get("blocos_ponderados", [])
    ) or "sem blocos ponderados"

    lines = [
        f"=== DIAGNOSTICO DE CICLO ({c['data_ciclo_br']} · {c['dia_semana_ciclo']} · {payload['hora_referencia']}) ===",
        f"modo_abertura: {payload['modo_abertura']}",
        f"slug: {p['slug']} | objetivo: {p['objetivo']} | alvo: {p['alvo'] or 'N/D'}",
        f"prova: {p['data_prova_br']} (faltam {p['dias_restantes']}d) | meta_segura: {p['meta_segura_texto'] or 'N/D'}",
        (
            f"media_ponderada: {m['media_ponderada_pct']}% "
            f"(espelho {m['nota_espelho']}/{m['total_q_prova']} via {m['metodo_ponderacao']}) | "
            f"cobertura_ponderada: {m['cobertura_ponderada_pct']}%"
        ),
        f"blocos: {blocos_str}",
        f"provas_completas: {a['provas_completas']} | mini_simulados: {a['mini_simulados']}",
        (
            f"ciclo_atual: {cic['realizado_min']}/{cic['meta_min']} min "
            f"(piso {cic['piso_min']} min | saldo {cic['saldo_min']} min | encerrado={cic['encerrado']})"
        ),
        (
            f"semana_atual: {sem['realizado_min']}/{sem['meta_ate_hoje_min']} min ate hoje "
            f"({sem['pct_ate_hoje']}%) | meta_semana_total: {sem['meta_semana_total_min']} min"
        ),
        f"streak_dias: {c['streak_dias']} (em_risco_hoje={c['streak_em_risco_hoje']})",
        (
            f"matriz: {m['topicos_iniciados']}/{m['total_topicos']} topicos | "
            f"{m['questoes_total']}q ({m['taxa_geral_pct']}%) | "
            f"revisoes_vencidas: {len(m['revisoes_vencidas'])} | criticos(<70%): {len(m['topicos_criticos'])}"
        ),
    ]
    if m.get("micro_cobertura"):
        mc = m["micro_cobertura"]
        buracos = ", ".join(f"{b['codigo_topico']} ({b['ineditos']}/{b['total']})" for b in mc["buracos_cegos"])
        lines.append(
            f"micro_cobertura: {mc['cobertos']}/{mc['total']} ({mc['pct']}%) | "
            f"ineditas: {mc['ineditos']}" + (f" | buracos_cegos: {buracos}" if buracos else "")
        )
    if c.get("ultimo_dia_ativo"):
        u = c["ultimo_dia_ativo"]
        lines.append(
            f"ultimo_dia_ativo: {u['data_br']} ({u['realizado_min']} min | "
            f"{s['ultimo_dia_questoes']}q, {s['ultimo_dia_acerto_pct']}%)"
        )
    if p.get("fila_retomada"):
        lines.append("fila_retomada: " + " || ".join(p["fila_retomada"][:3]))
    if payload["notebooklm"].get("sugestoes_audio"):
        sug = ", ".join(
            f"{ep['episodio']} ({ep['caderno']})"
            for ep in payload["notebooklm"]["sugestoes_audio"]
        )
        lines.append(f"notebooklm_sugerido: {sug}")
    return "\n".join(lines)


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Briefing diario dinamico do Coach de Estudos.")
    parser.add_argument("--data", help="Data de referencia (YYYY-MM-DD). Padrao: hoje.")
    parser.add_argument("--hora", help="Hora de referencia (HH:MM). Padrao: agora.")
    parser.add_argument("--ciclo", help="Forca data do ciclo de sono (YYYY-MM-DD).")
    parser.add_argument("--json", action="store_true", help="Imprime saida em JSON.")
    parser.add_argument("--root", default=".", help="Diretorio raiz do workspace.")
    args = parser.parse_args()

    now = dt.datetime.now()
    data_ref = dt.date.fromisoformat(args.data) if args.data else now.date()
    if args.hora:
        hh, mm = map(int, args.hora.split(":"))
        hora_ref = dt.time(hh, mm)
    else:
        hora_ref = now.time().replace(second=0, microsecond=0)
    ciclo_override = dt.date.fromisoformat(args.ciclo) if args.ciclo else None

    payload = build_briefing(Path(args.root).resolve(), data_ref, hora_ref, ciclo_override)

    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(format_text_report(payload))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
