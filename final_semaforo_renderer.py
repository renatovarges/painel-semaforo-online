"""Arte final da Análise do Semáforo, 22/12/2026. Quatro modelos (estilo):

"estadio"      a predileta (modelo da rodada 17): estádio no degradê, escudos em círculos brancos, semáforo no centro, foto embaixo
"perspectiva"  a mesma predileta, com os escudos em perspectiva no lugar dos círculos
"faixas"       papel claro, uma faixa para cada luz (vermelha, amarela, verde), escudos em perspectiva dentro da faixa
"noite"        fundo escuro de estádio, três colunas acesas (vermelho, amarelo, verde), escudos em perspectiva

Os jogos entram com a cor de cada um. Dia, estádio e horário aparecem quando houver (ge ou digitado na plataforma).
Tamanho 1080 x 1440.
"""
import html
import os

import instagram_renderer as ir

CANVAS_W, CANVAS_H = ir.CANVAS_W, ir.CANVAS_H
ORDEM = {"Vermelho": 0, "Amarelo": 1, "Verde": 2}
LUZ = {"Vermelho": ("#E0402F", "#FFB3A6", "#8E1C12", "Luz vermelha"),
       "Amarelo": ("#F2BE2E", "#FFF0B5", "#A8770A", "Luz amarela"),
       "Verde": ("#2FB463", "#B5F5CC", "#13693A", "Luz verde")}
ESTILOS = ["estadio", "perspectiva", "faixas", "noite"]


def _img(path, mime="image/png"):
    b64 = ir.get_base64_of_bin_file(path)
    return f"data:{mime};base64,{b64}" if b64 else ""


def _fonte(nome, arquivo, fmt):
    b64 = ir.get_base64_of_bin_file(ir._project_path("assets", "fonts", arquivo))
    return f"@font-face {{ font-family:'{nome}'; src:url(data:font/{fmt};base64,{b64}); }}" if b64 else ""


_CACHE_BORDA = {}


def _com_borda(path, frac=0.055):
    """Escudo com contorno branco grosso (como um adesivo recortado)."""
    if path in _CACHE_BORDA:
        return _CACHE_BORDA[path]
    import base64, io
    from PIL import Image, ImageFilter
    im = Image.open(path).convert("RGBA")
    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
    im.thumbnail((420, 420))
    r = max(4, int(max(im.size) * frac))
    pad = r + 4
    base = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    base.paste(im, (pad, pad), im)
    a = base.split()[3].point(lambda v: 255 if v > 40 else 0)
    contorno = a.filter(ImageFilter.MaxFilter(2 * r + 1)).filter(ImageFilter.GaussianBlur(1.2))
    branco = Image.new("RGBA", base.size, (255, 255, 255, 255))
    branco.putalpha(contorno)
    branco.alpha_composite(base)
    buf = io.BytesIO()
    branco.save(buf, format="PNG")
    out = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
    _CACHE_BORDA[path] = out
    return out


def _persp(time, lado, borda=True):
    p = ir._project_path("assets", "teams_perspectiva", f"{ir._normalize_team_slug(time)}_{lado}.png")
    if os.path.exists(p):
        return _com_borda(p) if borda else "data:image/png;base64," + ir._trim_transparent_png(p, max_size=(420, 420))
    return "data:image/png;base64," + ir.get_team_logo_b64(time)


_CACHE_CIRC = {}
# ajuste fino por escudo, quando o desenho engana a conta (escala, deslocamento x, deslocamento y, em fração do círculo)
AJUSTE_ESCUDO = {
    "athletico_pr": (1.05, 0.0, 0.0),   # escudo torto e vazado: um pouco maior para não parecer pequeno
}


def _caminho_escudo(time):
    slug = ir._normalize_team_slug(time)
    for pasta in ("teams_iguais", "teams"):
        p = ir._project_path("assets", pasta, f"{slug}.png")
        if os.path.exists(p):
            return p
    return None


def _plano(time, lado=400, raio=0.41, maior=0.86):
    """Escudo pronto para o círculo branco: centralizado pelo próprio desenho e do tamanho certo,
    sem encostar na borda (nenhum ponto do escudo passa de 'raio' do centro) nem ficar grande demais."""
    p = _caminho_escudo(time)
    if not p:
        return "data:image/png;base64," + ir.get_team_logo_b64(time)
    if p in _CACHE_CIRC:
        return _CACHE_CIRC[p]
    import base64, io
    import numpy as np
    from PIL import Image
    im = Image.open(p).convert("RGBA")
    a = np.asarray(im)[..., 3]
    ys, xs = np.where(a > 30)
    if len(xs) == 0:
        return "data:image/png;base64," + ir.get_team_logo_b64(time)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    # centro = centro do menor círculo que cobre o escudo inteiro: escudos largos em cima e em bico embaixo
    # (SÃO PAULO, FLAMENGO, FORTALEZA, ATHLETICO) descem um pouco e ficam com a mesma folga em toda a volta
    # na horizontal, o meio do desenho (de ponta a ponta): escudos tortos como o do ATHLETICO não vão para a esquerda
    cx = (x0 + x1) / 2.0
    borda = []
    for yy in range(int(y0), int(y1) + 1, max(1, (int(y1) - int(y0)) // 300)):
        lin = np.where(a[yy] > 30)[0]
        if len(lin):
            borda += [(lin[0], yy), (lin[-1], yy)]
    hc = np.array(borda, dtype=np.float64)
    cands = np.linspace(y0, y1, 121)
    dist = [np.max(np.hypot(hc[:, 0] - cx, hc[:, 1] - c)) for c in cands]
    cy = float(cands[int(np.argmin(dist))])
    r_env = float(min(dist))
    area = float(len(xs))
    esc = min(0.74 * lado / np.sqrt(area), 0.415 * lado / r_env, 0.88 * lado / max(x1 - x0, y1 - y0))
    k, dx, dy = AJUSTE_ESCUDO.get(os.path.splitext(os.path.basename(p))[0], (1.0, 0.0, 0.0))
    esc *= k
    cx -= dx * lado / esc
    cy -= dy * lado / esc
    w, h = max(1, round(im.width * esc)), max(1, round(im.height * esc))
    pequeno = im.resize((w, h), Image.LANCZOS)
    tela = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
    tela.alpha_composite(pequeno, (round(lado / 2 - cx * esc), round(lado / 2 - cy * esc)))
    buf = io.BytesIO()
    tela.save(buf, format="PNG")
    out = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
    _CACHE_CIRC[p] = out
    return out


def _base_css():
    return (_fonte("PS", "ProtestStrike.woff2", "woff2") + _fonte("BC", "BarlowCondensed-Bold.woff2", "woff2") + """
* { box-sizing:border-box; margin:0; padding:0; }
html, body { width:1080px; height:1440px; overflow:hidden; }
body { position:relative; color:#0F3D28; }
.ps { font-family:'PS','Protest Strike', Impact, sans-serif; text-transform:uppercase; }
.bc { font-family:'BC','Barlow Condensed', Arial, sans-serif; font-weight:700; text-transform:uppercase; }
.abs { position:absolute; }
""")


def _rodape(cor="#0F3D28", ouro="#C8952A", top=1322):
    return (f'<div class="abs bc" style="left:0;right:0;top:{top}px;text-align:center;font-size:46px;letter-spacing:.02em;text-transform:none;color:{cor}">@renatovargesprof</div>'
            f'<div class="abs" style="left:0;right:0;top:{top + 62}px;display:flex;align-items:center;justify-content:center;gap:18px">'
            f'<i style="display:block;width:120px;height:2px;background:linear-gradient(90deg,transparent,{ouro})"></i>'
            f'<span class="bc" style="font-size:22px;letter-spacing:.22em;color:{ouro}">Treinando Campeões de Cartola</span>'
            f'<i style="display:block;width:120px;height:2px;background:linear-gradient(270deg,transparent,{ouro})"></i></div>')


def _cabecalho(rodada, ano, claro=True, top_logo=30):
    cor = "#0F3D28" if claro else "#F4EFE1"
    logo_arq = "logo_tcc.png" if claro else "logo_tcc_branco.png"
    logo_p = ir._project_path("input", logo_arq)
    if not os.path.exists(logo_p):
        logo_p = ir._project_path("input", "logo_tcc.png")
    logo = "data:image/png;base64," + ir._trim_transparent_png(logo_p, max_size=(420, 420))
    return (f'<img class="abs" src="{logo}" style="left:50%;top:{top_logo}px;height:106px;transform:translateX(-50%)">'
            f'<div class="abs ps" style="left:0;right:0;top:{top_logo + 116}px;text-align:center;font-size:96px;line-height:1;color:{cor}">Análise do Semáforo</div>'
            f'<div class="abs bc" style="left:0;right:0;top:{top_logo + 222}px;text-align:center;font-size:34px;letter-spacing:.04em;color:{"#1F5233" if claro else "#E8BE55"}">'
            f'{html.escape(rodada)} · Brasileirão {html.escape(str(ano))}</div>')


def _info(info, cor="#fff", sombra=True, tam=24):
    if not info:
        return f'<div style="height:{tam + 6}px"></div>'
    sh = "text-shadow:0 2px 6px rgba(0,0,0,.6);" if sombra else ""
    return f'<div class="bc" style="font-size:{tam}px;letter-spacing:.02em;color:{cor};{sh}white-space:nowrap;height:{tam + 6}px">{html.escape(info.upper())}</div>'


# ---------------------------------------------------------------- estádio (a predileta) e perspectiva
def _estadio(rodada, ano, js, perspectiva=False):
    fundo = _img(ir._project_path("input", "fundo_final_semaforo.jpg"), "image/jpeg")
    luz = _img(ir._project_path("input", "semaforo.png"))
    foto = _img(ir._project_path("input", "foto_renato.png"))
    y0, dy = 378, 165
    blocos = ""
    for i, (h, a, _c, info) in enumerate(js):
        cx = 225 if i % 2 == 0 else 855
        y = y0 + (i // 2) * dy
        if perspectiva:
            par = (f'<img src="{_persp(h, "h")}" style="width:132px;height:132px;object-fit:contain;filter:drop-shadow(0 8px 12px rgba(0,0,0,.45))">'
                   f'<span class="ps" style="font-size:44px;color:#fff;text-shadow:0 2px 8px rgba(0,0,0,.45)">x</span>'
                   f'<img src="{_persp(a, "v")}" style="width:132px;height:132px;object-fit:contain;filter:drop-shadow(0 8px 12px rgba(0,0,0,.45))">')
        else:
            esc = lambda t: (f'<span style="width:112px;height:112px;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center;'
                             f'box-shadow:0 6px 14px rgba(0,0,0,.35)"><img src="{_plano(t)}" style="width:100%;height:100%;object-fit:contain"></span>')
            par = f'{esc(h)}<span class="ps" style="font-size:44px;color:#fff;text-shadow:0 2px 8px rgba(0,0,0,.45)">x</span>{esc(a)}'
        blocos += (f'<div class="abs" style="left:{cx - 210}px;top:{y}px;width:420px;text-align:center">{_info(info)}'
                   f'<div style="margin-top:8px;display:flex;align-items:center;justify-content:center;gap:16px">{par}</div></div>')
    return (f'<body style="background:#F1EEE6 url(\'{fundo}\') center/100% 100%">' + _cabecalho(rodada, ano)
            + f'<img class="abs" src="{luz}" style="left:50%;top:392px;height:440px;transform:translateX(-50%);filter:drop-shadow(0 18px 22px rgba(0,0,0,.45))">'
            + blocos
            + f'<img class="abs" src="{foto}" style="left:50%;top:944px;width:412px;transform:translateX(-50%);filter:drop-shadow(0 10px 22px rgba(0,0,0,.35))">'
            + _rodape() + '</body>')


# ---------------------------------------------------------------- faixas (papel claro)
def _faixas(rodada, ano, js):
    paper = _img(ir._project_path("input", "papel-amassado.jpg"), "image/jpeg")
    foto = _img(ir._project_path("input", "foto_renato.png"))
    grupos = {c: [j for j in js if j[2] == c] for c in ("Vermelho", "Amarelo", "Verde")}
    y = 318
    corpo = ""
    for c, lista in grupos.items():
        if not lista:
            continue
        base, claro, escuro, nome = LUZ[c]
        linhas = (len(lista) + 2) // 3
        h = 74 + linhas * 160
        corpo += (f'<div class="abs" style="left:56px;right:56px;top:{y}px;height:{h}px;border-radius:20px;overflow:hidden;'
                  f'background:linear-gradient(100deg,{base}26,{base}10 60%,rgba(255,253,246,.5));box-shadow:inset 0 0 0 2px {base}66,0 10px 26px rgba(15,40,28,.10)">'
                  f'<div class="abs" style="left:0;top:0;bottom:0;width:10px;background:{base}"></div></div>'
                  f'<div class="abs" style="left:96px;top:{y + 22}px;display:flex;align-items:center;gap:14px">'
                  f'<span style="width:34px;height:34px;border-radius:50%;background:radial-gradient(circle at 38% 32%,{claro},{base} 55%,{escuro});box-shadow:0 0 18px {base}"></span>'
                  f'<span class="bc" style="font-size:30px;letter-spacing:.14em;color:{escuro}">{nome}</span>'
                  f'<span class="bc" style="font-size:24px;letter-spacing:.06em;color:#5A6B62">· {len(lista)} {"jogo" if len(lista) == 1 else "jogos"}</span></div>')
        for i, (hh, aa, _c, info) in enumerate(lista):
            col, lin = i % 3, i // 3
            n_lin = min(3, len(lista) - lin * 3)
            cx = 540 + (col - (n_lin - 1) / 2) * 312
            yy = y + 70 + lin * 160
            corpo += (f'<div class="abs" style="left:{cx - 150:.0f}px;top:{yy}px;width:300px;text-align:center">{_info(info, escuro, False, 20)}'
                      f'<div style="margin-top:4px;display:flex;align-items:center;justify-content:center;gap:8px">'
                      f'<img src="{_persp(hh, "h")}" style="width:118px;height:118px;object-fit:contain;filter:drop-shadow(0 8px 10px rgba(15,40,28,.28))">'
                      f'<span class="ps" style="font-size:34px;color:{escuro}">x</span>'
                      f'<img src="{_persp(aa, "v")}" style="width:118px;height:118px;object-fit:contain;filter:drop-shadow(0 8px 10px rgba(15,40,28,.28))"></div></div>')
        y += h + 22
    return (f'<body style="background:#F1EEE6 url(\'{paper}\') center/cover">'
            + '<div class="abs" style="inset:22px;border:3px solid #0F3D28;border-radius:6px"></div>'
            + '<div class="abs" style="inset:32px;border:1px solid #C8952A;border-radius:3px"></div>'
            + _cabecalho(rodada, ano, top_logo=44).replace("font-size:96px", "font-size:88px")
            + corpo
            + f'<img class="abs" src="{foto}" style="right:60px;bottom:44px;width:210px;-webkit-mask-image:linear-gradient(180deg,#000 85%,transparent);filter:drop-shadow(0 8px 16px rgba(0,0,0,.25))">'
            + '<div class="abs bc" style="left:80px;top:1318px;font-size:42px;text-transform:none;color:#0F3D28">@renatovargesprof</div>'
            + '<div class="abs bc" style="left:80px;top:1368px;font-size:21px;letter-spacing:.2em;color:#C8952A">Treinando Campeões de Cartola</div>'
            + '</body>')


# ---------------------------------------------------------------- noite (fundo escuro, três colunas acesas)
def _noite(rodada, ano, js):
    fundo = _img(ir._project_path("input", "fundo_final_semaforo.jpg"), "image/jpeg")
    foto = _img(ir._project_path("input", "foto_renato.png"))
    corpo = ""
    maxn = max([len([j for j in js if j[2] == c]) for c in LUZ] + [1])
    alt = 190 + maxn * 150
    for k, c in enumerate(("Vermelho", "Amarelo", "Verde")):
        base, claro, escuro, nome = LUZ[c]
        cx = 196 + k * 344
        lista = [j for j in js if j[2] == c]
        corpo += (f'<div class="abs" style="left:{cx - 160}px;top:356px;width:320px;height:{alt}px;border-radius:26px;'
                  f'background:linear-gradient(180deg,{base}40,{base}12 40%,rgba(255,255,255,.03));box-shadow:inset 0 0 0 1.5px {base}80"></div>'
                  f'<div class="abs" style="left:{cx - 58}px;top:318px;width:116px;height:116px;border-radius:50%;background:#16191B;box-shadow:0 10px 24px rgba(0,0,0,.6)"></div>'
                  f'<div class="abs" style="left:{cx - 48}px;top:328px;width:96px;height:96px;border-radius:50%;'
                  f'background:radial-gradient(circle at 38% 32%,{claro},{base} 55%,{escuro});box-shadow:0 0 40px {base},0 0 90px {base}80"></div>'
                  f'<div class="abs bc" style="left:{cx - 160}px;top:448px;width:320px;text-align:center;font-size:28px;letter-spacing:.16em;color:{claro}">{nome}</div>')
        for i, (hh, aa, _c, info) in enumerate(lista[:5]):
            yy = 500 + i * 150
            corpo += (f'<div class="abs" style="left:{cx - 160}px;top:{yy}px;width:320px;text-align:center">{_info(info, "#F4EFE1", True, 19)}'
                      f'<div style="margin-top:2px;display:flex;align-items:center;justify-content:center;gap:6px">'
                      f'<img src="{_persp(hh, "h")}" style="width:110px;height:110px;object-fit:contain;filter:drop-shadow(0 8px 12px rgba(0,0,0,.55))">'
                      f'<span class="ps" style="font-size:32px;color:#F4EFE1">x</span>'
                      f'<img src="{_persp(aa, "v")}" style="width:110px;height:110px;object-fit:contain;filter:drop-shadow(0 8px 12px rgba(0,0,0,.55))"></div></div>')
    return (f'<body style="background:#06140D">'
            + f'<div class="abs" style="inset:0;background:url(\'{fundo}\') center/100% 100%;filter:grayscale(1) brightness(.32)"></div>'
            + '<div class="abs" style="inset:0;background:radial-gradient(80% 50% at 50% 55%,rgba(15,61,40,.35),rgba(4,12,8,.85))"></div>'
            + _cabecalho(rodada, ano, claro=False)
            + corpo
            + f'<img class="abs" src="{foto}" style="left:50%;bottom:122px;width:270px;transform:translateX(-50%);-webkit-mask-image:linear-gradient(180deg,#000 80%,transparent);filter:drop-shadow(0 10px 22px rgba(0,0,0,.6))">'
            + _rodape("#F4EFE1", "#E8BE55", top=1330) + '</body>')


def generate_final_html(round_label, jogos, ano="2027", estilo="estadio"):
    """jogos: lista de (mandante, visitante, cor) ou (mandante, visitante, cor, info)."""
    rodada = round_label.split(" (")[0]
    js = [tuple(j) + ("",) * (4 - len(j)) for j in list(jogos)[:10]]
    js.sort(key=lambda j: ORDEM.get(j[2], 1))
    if estilo == "faixas":
        corpo = _faixas(rodada, ano, js)
    elif estilo == "noite":
        corpo = _noite(rodada, ano, js)
    else:
        corpo = _estadio(rodada, ano, js, perspectiva=(estilo == "perspectiva"))
    return (f'<!DOCTYPE html><html><head><meta charset="utf-8">'
            f'<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Protest+Strike&family=Barlow+Condensed:wght@700&display=block">'
            f'<style>{_base_css()}</style></head>{corpo}</html>')


# ---------------------------------------------------------------- vídeo do YouTube (16:9, revelação jogo a jogo)
ORDEM_REVELA = [8, 9, 6, 7, 4, 5, 2, 3, 0, 1]   # de baixo para cima, em zigue-zague: esquerda, direita...


def generate_video_html(round_label, jogos, ano="2027", mostrar=10):
    """Arte 1920x1080 para o vídeo. 'mostrar' = quantos confrontos aparecem (1..10), revelados de baixo
    para cima em zigue-zague (esquerda, direita). O espaço abaixo do semáforo fica livre para a câmera."""
    rodada = round_label.split(" (")[0]
    js = [tuple(j) + ("",) * (4 - len(j)) for j in list(jogos)[:10]]
    js.sort(key=lambda j: ORDEM.get(j[2], 1))
    visiveis = set(ORDEM_REVELA[:max(0, min(mostrar, 10))])
    fundo = _img(ir._project_path("input", "fundo_video_semaforo.jpg"), "image/jpeg")
    luz = _img(ir._project_path("input", "semaforo.png"))
    logo = "data:image/png;base64," + ir._trim_transparent_png(ir._project_path("input", "logo_tcc.png"), max_size=(420, 420))
    y0, dy = 178, 178
    blocos = ""
    for i, (h, a, _c, info) in enumerate(js):
        if i not in visiveis:
            continue
        cx = 330 if i % 2 == 0 else 1590
        y = y0 + (i // 2) * dy
        esc = lambda t: (f'<span style="width:118px;height:118px;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center;'
                         f'box-shadow:0 0 0 4px rgba(255,255,255,.35),0 8px 18px rgba(0,0,0,.38)"><img src="{_plano(t)}" style="width:100%;height:100%"></span>')
        blocos += (f'<div class="abs" style="left:{cx - 260}px;top:{y}px;width:520px;text-align:center">{_info(info, tam=27)}'
                   f'<div style="margin-top:10px;display:flex;align-items:center;justify-content:center;gap:22px">{esc(h)}'
                   f'<span class="ps" style="font-size:50px;color:#fff;text-shadow:0 2px 8px rgba(0,0,0,.45)">x</span>{esc(a)}</div></div>')
    corpo = (f'<body style="width:1920px;height:1080px;background:url(\'{fundo}\') center/100% 100%">'
             f'<img class="abs" src="{logo}" style="left:56px;top:14px;height:118px">'
             f'<div class="abs ps" style="left:236px;top:26px;font-size:86px;line-height:1;color:#0F3D28">Análise do Semáforo</div>'
             f'<div class="abs bc" style="right:70px;top:46px;font-size:38px;letter-spacing:.03em;color:#0F3D28">'
             f'{html.escape(rodada.upper())} · BRASILEIRÃO {html.escape(str(ano))}</div>'
             f'<img class="abs" src="{luz}" style="left:50%;top:176px;height:470px;transform:translateX(-50%);filter:drop-shadow(0 18px 22px rgba(0,0,0,.45))">'
             + blocos + '</body>')
    # fonte do Canva dele (Decalotype) no lugar da fonte do Instagram
    dec = _fonte("DecBlack", "Decalotype-Black.otf", "opentype") + _fonte("DecBold", "Decalotype-Bold.otf", "opentype")
    return (f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{_base_css()}{dec}'
            f'.ps{{font-family:"DecBlack",Arial,sans-serif!important;letter-spacing:0!important;}}'
            f'.bc{{font-family:"DecBold",Arial,sans-serif!important;}}'
            f'html,body{{width:1920px!important;height:1080px!important;}}</style></head>{corpo}</html>')
