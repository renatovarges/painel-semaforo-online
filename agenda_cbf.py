"""Dia, estádio e horário de cada jogo, direto da CBF (a mesma base da Tabela Detalhada em PDF).

Como funciona:
1. Abre a página da Série A do ano no site da CBF e lê o código do campeonato daquele ano.
2. Consulta a lista de jogos da rodada (api/cbf/jogos/campeonato/<código>/rodada/<n>/fase), que traz local, data e hora.
A CBF libera o detalhamento aos poucos (2 ou 3 rodadas por vez); jogo sem hora definida fica sem a linha.
Se a CBF falhar ou ainda não tiver o ano, a plataforma tenta o ge (agenda_ge).
"""
import datetime as _dt
import re
import unicodedata

import instagram_renderer as ir

PAGINA = "https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-a/{ano}"
JOGOS = "https://www.cbf.com.br/api/cbf/jogos/campeonato/{cid}/rodada/{rodada}/fase"
DIAS = ["SEG.", "TER.", "QUA.", "QUI.", "SEX.", "SÁB.", "DOM."]
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"}
# nome oficial do estádio -> nome popular, como nas artes
ESTADIO_POPULAR = {
    "manoel barradas": "Barradão", "jose maria de campos maia": "Maião", "morumbi": "Morumbis",
    "governador magalhaes pinto": "Mineirão", "jornalista mario filho": "Maracanã", "estadio do maracana": "Maracanã",
    "arena mrv": "Arena MRV", "joaquim americo guimaraes": "Ligga Arena", "urbano caldeira": "Vila Belmiro",
    "cicero pompeu de toledo": "Morumbis", "jose pinheiro borda": "Beira-Rio", "estadio olimpico nilton santos": "Nilton Santos",
    "presidente vargas": "PV", "governador placido castelo": "Castelão", "alfredo jaconi": "Alfredo Jaconi",
    "jorge ismael de biasi": "Jorge Ismael", "cicero de souza marques": "Cícero Marques", "onesio brasileiro alvarenga": "OBA",
}
CLUBES = {  # pedaço do nome oficial da CBF -> slug dos escudos da plataforma
    "atletico mineiro": "atletico_mg", "athletico paranaense": "athletico_pr", "red bull bragantino": "red_bull_bragantino",
    "vasco": "vasco", "coritiba": "coritiba", "santos": "santos", "sao paulo": "sao_paulo", "novorizontino": "novorizontino",
    "vila nova": "vila_nova", "fortaleza": "fortaleza", "juventude": "juventude", "gremio": "gremio",
}


def _sem_acento(s):
    return unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower().strip()


def slug_time(nome):
    n = _sem_acento(nome)
    for pedaco, slug in CLUBES.items():
        if pedaco in n:
            return slug
    n = re.sub(r"\b(saf|fc|ec|sc)\b", "", n).strip()
    return ir._normalize_team_slug(n)


def _estadio(local):
    nome = (local or "").split(" - ")[0].strip()
    return ESTADIO_POPULAR.get(_sem_acento(nome), nome)


def formatar(data, hora, local):
    hora = (hora or "").strip()
    if not hora or hora in ("00:00", "--:--"):
        return ""
    try:
        d = _dt.datetime.strptime((data or "").strip(), "%d/%m/%Y")
    except Exception:
        return ""
    est = _estadio(local)
    return " · ".join([f"{DIAS[d.weekday()]} {d:%d/%m}"] + ([est] if est else []) + [hora[:5]]).upper()


def codigo_campeonato(ano, sessao=None):
    import requests
    s = sessao or requests
    t = s.get(PAGINA.format(ano=ano), headers=UA, timeout=15).text.replace('\\"', '"')
    m = re.search(r'"year":"' + str(ano) + r'","id":"(\d+)"', t)
    return m.group(1) if m else None


def ler(dados):
    out = {}
    for g in (dados or {}).get("jogos", []):
        for j in g.get("jogo", []):
            casa = slug_time((j.get("mandante") or {}).get("nome", ""))
            fora = slug_time((j.get("visitante") or {}).get("nome", ""))
            if casa and fora:
                out[(casa, fora)] = formatar(j.get("data"), j.get("hora"), j.get("local"))
    return out


def buscar(rodada, ano):
    try:
        import requests
        cid = codigo_campeonato(ano)
        if not cid:
            return {}
        r = requests.get(JOGOS.format(cid=cid, rodada=int(rodada)), headers=UA, timeout=15)
        r.raise_for_status()
        return ler(r.json())
    except Exception:
        return {}
