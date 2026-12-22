"""Capa da Análise do Semáforo (visual v4, 21/12/2026).

Mostra os 10 jogos da rodada SEM revelar a cor de cada um: a surpresa fica para os slides de dentro.
A figura do semáforo vem de input/semaforo.png (a mesma do Canva). Sem esse arquivo, usa um desenho provisório.
Mesmo tamanho dos slides de jogo (1080 x 1440).
"""
import html
import os

import instagram_renderer as ir

CANVAS_W, CANVAS_H = ir.CANVAS_W, ir.CANVAS_H


def _img(path, mime="image/png"):
    b64 = ir.get_base64_of_bin_file(path)
    return f"data:{mime};base64,{b64}" if b64 else ""


def _semaforo_provisorio():
    def lamp(cy, c1, c2, c3):
        return f'''<g><rect x="20" y="{cy-92}" width="200" height="184" rx="22" fill="#2E3236" stroke="#55595E" stroke-width="5"/>
        <path d="M20 {cy-70} L-14 {cy-84} L-14 {cy+6} L20 {cy+20}Z M220 {cy-70} L254 {cy-84} L254 {cy+6} L220 {cy+20}Z" fill="#3A3E43"/>
        <circle cx="120" cy="{cy}" r="70" fill="#17191B"/>
        <circle cx="120" cy="{cy}" r="60" fill="url(#g{c1[1:]})"/>
        <circle cx="120" cy="{cy}" r="86" fill="{c2}" opacity=".18"/></g>'''
    grads = "".join(
        f'<radialGradient id="g{a[1:]}" cx="40%" cy="36%" r="70%"><stop offset="0" stop-color="{b}"/><stop offset=".55" stop-color="{a}"/><stop offset="1" stop-color="{c}"/></radialGradient>'
        for a, b, c in [("#E0402F", "#FFB3A6", "#8E1C12"), ("#F2BE2E", "#FFF0B5", "#A8770A"), ("#2FB463", "#B5F5CC", "#13693A")]
    )
    return f'''<svg viewBox="-20 0 280 590" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg"><defs>{grads}</defs>
    {lamp(100, "#E0402F", "#E0402F", "")}{lamp(295, "#F2BE2E", "#F2BE2E", "")}{lamp(490, "#2FB463", "#2FB463", "")}</svg>'''


def _base(round_label, foto=None):
    paper = _img(ir._project_path("input", "papel-amassado.jpg"), "image/jpeg")
    foto = foto or ir._project_path("input", "capa-estadio.png")
    foto_src = _img(foto, "image/jpeg" if foto.lower().endswith((".jpg", ".jpeg")) else "image/png")
    logo = "data:image/png;base64," + ir._trim_transparent_png(ir._project_path("input", "logo_tcc_branco.png"), max_size=(300, 300))
    luz = _img(ir._project_path("input", "semaforo.png"))
    f_med = ir.get_base64_of_bin_file(ir._project_path("assets", "fonts", "Barlow-Medium.ttf"))
    return round_label.split(" (")[0], paper, foto_src, logo, luz, f_med


_HEAD = """<!DOCTYPE html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Protest+Strike&family=Barlow+Condensed:wght@600;700&display=block">
<style>
@font-face {{ font-family:'BM'; src:url(data:font/ttf;base64,{f_med}); }}
* {{ box-sizing:border-box; margin:0; padding:0; }}
html, body {{ width:1080px; height:1440px; overflow:hidden; }}
.pt {{ font-family:'Protest Strike', Impact, sans-serif; text-transform:uppercase; letter-spacing:.014em; }}
.lab {{ font-family:'Barlow Condensed', Arial, sans-serif; font-weight:600; text-transform:uppercase; letter-spacing:.08em; }}
"""


def _cover_a(round_label, matches, foto=None):
    """Opção A: capa inteira escura (foto do estádio), jogos em faixas de vidro numeradas."""
    rodada, paper, foto_src, logo, luz, f_med = _base(round_label, foto)
    lin = ""
    for i, m in enumerate(list(matches)[:10]):
        lin += f'<div class="j"><span class="n pt">{i+1:02d}</span><img src="data:image/png;base64,{ir.get_team_logo_b64(m[0])}"><span class="x lab">x</span><img src="data:image/png;base64,{ir.get_team_logo_b64(m[1])}"></div>'
    return _HEAD.format(f_med=f_med) + f"""
body {{ position:relative; font-family:'BM',Arial,sans-serif; background:#F1EEE6 url('{paper}') center/cover; }}
.ph {{ position:absolute; inset:44px; background:url('{foto_src}') center 30%/cover no-repeat; }}
.ph:after {{ content:''; position:absolute; inset:0; background:
  linear-gradient(180deg, rgba(5,18,11,.35) 0%, rgba(5,18,11,.55) 32%, rgba(6,22,14,.93) 46%, #06160E 100%),
  linear-gradient(90deg, rgba(5,18,11,.85) 0%, rgba(5,18,11,.2) 70%); }}
.frame1 {{ position:absolute; inset:22px; border:3px solid #0F3D28; border-radius:6px; }}
.frame2 {{ position:absolute; inset:32px; border:1px solid #C8952A; border-radius:3px; }}
.glow {{ position:absolute; right:40px; top:70px; width:380px; height:560px; filter:blur(30px);
  background:radial-gradient(closest-side at 50% 16%, rgba(224,64,47,.55), transparent),
             radial-gradient(closest-side at 50% 50%, rgba(242,190,46,.42), transparent),
             radial-gradient(closest-side at 50% 84%, rgba(47,180,99,.50), transparent); }}
.luz {{ position:absolute; right:104px; top:84px; height:540px; filter:drop-shadow(0 20px 30px rgba(0,0,0,.6)); }}
.logo {{ position:absolute; left:88px; top:86px; height:70px; }}
.kick {{ position:absolute; left:88px; top:236px; font-size:30px; color:#E8BE55; }}
.tt {{ position:absolute; left:84px; top:278px; font-size:104px; line-height:.9; color:#F4EFE1; }}
.tt span {{ color:#E8BE55; }}
.sub {{ position:absolute; left:88px; top:490px; width:470px; font-size:26px; line-height:1.28; color:rgba(244,239,225,.82); }}
.hd {{ position:absolute; left:88px; right:88px; top:662px; display:flex; align-items:center; gap:22px; font-size:24px; color:#F4EFE1; }}
.hd:before, .hd:after {{ content:''; flex:1; height:1px; background:linear-gradient(90deg, transparent, #C8952A); }}
.hd:after {{ background:linear-gradient(90deg, #C8952A, transparent); }}
.g {{ position:absolute; left:84px; right:84px; top:716px; display:grid; grid-template-columns:1fr 1fr; gap:14px 18px; }}
.j {{ height:102px; display:flex; align-items:center; padding:0 26px 0 22px; gap:0; border-radius:14px;
  background:linear-gradient(180deg, rgba(255,255,255,.08), rgba(255,255,255,.03)); border:1px solid rgba(232,190,85,.32); }}
.j .n {{ font-size:28px; color:#E8BE55; width:44px; margin-right:-44px; }}
.j img:nth-of-type(1) {{ margin-left:auto; }} .j img:nth-of-type(2) {{ margin-right:auto; }}
.j img {{ width:80px; height:80px; object-fit:contain; filter:drop-shadow(0 4px 8px rgba(0,0,0,.45)); }}
.j .x {{ flex:none; padding:0 22px; font-size:28px; color:rgba(244,239,225,.5); }}
.cta {{ position:absolute; left:84px; right:84px; top:1316px; display:flex; justify-content:center; align-items:center; gap:18px; font-size:27px; color:#E8BE55; }}
.cta b {{ color:#F4EFE1; font-weight:600; }}
</style></head><body>
<div class="ph"></div><div class="frame1"></div><div class="frame2"></div>
<div class="glow"></div><img class="luz" src="{luz}">
<img class="logo" src="{logo}">
<div class="kick lab">{html.escape(rodada)} · Brasileirão</div>
<div class="tt pt">Análise do<br><span>Semáforo</span></div>
<div class="sub">Verde, amarelo ou vermelho: a leitura de cada jogo da rodada.</div>
<div class="hd lab">Os 10 jogos da rodada</div>
<div class="g">{lin}</div>
<div class="cta lab"><b>Qual é a cor de cada jogo?</b> Deslize
<svg width="58" height="34" viewBox="0 0 82 48"><path d="M0 24H64M44 4L68 24L44 44" fill="none" stroke="#E8BE55" stroke-width="8"/></svg></div>
</body></html>"""


def _cover_b(round_label, matches, foto=None):
    """Opção B: papel, faixa de foto com o semáforo inteiro dentro, jogos numerados em lista limpa (sem caixas)."""
    rodada, paper, foto_src, logo, luz, f_med = _base(round_label, foto)
    lin = ""
    for i, m in enumerate(list(matches)[:10]):
        lin += f'<div class="j"><span class="n pt">{i+1:02d}</span><img src="data:image/png;base64,{ir.get_team_logo_b64(m[0])}"><span class="x lab">x</span><img src="data:image/png;base64,{ir.get_team_logo_b64(m[1])}"></div>'
    return _HEAD.format(f_med=f_med) + f"""
body {{ position:relative; font-family:'BM',Arial,sans-serif; background:#F1EEE6 url('{paper}') center/cover; color:#14201B; }}
.frame1 {{ position:absolute; inset:22px; border:3px solid #0F3D28; border-radius:6px; }}
.frame2 {{ position:absolute; inset:32px; border:1px solid #C8952A; border-radius:3px; }}
.ph {{ position:absolute; left:44px; right:44px; top:44px; height:560px; background:url('{foto_src}') center 40%/cover no-repeat; }}
.ph:after {{ content:''; position:absolute; inset:0; background:linear-gradient(90deg, rgba(6,20,13,.95) 0%, rgba(6,20,13,.75) 55%, rgba(6,20,13,.45) 100%); }}
.glow {{ position:absolute; right:60px; top:80px; width:330px; height:490px; filter:blur(28px);
  background:radial-gradient(closest-side at 50% 16%, rgba(224,64,47,.5), transparent),
             radial-gradient(closest-side at 50% 50%, rgba(242,190,46,.38), transparent),
             radial-gradient(closest-side at 50% 84%, rgba(47,180,99,.45), transparent); }}
.luz {{ position:absolute; right:110px; top:84px; height:480px; filter:drop-shadow(0 18px 24px rgba(0,0,0,.55)); }}
.logo {{ position:absolute; left:88px; top:84px; height:68px; }}
.kick {{ position:absolute; left:88px; top:222px; font-size:29px; color:#E8BE55; }}
.tt {{ position:absolute; left:84px; top:262px; font-size:100px; line-height:.9; color:#F4EFE1; }}
.tt span {{ color:#E8BE55; }}
.sub {{ position:absolute; left:88px; top:466px; width:460px; font-size:25px; line-height:1.28; color:rgba(244,239,225,.82); }}
.bar {{ position:absolute; left:44px; right:44px; top:604px; height:6px; background:#0F3D28; }}
.hd {{ position:absolute; left:84px; right:84px; top:648px; display:flex; justify-content:space-between; align-items:baseline; }}
.hd .a {{ font-size:24px; color:#0F3D28; }} .hd .b {{ font-size:24px; color:#B07F1C; }}
.g {{ position:absolute; left:84px; right:84px; top:700px; display:grid; grid-template-columns:1fr 1fr; column-gap:56px; }}
.g:before {{ content:''; position:absolute; left:50%; top:10px; bottom:10px; width:1px; background:#C8952A; opacity:.7; }}
.j {{ height:116px; display:flex; align-items:center; gap:0; border-bottom:1px solid rgba(15,61,40,.22); }}
.j:nth-last-child(-n+2) {{ border-bottom:none; }}
.j .n {{ font-size:30px; color:#C8952A; width:46px; margin-right:-46px; }}
.j img:nth-of-type(1) {{ margin-left:auto; }} .j img:nth-of-type(2) {{ margin-right:auto; }}
.j img {{ width:88px; height:88px; object-fit:contain; }}
.j .x {{ flex:none; padding:0 22px; font-size:28px; color:#8A958F; }}
.div {{ position:absolute; left:78px; right:78px; top:1300px; height:2px; background:linear-gradient(90deg,transparent,#C8952A 15%,#C8952A 85%,transparent); }}
.div:after {{ content:''; position:absolute; left:50%; top:-6px; width:12px; height:12px; background:#C8952A; transform:translateX(-50%) rotate(45deg); }}
.cta {{ position:absolute; left:84px; right:84px; top:1326px; display:flex; justify-content:space-between; align-items:center; font-size:25px; color:#0F3D28; }}
</style></head><body>
<div class="frame1"></div><div class="frame2"></div>
<div class="ph"></div><div class="glow"></div><img class="luz" src="{luz}">
<img class="logo" src="{logo}">
<div class="kick lab">{html.escape(rodada)} · Brasileirão</div>
<div class="tt pt">Análise do<br><span>Semáforo</span></div>
<div class="sub">Verde, amarelo ou vermelho: a leitura de cada jogo da rodada.</div>
<div class="bar"></div>
<div class="hd lab"><span class="a">Os 10 jogos da rodada</span><span class="b">Qual é a cor de cada jogo?</span></div>
<div class="g">{lin}</div>
<div class="div"></div>
<div class="cta lab"><span>Deslize e descubra a luz de cada jogo</span>
<svg width="70" height="40" viewBox="0 0 82 48"><path d="M0 24H64M44 4L68 24L44 44" fill="none" stroke="#C8952A" stroke-width="9"/></svg></div>
</body></html>"""


def generate_cover_html(round_label, matches, foto=None, estilo="v6"):
    if estilo == "A":
        return _cover_a(round_label, matches, foto)
    if estilo == "B":
        return _cover_b(round_label, matches, foto)
    rodada = round_label.split(" (")[0]
    paper = _img(ir._project_path("input", "papel-amassado.jpg"), "image/jpeg")
    foto = foto or ir._project_path("input", "capa-estadio.png")
    foto_src = _img(foto, "image/jpeg" if foto.lower().endswith((".jpg", ".jpeg")) else "image/png")
    logo = "data:image/png;base64," + ir._trim_transparent_png(ir._project_path("input", "logo_tcc_branco.png"), max_size=(300, 300))
    luz_png = ir._project_path("input", "semaforo.png")
    luz = f'<img src="{_img(luz_png)}" style="height:100%;width:auto;display:block">' if os.path.exists(luz_png) else _semaforo_provisorio()
    f_med = ir.get_base64_of_bin_file(ir._project_path("assets", "fonts", "Barlow-Medium.ttf"))

    def jogo(m):
        h, a = m[0], m[1]
        return f'''<div class="jogo">
            <img src="data:image/png;base64,{ir.get_team_logo_b64(h)}" alt="{html.escape(h)}">
            <span class="x">x</span>
            <img src="data:image/png;base64,{ir.get_team_logo_b64(a)}" alt="{html.escape(a)}">
        </div>'''

    grid = "".join(jogo(m) for m in list(matches)[:10])

    return f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Protest+Strike&family=Barlow+Condensed:wght@600;700&display=block">
<style>
@font-face {{ font-family:'BM'; src:url(data:font/ttf;base64,{f_med}); }}
* {{ box-sizing:border-box; margin:0; padding:0; }}
html, body {{ width:{CANVAS_W}px; height:{CANVAS_H}px; overflow:hidden; }}
body {{ position:relative; font-family:'BM', Arial, sans-serif; background:#F1EEE6 url('{paper}') center/cover; color:#14201B; }}
.frame1 {{ position:absolute; inset:22px; border:3px solid #0F3D28; border-radius:6px; }}
.frame2 {{ position:absolute; inset:32px; border:1px solid #C8952A; border-radius:3px; }}
.pt {{ font-family:'Protest Strike', Impact, sans-serif; text-transform:uppercase; letter-spacing:.014em; }}
.lab {{ font-family:'Barlow Condensed', Arial, sans-serif; font-weight:600; text-transform:uppercase; letter-spacing:.08em; }}
.ph {{ position:absolute; left:44px; right:44px; top:44px; height:600px; background:url('{foto_src}') center 45%/cover no-repeat; }}
.ph:after {{ content:''; position:absolute; inset:0; background:linear-gradient(90deg, rgba(6,20,13,.94) 0%, rgba(6,20,13,.72) 52%, rgba(6,20,13,.30) 100%); }}
.glow {{ position:absolute; right:60px; top:110px; width:420px; height:560px;
  background:radial-gradient(closest-side at 30% 18%, rgba(224,64,47,.45), transparent 70%),
             radial-gradient(closest-side at 50% 50%, rgba(242,190,46,.38), transparent 70%),
             radial-gradient(closest-side at 70% 82%, rgba(47,180,99,.40), transparent 70%); filter:blur(18px); }}
.luz {{ position:absolute; right:110px; top:70px; height:620px; filter:drop-shadow(0 22px 26px rgba(0,0,0,.45)); }}
.logo {{ position:absolute; left:84px; top:82px; height:76px; }}
.kick {{ position:absolute; left:84px; top:236px; font-size:31px; color:#E8BE55; }}
.tt {{ position:absolute; left:80px; top:280px; font-size:108px; line-height:.9; color:#F4EFE1; }}
.tt span {{ color:#E8BE55; }}
.sub {{ position:absolute; left:84px; top:500px; width:470px; font-size:27px; line-height:1.25; color:rgba(244,239,225,.86); }}
.bar {{ position:absolute; left:44px; right:44px; top:644px; height:6px; background:#0F3D28; }}
.hd {{ position:absolute; left:80px; right:80px; top:690px; display:flex; justify-content:space-between; align-items:baseline; }}
.hd .a {{ font-size:23px; color:#0F3D28; }}
.hd .b {{ font-size:27px; color:#C8952A; }}
.grid {{ position:absolute; left:66px; right:66px; top:740px; display:grid; grid-template-columns:1fr 1fr; gap:14px 18px; }}
.jogo {{ height:104px; display:flex; align-items:center; justify-content:center; gap:34px;
  background:rgba(255,253,246,.62); border:1.5px solid #D8CFB6; border-bottom:4px solid #0F3D28; }}
.jogo img {{ width:94px; height:94px; object-fit:contain; }}
.jogo .x {{ font-family:'Barlow Condensed', Arial, sans-serif; font-weight:600; font-size:30px; color:#8A958F; }}
.div {{ position:absolute; left:78px; right:78px; top:1338px; height:2px; background:linear-gradient(90deg,transparent,#C8952A 15%,#C8952A 85%,transparent); }}
.div:after {{ content:''; position:absolute; left:50%; top:-6px; width:12px; height:12px; background:#C8952A; transform:translateX(-50%) rotate(45deg); }}
.cta {{ position:absolute; left:80px; right:80px; top:1356px; display:flex; justify-content:space-between; align-items:center; }}
.cta .t {{ font-size:25px; color:#0F3D28; }}
</style></head><body>
<div class="frame1"></div><div class="frame2"></div>
<div class="ph"></div>
<div class="glow"></div>
<div class="luz">{luz}</div>
<img class="logo" src="{logo}" alt="TCC">
<div class="kick lab">{html.escape(rodada)} · Brasileirão</div>
<div class="tt pt">Análise do<br><span>Semáforo</span></div>
<div class="sub">Verde, amarelo ou vermelho: a leitura de cada jogo da rodada.</div>
<div class="bar"></div>
<div class="hd lab"><span class="a">Os 10 jogos da rodada</span><span class="b">Qual é a cor de cada jogo?</span></div>
<div class="grid">{grid}</div>
<div class="div"></div>
<div class="cta lab"><span class="t">Deslize e descubra a luz de cada jogo</span>
<svg width="74" height="42" viewBox="0 0 82 48"><path d="M0 24H64M44 4L68 24L44 44" fill="none" stroke="#C8952A" stroke-width="9" stroke-linecap="square"/></svg></div>
</body></html>"""
