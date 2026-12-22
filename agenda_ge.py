"""Dia, estádio e horário de cada jogo, puxados sozinhos da tabela do ge (Globo Esporte).

Uso: agenda_ge.buscar(numero_da_rodada, ano) -> {(slug_mandante, slug_visitante): "SÁB. 23/05 · MARACANÃ · 21:00"}
Enquanto a CBF não detalha a rodada, o ge não traz horário nem estádio: aí o jogo fica sem essa linha
(ou com o que for digitado à mão na plataforma, que sempre tem prioridade).
"""
import datetime as _dt
import re

import instagram_renderer as ir

TABELA = "d1a37fa4-e948-43a6-ba53-ab24ab3a45b1"   # Brasileirão Série A no ge
URL = "https://api.globoesporte.globo.com/tabela/" + TABELA + "/fase/fase-unica-campeonato-brasileiro-{ano}/rodada/{rodada}/jogos/"
DIAS = ["SEG.", "TER.", "QUA.", "QUI.", "SEX.", "SÁB.", "DOM."]
NOMES_GE = {"bragantino": "red_bull_bragantino", "red_bull_bragantino": "red_bull_bragantino"}


def slug_time(nome):
    s = ir._normalize_team_slug(nome)
    return NOMES_GE.get(s, s)


def formatar(jogo):
    hora = jogo.get("hora_realizacao")
    if not hora:
        return ""          # rodada ainda sem horário definido
    try:
        d = _dt.datetime.strptime((jogo.get("data_realizacao") or "")[:10], "%Y-%m-%d")
    except Exception:
        return ""
    sede = (jogo.get("sede") or {}).get("nome_popular", "") or ""
    sede = re.sub(r"\s*\(.*?\)", "", sede).strip()
    partes = [f"{DIAS[d.weekday()]} {d:%d/%m}"] + ([sede] if sede else []) + [str(hora)[:5]]
    return " · ".join(partes).upper()


def ler(jogos):
    out = {}
    for j in jogos or []:
        eq = j.get("equipes") or {}
        casa = slug_time((eq.get("mandante") or {}).get("nome_popular", ""))
        fora = slug_time((eq.get("visitante") or {}).get("nome_popular", ""))
        if casa and fora:
            out[(casa, fora)] = formatar(j)
    return out


def buscar(rodada, ano):
    try:
        import requests
        r = requests.get(URL.format(ano=ano, rodada=int(rodada)), timeout=12, headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()
        return ler(r.json())
    except Exception:
        return {}


def numero_rodada(round_label):
    m = re.search(r"Rodada\s+(\d+)", str(round_label))
    return int(m.group(1)) if m else None
