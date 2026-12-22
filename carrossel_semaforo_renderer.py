"""Carrossel do Instagram da Análise do Semáforo — o MODELO APROVADO em 21/12 (rodada 17):
capa com o semáforo no estádio e os escudos em perspectiva, e o slide de cada jogo com o semáforo aceso na cor
do jogo, escudos grandes em perspectiva, placar de referência, últimos jogos por mando e quem mais pontuou.
(A imagem final é a de final_semaforo_renderer, também aprovada.)"""
import base64
import html as _h
import os
import unicodedata

CANVAS_W, CANVAS_H = 1080, 1440
_AQUI = os.path.dirname(os.path.abspath(__file__))
_DIR = os.path.join(_AQUI, "assets", "carrossel")

V, V2, D, DC, C, T, Z = "#0F3D28", "#1F5233", "#C8952A", "#E8BE55", "#F4EFE1", "#14201B", "#5A6B62"
R, CZ = "#B8352B", "#6B7A72"
PS = "font-family: 'Protest Strike', Impact, sans-serif; font-weight: 400; text-transform: uppercase"
BC = "font-family: 'Barlow Condensed', 'Arial Narrow', sans-serif"
B = "font-family: 'Barlow', Arial, sans-serif"
SH = "box-shadow: 0 4px 12px rgba(20,32,27,.16)"

CHAVE = {"athletico_pr": "cap", "atletico_mg": "cam", "bahia": "bah", "botafogo": "bot", "chapecoense": "cha",
         "corinthians": "cor", "coritiba": "cfc", "cruzeiro": "cru", "flamengo": "fla", "fluminense": "flu",
         "fortaleza": "for", "gremio": "gre", "internacional": "int", "juventude": "juv", "mirassol": "mir",
         "novorizontino": "nov", "palmeiras": "pal", "red_bull_bragantino": "rbb", "bragantino": "rbb", "remo": "rem",
         "santos": "san", "sao_paulo": "sao", "vasco": "vas", "vasco_da_gama": "vas", "vila_nova": "vil", "vitoria": "vit"}
NOME = {"cap": "athletico-pr", "cam": "atlético-mg", "rbb": "bragantino", "sao": "são paulo", "gre": "grêmio",
        "vit": "vitória", "vil": "vila nova", "cfc": "coritiba"}


def _slug(nome):
    s = unicodedata.normalize("NFKD", str(nome).lower()).encode("ascii", "ignore").decode()
    s = s.replace(" ", "_").replace("-", "_")
    return {"atletico": "atletico_mg", "athletico": "athletico_pr"}.get(s, s)


def _b64(path, mime):
    try:
        with open(path, "rb") as f:
            return f"data:{mime};base64," + base64.b64encode(f.read()).decode()
    except Exception:
        return ""


_CACHE = {}


def _img(nome, mime="image/png"):
    if nome not in _CACHE:
        _CACHE[nome] = _b64(os.path.join(_DIR, nome), mime)
    return _CACHE[nome]


def _chave(time):
    return CHAVE.get(_slug(time))


def _rotulo(time):
    k = _chave(time)
    return (NOME.get(k) or str(time)).upper()


def _escudo(time, lado=""):
    """lado '' = escudo reto; 'h' = em perspectiva para a esquerda (mandante); 'v' = para a direita (visitante)."""
    k = _chave(time)
    if k:
        src = _img(f"escudos/{k}{'_' + lado if lado else ''}.png")
        if src:
            return src
    # time sem arte pronta: usa o escudo normal da plataforma
    for pasta in ("teams_iguais", "teams"):
        p = os.path.join(_AQUI, "assets", pasta, f"{_slug(time)}.png")
        if os.path.exists(p):
            return _b64(p, "image/png")
    return ""


def _fontes():
    def ff(fam, arq, w):
        src = _img(f"fontes/{arq}", "font/woff2")
        return f"@font-face{{font-family:'{fam}';font-weight:{w};src:url({src}) format('woff2');}}" if src else ""
    return (ff("Protest Strike", "protest-strike-latin-400-normal.woff2", 400)
            + "".join(ff("Barlow", f"barlow-latin-{w}-normal.woff2", w) for w in (500, 600, 700, 800))
            + "".join(ff("Barlow Condensed", f"barlow-condensed-latin-{w}-normal.woff2", w) for w in (500, 600, 700)))


def _ab(x, y, w=None, h=None):
    return f"position: absolute; left: {x}px; top: {y}px;" + (f" width: {w}px;" if w else "") + (f" height: {h}px;" if h else "")


def _pagina(fundo, corpo):
    return f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><style>{_fontes()}
html,body{{margin:0;width:{CANVAS_W}px;height:{CANVAS_H}px;overflow:hidden}}
.janela{{background:{C} url({_img(fundo, 'image/jpeg')}) center/100% 100%}}
</style></head><body>
<div class="janela" style="position: relative; width: 1080px; height: 1440px; overflow: hidden; box-sizing: border-box; {B}; color: {T}">
{corpo}
</div></body></html>"""


CAB = "background: linear-gradient(90deg, #20302a, #8fa097 50%, #20302a)"


def _seta(c, w=84):
    return (f'<svg aria-hidden="true" width="{w}" height="36" viewBox="0 0 84 36" style="display: block; flex-shrink: 0">'
            f'<path d="M0 18H80M64 3l16 15-16 15" fill="none" stroke="{c}" stroke-width="5"></path></svg>')


# ------------------------------------------------------------------ capa
def _celula(h, a):
    tl = lambda t, sd, x, y: f'<img src="{_escudo(t, sd)}" style="position: absolute; left: {x}px; top: {y}px; width: 204px; height: 204px; display: block">'
    fs = lambda t: 26 if len(_rotulo(t)) <= 12 else 22
    return f'''<div style="position: relative; height: 346px">
{tl(h, 'h', -26, -36)}{tl(a, 'v', 36, 40)}
<div style="{_ab(4, 220, 182, 40)}; box-sizing: border-box; background: {V}; transform: skewX(-10deg); display: flex; align-items: center; justify-content: center"><span style="transform: skewX(10deg); {BC}; font-weight: 700; font-size: {fs(h)}px; line-height: 1; color: {C}; white-space: nowrap">{_h.escape(_rotulo(h))}</span></div>
<div style="{_ab(8, 264, 196, 40)}; box-sizing: border-box; background: #fff; box-shadow: inset 0 0 0 2px {V}; transform: skewX(-10deg); display: flex; align-items: stretch"><span style="width: 26px; flex: none; background: {DC}; display: flex; align-items: center; justify-content: center; {BC}; font-weight: 700; font-size: 26px; line-height: 1; color: {T}">x</span><span style="flex: 1; display: flex; align-items: center; justify-content: center; transform: skewX(10deg); {BC}; font-weight: 700; font-size: {fs(a)}px; line-height: 1; color: {V}; white-space: nowrap">{_h.escape(_rotulo(a))}</span></div>
</div>'''


def capa_html(rodada, jogos, ano="2027"):
    """jogos: lista de (mandante, visitante)."""
    glow = "".join(f'<div aria-hidden="true" style="{_ab(886 - r, y - r, 2 * r, 2 * r)}; background: radial-gradient(circle, rgba({c},.3) 0%, rgba({c},.12) 40%, rgba({c},0) 70%); mix-blend-mode: screen"></div>'
                   for y, c, r in [(132, "255,70,50", 84), (274, "255,205,60", 84), (417, "70,255,100", 84)])
    celulas = "".join(_celula(j[0], j[1]) for j in list(jogos)[:10])
    return _pagina("cena_capa.jpg", f'''
<div style="{_ab(838, 0, 5, 70)}; {CAB}"></div>
<div style="{_ab(929, 0, 5, 70)}; {CAB}"></div>
<img src="{_img('sem.png')}" style="{_ab(786, 62, 200, 423)}; display: block; filter: drop-shadow(0 14px 22px rgba(0,0,0,.65))">
{glow}<img src="{_img('tcc_branco.png')}" style="{_ab(64, 48, 172, 125)}; display: block">
<div style="{_ab(64, 206, 690)}; {BC}; font-weight: 700; font-size: 34px; line-height: 1; letter-spacing: .06em; text-transform: uppercase; color: {DC}">{_h.escape(rodada)} · Brasileirão {ano}</div>
<h1 style="{_ab(60, 254, 700)}; margin: 0; {PS}; font-size: 132px; line-height: .93; color: {C}; text-shadow: 0 6px 18px rgba(0,0,0,.45)">Análise do<br>semáforo</h1>
<div style="{_ab(22, 630, 1036)}; display: grid; grid-template-columns: repeat(5, minmax(0, 1fr))">
{celulas}</div>
<div style="{_ab(64, 1360, 952, 46)}; display: flex; align-items: center; justify-content: space-between"><div style="{BC}; font-weight: 700; font-size: 42px; line-height: 1; color: {V}">Qual é a cor de cada jogo?</div>{_seta(D)}</div>''')


# ------------------------------------------------------------------ slide de jogo
RGB = {"Vermelho": ("255,70,50", 349, "vermelho"), "Amarelo": ("255,205,60", 1063, "amarelo"), "Verde": ("70,255,100", 1777, "verde")}


def _linhas(seq, time, fora):
    """Últimos jogos: o time da análise sempre do lado em que jogou (mandante à esquerda)."""
    nm = f"{BC}; font-weight: 700; font-size: 24px; line-height: 1; color: {T}; white-space: nowrap; overflow: hidden; text-overflow: ellipsis"
    o = ""
    for g in seq or []:
        tg, og, op = int(g["team_goals"]), int(g["opponent_goals"]), g["opponent"]
        cor = V2 if tg > og else R if tg < og else CZ
        if fora:
            esq, dir_, placar = op, time, f"{og}-{tg}"
        else:
            esq, dir_, placar = time, op, f"{tg}-{og}"
        o += (f'<div style="height: 58px; display: grid; grid-template-columns: minmax(0, 1fr) 42px 72px 42px minmax(0, 1fr); gap: 8px; align-items: center">'
              f'<span style="text-align: right; {nm}">{_h.escape(_rotulo(esq))}</span><img src="{_escudo(esq)}" style="width: 42px; height: 42px; display: block">'
              f'<span style="height: 40px; background: {cor}; color: #fff; display: flex; align-items: center; justify-content: center; {B}; font-weight: 700; font-size: 28px; line-height: 1">{placar}</span>'
              f'<img src="{_escudo(dir_)}" style="width: 42px; height: 42px; display: block"><span style="{nm}">{_h.escape(_rotulo(dir_))}</span></div>')
    if not o:
        o = f'<div style="height: 174px; display: flex; align-items: center; justify-content: center; {B}; font-weight: 600; font-size: 24px; color: {Z}">Sem jogos na planilha</div>'
    return o


def _conta(seq):
    v = gm = jm = gs = js = 0
    for g in seq or []:
        p, c = int(g["team_goals"]), int(g["opponent_goals"])
        v += p > c; gm += p; jm += p > 0; gs += c; js += c > 0
    return v, gm, jm, gs, js


def _numeros(me, ou, n, neutro=False):
    pl = lambda x, s, p: s if x == 1 else p
    v, gm, jm, gs, js = me
    v2, gm2, _, gs2, _2 = ou
    st = lambda a, b, up: 0 if (neutro or a == b) else (1 if (a > b) == up else -1)
    L = [(v, pl(v, "vitória", "vitórias"), f"em {n} jogos", st(v, v2, True)),
         (gm, pl(gm, "gol marcado", "gols marcados"), f"em {jm} de {n} jogos", st(gm, gm2, True)),
         (gs, pl(gs, "gol sofrido", "gols sofridos"), f"em {js} de {n} jogos", st(gs, gs2, False))]
    K = {1: ("#D5E8DA", V, "#3F5A4B"), -1: ("#F7E0DB", "#93312A", "#75514C"), 0: ("#ECEFEB", T, Z)}
    return ('<div style="display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 6px; padding: 0 8px 8px">'
            + "".join(f'<div style="background: {K[k][0]}; padding: 13px 0 12px; display: flex; flex-direction: column; align-items: center; gap: 6px">'
                      f'<span style="{B}; font-weight: 800; font-size: 54px; line-height: .9; color: {K[k][1]}">{x}</span>'
                      f'<span style="{B}; font-weight: 600; font-size: 21px; line-height: 1; color: {T}; white-space: nowrap">{l}</span>'
                      f'<span style="{BC}; font-weight: 500; font-size: 22px; line-height: 1; color: {K[k][2]}; white-space: nowrap">{s}</span></div>'
                      for x, l, s, k in L) + "</div>")


def _num(v, casas=2):
    return f"{float(v):.{casas}f}".replace(".", ",")


def _jogadores(lista):
    o = ""
    for i, p in enumerate((lista or [])[:3]):
        g = " ".join(f"{int(round(v))}{s}" for s, v in p.get("scouts_pos", {}).items() if v > 0)
        r = " ".join(f"{int(round(v))}{s}" for s, v in p.get("scouts_neg", {}).items() if v > 0)
        sc = (f'<div style="{BC}; font-weight: 600; font-size: 25px; line-height: 1; word-spacing: .12em; white-space: nowrap; overflow: hidden">'
              f'<span style="color: #A9DDBD">{g}</span> <span style="color: #F2B3AA">{r}</span></div>') if (g or r) else ""
        o += (f'<div style="position: relative; height: 120px; box-sizing: border-box; padding-top: 13px; display: flex; flex-direction: column; gap: 8px; {"border-top: 2px solid rgba(255,255,255,.12)" if i else ""}">'
              f'<div style="{B}; font-weight: 700; font-size: 31px; line-height: 1; color: #fff; white-space: nowrap; max-width: 300px; overflow: hidden; text-overflow: ellipsis">{_h.escape(str(p["name"]))}</div>'
              f'<div style="{B}; font-weight: 500; font-size: 20px; line-height: 1; color: #B9BEC2; white-space: nowrap">média {_num(p["media_pts"])} · básica {_num(p["media_bas"])}</div>{sc}'
              f'<div style="position: absolute; right: 0; top: 10px; {B}; font-weight: 800; font-size: 40px; line-height: 1; color: {DC if i == 0 else C}">{_num(p["total_pts"])}</div></div>')
    if not o:
        o = f'<div style="height: 360px; display: flex; align-items: center; justify-content: center; {B}; font-weight: 600; font-size: 24px; color: #C9D6CD">Sem jogadores na planilha</div>'
    return f'<div style="background: linear-gradient(160deg, #26292D, #141618); padding: 4px 26px; box-shadow: 0 6px 14px rgba(0,0,0,.28)">{o}</div>'


def jogo_html(rodada, mandante, visitante, cor, placar, seq_h, seq_a, top_h, top_a, n=3):
    rgb, cy, nome_cor = RGB.get(cor, RGB["Verde"])
    ly = round(34 + 292 * cy / 2116)
    partes = str(placar or "").lower().replace("-", "x").split("x")
    g1, g2 = (partes[0].strip(), partes[1].strip()) if len(partes) == 2 else (str(placar), "")
    tit = lambda s: f'<h2 style="margin: 0; text-align: center; {B}; font-weight: 700; font-size: 29px; line-height: 1; color: {V}">{s}</h2>'
    cartao = lambda a, b: f'<div style="background: #fff; {SH}"><div style="padding: 10px 8px 12px">{a}</div>{b}</div>'
    plaq = lambda x, t: (f'<div style="{_ab(x, 376, 310, 60)}; box-sizing: border-box; background: {C}; transform: skewX(-10deg); display: flex; align-items: center; justify-content: center">'
                         f'<span style="transform: skewX(10deg); {BC}; font-weight: 700; font-size: {46 if len(_rotulo(t)) <= 12 else 38}px; line-height: 1; color: #141618; white-space: nowrap">{_h.escape(_rotulo(t))}</span></div>')
    th, ta = _conta(seq_h), _conta(seq_a)
    nt = not seq_h or not seq_a
    return _pagina(f"cena_{nome_cor}.jpg", f'''
<div style="{_ab(507, 0, 5, 42)}; {CAB}"></div>
<div style="{_ab(568, 0, 5, 42)}; {CAB}"></div>
<img src="{_img(f'sem_{nome_cor}.png')}" style="{_ab(471, 34, 138, 292)}; display: block; filter: drop-shadow(0 14px 22px rgba(0,0,0,.65))">
<div aria-hidden="true" style="{_ab(420, ly - 120, 240, 240)}; background: radial-gradient(circle, rgba({rgb},.5) 0%, rgba({rgb},.2) 38%, rgba({rgb},0) 70%); mix-blend-mode: screen"></div>
<img src="{_img('tcc_branco.png')}" style="{_ab(48, 32, 121, 88)}; display: block">
<div style="{_ab(660, 48, 372)}; text-align: right; {BC}; font-weight: 700; font-size: 32px; line-height: 1.12; color: {C}">Análise do Semáforo<br><span style="color: {DC}">{_h.escape(rodada)}</span></div>
<img src="{_escudo(mandante, 'h')}" style="{_ab(48, 52, 360, 360)}; display: block">
<img src="{_escudo(visitante, 'v')}" style="{_ab(672, 52, 360, 360)}; display: block">
{plaq(66, mandante)}
{plaq(704, visitante)}
<div style="{_ab(396, 378, 288)}; text-align: center; {PS}; font-size: 86px; line-height: .8; color: {C}; text-shadow: 0 4px 14px rgba(0,0,0,.6)">{_h.escape(g1)} <span style="color: {DC}; font-size: 54px; vertical-align: 10px">x</span> {_h.escape(g2)}</div>
<div style="{_ab(396, 454, 288)}; text-align: center; {BC}; font-weight: 600; font-size: 27px; line-height: 1; color: {C}">placar de referência</div>
<div style="{_ab(40, 560, 1000)}; display: flex; flex-direction: column; gap: 16px">
{tit(f'Últimos {n} jogos por mando')}
<div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 20px">{cartao(_linhas(seq_h, mandante, False), _numeros(th, ta, n, nt))}{cartao(_linhas(seq_a, visitante, True), _numeros(ta, th, n, nt))}</div>
</div>
<div style="{_ab(40, 984, 1000)}; display: flex; flex-direction: column; gap: 16px">
{tit(f'Quem mais somou pontos nas últimas {n} rodadas, por mando')}
<div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 20px">{_jogadores(top_h)}{_jogadores(top_a)}</div>
</div>''')
