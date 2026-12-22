import base64
import html
import io
import os


CANVAS_W = 1080
CANVAS_H = 1440

THEME_COLORS = {
    "Verde": {"primary": "#2F7C56", "surface": "#E3F1E9", "border": "#BED8C8", "label": "Luz Verde"},
    "Amarelo": {"primary": "#C6A123", "surface": "#F8F0CF", "border": "#E3CF86", "label": "Luz Amarela"},
    "Vermelho": {"primary": "#9D2222", "surface": "#F5DFDF", "border": "#DDB1B1", "label": "Luz Vermelha"},
}

SHORT_TEAM_NAMES = {
    "Red Bull Bragantino": "Bragantino",
    "Athletico-PR": "Athletico-PR",
}


def _project_path(*parts: str) -> str:
    return os.path.join(os.path.dirname(__file__), *parts)


def get_base64_of_bin_file(path: str) -> str:
    if not os.path.exists(path):
        return ""
    with open(path, "rb") as file:
        return base64.b64encode(file.read()).decode()


def _trim_transparent_png(path: str, max_size=(480, 480)) -> str:
    try:
        from PIL import Image

        image = Image.open(path).convert("RGBA")
        bbox = image.getbbox()
        if bbox:
            image = image.crop(bbox)
        image.thumbnail(max_size, Image.Resampling.LANCZOS)
        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        return base64.b64encode(buffer.getvalue()).decode()
    except Exception:
        return get_base64_of_bin_file(path)


def _normalize_team_slug(team_name: str) -> str:
    import unicodedata

    normalized = unicodedata.normalize("NFKD", team_name.lower()).encode("ascii", "ignore").decode("utf-8")
    normalized = normalized.replace(" ", "_").replace("-", "_")
    if normalized == "atletico":
        normalized = "atletico_mg"
    return normalized


def get_team_logo_b64(team_name: str) -> str:
    slug = _normalize_team_slug(team_name)
    for folder in ("teams_iguais",):
        same = _project_path("assets", folder, f"{slug}.png")
        if os.path.exists(same):
            return get_base64_of_bin_file(same)
    candidates = [
        _project_path("assets", "teams", f"{slug}.png"),
        _project_path("assets", "teams", f"{team_name.lower().replace(' ', '_')}.png"),
    ]
    for candidate in candidates:
        if os.path.exists(candidate):
            return _trim_transparent_png(candidate, max_size=(520, 520))
    return ""


def _team_label(team_name: str) -> str:
    return SHORT_TEAM_NAMES.get(team_name, team_name)


def _hex_to_rgba(hex_color: str, alpha: float) -> str:
    hex_color = hex_color.lstrip("#")
    if len(hex_color) != 6:
        return f"rgba(0, 0, 0, {alpha})"
    r = int(hex_color[0:2], 16)
    g = int(hex_color[2:4], 16)
    b = int(hex_color[4:6], 16)
    return f"rgba({r}, {g}, {b}, {alpha})"


def _result_class(team_goals: int, opponent_goals: int) -> str:
    if team_goals > opponent_goals:
        return "win"
    if team_goals == opponent_goals:
        return "draw"
    return "loss"


def _metric_color(label: str, value: float, scale_max: float) -> str:
    if label == "Media GS":
        return "#27ae60" if value < 1.0 else "#c0392b"
    if label in ("Pontos", "SG"):
        return "#27ae60" if value > (scale_max * 0.5) else "#c0392b"
    return "#27ae60" if value >= 1.0 else "#c0392b"


def _metric_rows(comp_home, comp_away, num_matches):
    rows = [
        ("Pontos", int(round(comp_home["pontos"])), int(round(comp_away["pontos"])), max(num_matches * 3, 1), "{:d}"),
        ("Media GM", float(comp_home["media_gm"]), float(comp_away["media_gm"]), 3.0, "{:.1f}"),
        ("Media GS", float(comp_home["media_gs"]), float(comp_away["media_gs"]), 3.0, "{:.1f}"),
        ("SG", int(round(comp_home["sg"])), int(round(comp_away["sg"])), max(num_matches, 1), "{:d}"),
    ]

    html_rows = []
    for label, home_value, away_value, scale_max, fmt in rows:
        home_width = min((float(home_value) / scale_max) * 100, 100)
        away_width = min((float(away_value) / scale_max) * 100, 100)
        home_color = _metric_color(label, float(home_value), scale_max)
        away_color = _metric_color(label, float(away_value), scale_max)
        home_text = fmt.format(home_value).replace(".", ",")
        away_text = fmt.format(away_value).replace(".", ",")
        html_rows.append(
            f"""
            <div class="metric-row">
                <div class="metric-side left">
                    <span class="metric-value" style="color:{home_color}">{home_text}</span>
                    <div class="metric-bar-wrap"><div class="metric-bar" style="width:{home_width:.0f}%; background:linear-gradient(90deg, {home_color}55, {home_color})"></div></div>
                </div>
                <div class="metric-label">{label}</div>
                <div class="metric-side right">
                    <div class="metric-bar-wrap away"><div class="metric-bar" style="width:{away_width:.0f}%; background:linear-gradient(90deg, {away_color}55, {away_color})"></div></div>
                    <span class="metric-value" style="color:{away_color}">{away_text}</span>
                </div>
            </div>
            """
        )
    return "".join(html_rows)


def _render_result_circles(seq_games):
    if not seq_games:
        return '<div class="result-circles empty"></div>'

    circles = []
    for game in reversed(seq_games):
        css = _result_class(game["team_goals"], game["opponent_goals"])
        code = "V" if css == "win" else "E" if css == "draw" else "D"
        circles.append(f'<span class="result-circle {css}">{code}</span>')
    return f'<div class="result-circles">{"".join(circles)}</div>'


def _render_sequence_rows(seq_games, primary_team):
    if not seq_games:
        return '<div class="seq-empty">Sem jogos suficientes</div>'

    primary_logo = get_team_logo_b64(primary_team)
    rows = []
    for game in seq_games:
        opponent_logo = get_team_logo_b64(game["opponent"])
        css = _result_class(game["team_goals"], game["opponent_goals"])
        is_away = str(game.get("mando", "")).lower() in ["visitante", "fora"]

        if is_away:
            home_name = game["opponent"]
            away_name = primary_team
            home_logo = opponent_logo
            away_logo = primary_logo
            score_text = f'{game["opponent_goals"]}-{game["team_goals"]}'
        else:
            home_name = primary_team
            away_name = game["opponent"]
            home_logo = primary_logo
            away_logo = opponent_logo
            score_text = f'{game["team_goals"]}-{game["opponent_goals"]}'

        rows.append(
            f"""
            <div class="seq-row">
                <div class="seq-name home">{html.escape(_team_label(home_name))}</div>
                <div class="seq-shield"><img src="data:image/png;base64,{home_logo}" alt=""></div>
                <div class="seq-score {css}">{score_text}</div>
                <div class="seq-shield"><img src="data:image/png;base64,{away_logo}" alt=""></div>
                <div class="seq-name away">{html.escape(_team_label(away_name))}</div>
            </div>
            """
        )
    return "".join(rows)


def _render_sequence_panel(team_name, seq_games):
    return f"""
    <div class="seq-panel">
        <div class="seq-list">
            {_render_sequence_rows(seq_games, team_name)}
        </div>
    </div>
    """


def _render_phrase_box(team_name, phrases):
    shield = get_team_logo_b64(team_name)
    items = "".join(f"<li>{html.escape(phrase)}</li>" for phrase in phrases)
    return f"""
    <div class="phrase-box">
        <div class="phrase-box-header">
            <img src="data:image/png;base64,{shield}" alt="{html.escape(team_name)}">
            <h3>{html.escape(_team_label(team_name))}</h3>
        </div>
        <ul class="phrase-list">{items}</ul>
    </div>
    """


def _render_spotlight_players(players, team_name):
    if not players:
        return ""

    shield = get_team_logo_b64(team_name)
    rows = []
    for player in players[:3]:
        scouts_pos = "".join(
            f'<span class="scout-token positive">{int(round(value))}{html.escape(stat)}</span>'
            for stat, value in player["scouts_pos"].items() if value > 0
        )
        scouts_neg = "".join(
            f'<span class="scout-token negative">{int(round(value))}{html.escape(stat)}</span>'
            for stat, value in player["scouts_neg"].items() if value > 0
        )
        pts = f'{player["total_pts"]:.2f}'.replace(".", ",")
        med = f'{player["media_pts"]:.2f}'.replace(".", ",")
        bas = f'{player["media_bas"]:.2f}'.replace(".", ",")
        rows.append(
            f"""
            <div class="spotlight-row">
                <div class="spotlight-row-head">
                    <div class="spotlight-name">{html.escape(player["name"])}</div>
                    <div class="spotlight-points">{pts}</div>
                </div>
                <div class="spotlight-meta">Média {med} · Básica {bas}</div>
                <div class="spotlight-scouts">{scouts_pos}{scouts_neg}</div>
            </div>
            """
        )

    return f"""
    <div class="spotlight-card">
        <div class="spotlight-top">
            <span class="spotlight-badge"><img src="data:image/png;base64,{shield}" alt="{html.escape(team_name)}"></span>
            <div class="spotlight-team">{html.escape(_team_label(team_name).upper())}</div>
        </div>
        <div class="spotlight-list">
            {"".join(rows)}
        </div>
    </div>
    """


def generate_instagram_html(
    round_label,
    team_home,
    team_away,
    color_theme,
    placar_ref,
    num_matches,
    seq_home,
    seq_away,
    comp_home,
    comp_away,
    summary_home,
    summary_away,
    top_home,
    top_away,
):
    # Visual v4 (21/12/2026): crumpled paper, green + gold double frame, Protest Strike titles,
    # Barlow / Barlow Condensed text, TCC brand. The light colour is used only as an accent.
    LIGHT = {"Verde": "#2FB463", "Amarelo": "#F2BE2E", "Vermelho": "#E0402F"}
    light = LIGHT.get(color_theme, LIGHT["Verde"])
    light_label = THEME_COLORS.get(color_theme, THEME_COLORS["Verde"])["label"]
    wash = _hex_to_rgba(light, 0.16)

    paper_b64 = get_base64_of_bin_file(_project_path("input", "papel-amassado.jpg"))
    logo_b64 = _trim_transparent_png(_project_path("input", "logo_tcc.png"), max_size=(300, 300))
    home_logo = get_team_logo_b64(team_home)
    away_logo = get_team_logo_b64(team_away)
    f_med = get_base64_of_bin_file(_project_path("assets", "fonts", "Barlow-Medium.ttf"))
    f_semi = get_base64_of_bin_file(_project_path("assets", "fonts", "Barlow-SemiBold.ttf"))

    header_round = round_label.split(" (")[0]
    home_label = _team_label(team_home)
    away_label = _team_label(team_away)
    signal_class = "green" if color_theme == "Verde" else "yellow" if color_theme == "Amarelo" else "red"
    import re as _re
    _m = _re.match(r"\s*(\d+)\s*[xX×-]\s*(\d+)\s*$", placar_ref or "")
    score_html = (f'<span>{_m.group(1)}</span><span class="score-x">x</span><span>{_m.group(2)}</span>' if _m else html.escape(placar_ref))

    css = f"""
    @font-face {{ font-family:'BM'; src:url(data:font/ttf;base64,{f_med}); }}
    @font-face {{ font-family:'BS'; src:url(data:font/ttf;base64,{f_semi}); }}
    * {{ box-sizing:border-box; margin:0; padding:0; }}
    html, body {{ width:{CANVAS_W}px; height:{CANVAS_H}px; overflow:hidden; }}
    body {{ position:relative; font-family:'BM', Arial, sans-serif; color:#14201B; -webkit-font-smoothing:antialiased;
        background:#F1EEE6 url('data:image/jpeg;base64,{paper_b64}') center/cover; }}
    .frame1 {{ position:absolute; inset:22px; border:3px solid #0F3D28; border-radius:6px; pointer-events:none; }}
    .frame2 {{ position:absolute; inset:32px; border:1px solid #C8952A; border-radius:3px; pointer-events:none; }}
    #capture {{ position:absolute; inset:46px 50px 40px; display:flex; flex-direction:column; justify-content:space-between; }}
    .pt {{ font-family:'Protest Strike', Impact, sans-serif; font-weight:400; text-transform:uppercase; letter-spacing:.014em; }}
    .bc {{ font-family:'Barlow Condensed', Arial, sans-serif; font-weight:700; }}
    .lab {{ font-family:'Barlow Condensed', Arial, sans-serif; font-weight:600; text-transform:uppercase; letter-spacing:.08em; }}

    .header {{ display:flex; align-items:center; justify-content:space-between; padding-bottom:12px; border-bottom:1px solid rgba(200,149,42,.6); }}
    .brand {{ display:flex; align-items:center; gap:16px; }}
    .brand img {{ height:74px; width:auto; }}
    .eyebrow {{ font-size:17px; color:#C8952A; }}
    .title {{ font-size:58px; line-height:.95; color:#0F3D28; }}
    .header-side {{ display:flex; align-items:center; gap:14px; }}
    .round-chip {{ font-size:24px; color:#0F3D28; padding:10px 16px; border:2px solid #0F3D28; line-height:1; }}
    .lights {{ display:flex; flex-direction:column; gap:7px; padding:9px 8px; border:2.5px solid #0F3D28; border-radius:18px; }}
    .dot {{ width:24px; height:24px; border-radius:50%; border:2px solid rgba(15,61,40,.35); }}
    .dot.on {{ border:none; }}
    .dot.on.red {{ background:radial-gradient(circle at 38% 34%, #FF9A88, #E0402F 55%, #A9241A); box-shadow:0 0 16px 3px rgba(224,64,47,.55); }}
    .dot.on.yellow {{ background:radial-gradient(circle at 38% 34%, #FFE59A, #F2BE2E 55%, #B9850F); box-shadow:0 0 16px 3px rgba(242,190,46,.55); }}
    .dot.on.green {{ background:radial-gradient(circle at 38% 34%, #9CF0BC, #2FB463 55%, #1A7A40); box-shadow:0 0 16px 3px rgba(47,180,99,.55); }}

    .hero {{ position:relative; display:grid; grid-template-columns:1fr auto 1fr; align-items:center; gap:10px; padding:20px 26px 18px;
        background:radial-gradient(620px 220px at 50% 0%, {wash}, transparent 72%), rgba(255,255,255,.38);
        border:1.5px solid #D8CFB6; box-shadow:0 6px 0 rgba(20,32,27,.05); }}
    .hero:before {{ content:''; position:absolute; left:0; right:0; top:0; height:6px; background:{light}; }}
    .team-block {{ display:flex; flex-direction:column; align-items:center; gap:10px; }}
    .shield {{ width:128px; height:128px; border-radius:50%; background:#FFFDF6; border:3px solid #0F3D28; box-shadow:0 10px 22px rgba(0,0,0,.10);
        display:flex; align-items:center; justify-content:center; }}
    .shield img {{ width:76%; height:76%; object-fit:contain; }}
    .team-name {{ font-size:34px; line-height:1; color:#0F3D28; text-align:center; white-space:nowrap; }}
    .hero-center {{ display:flex; flex-direction:column; align-items:center; gap:4px; min-width:230px; }}
    .score {{ display:flex; align-items:center; gap:22px; font-size:118px; line-height:.9; color:#0F3D28; }}
    .score-x {{ font-family:'Barlow Condensed', Arial, sans-serif; font-weight:600; font-size:46px; color:#8A958F; text-transform:lowercase; }}
    .score-label {{ font-size:15px; color:#5A6B62; }}

    .section-title {{ font-size:21px; color:#C8952A; text-align:center; margin-bottom:10px; }}
    .seq-grid {{ display:grid; grid-template-columns:1fr 1fr; gap:14px; }}
    .seq-panel {{ background:linear-gradient(160deg,#164A31,#0F3D28); padding:12px 14px; box-shadow:0 5px 0 rgba(0,0,0,.14); }}
    .seq-list {{ display:flex; flex-direction:column; }}
    .seq-row {{ display:grid; grid-template-columns:minmax(0,1fr) 30px 76px 30px minmax(0,1fr); align-items:center; gap:8px; color:#F4EFE1; padding:7px 0; border-bottom:1px solid rgba(244,239,225,.12); }}
    .seq-row:last-child {{ border-bottom:none; }}
    .seq-name {{ font-family:'Barlow Condensed', Arial, sans-serif; font-weight:600; font-size:22px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }}
    .seq-name.home {{ text-align:right; }} .seq-name.away {{ text-align:left; }}
    .seq-shield {{ width:30px; height:30px; border-radius:50%; background:#FFFDF6; display:flex; align-items:center; justify-content:center; }}
    .seq-shield img {{ width:86%; height:86%; object-fit:contain; }}
    .seq-score {{ text-align:center; padding:4px 0; font-family:'Protest Strike', Impact, sans-serif; font-size:24px; color:#fff; }}
    .seq-score.win {{ background:#2E8F57; }} .seq-score.draw {{ background:#C8952A; }} .seq-score.loss {{ background:#C9372C; }}
    .seq-empty {{ color:#F4EFE1; font-size:18px; text-align:center; padding:12px; }}

    .phrases-panel {{ display:grid; grid-template-columns:1fr 1fr; gap:14px; }}
    .phrase-box {{ background:rgba(255,255,255,.4); border:1.5px solid #D8CFB6; border-top:5px solid #0F3D28; padding:14px 18px 16px; }}
    .phrase-box-header {{ display:flex; align-items:center; gap:10px; margin-bottom:10px; }}
    .phrase-box-header img {{ width:42px; height:42px; object-fit:contain; }}
    .phrase-box-header h3 {{ font-family:'Protest Strike', Impact, sans-serif; font-weight:400; font-size:28px; text-transform:uppercase; color:#0F3D28; }}
    .phrase-list {{ list-style:none; display:flex; flex-direction:column; gap:8px; }}
    .phrase-list li {{ font-family:'BS', Arial, sans-serif; font-size:21px; line-height:1.15; color:#14201B; padding-left:20px; position:relative; }}
    .phrase-list li:before {{ content:''; position:absolute; left:2px; top:8px; width:8px; height:8px; background:#C8952A; transform:rotate(45deg); }}

    .spotlights {{ display:grid; grid-template-columns:1fr 1fr; gap:14px; }}
    .spotlight-card {{ background:linear-gradient(160deg,#164A31,#0F3D28); color:#F4EFE1; padding:12px 16px; box-shadow:0 5px 0 rgba(0,0,0,.14); }}
    .spotlight-top {{ display:flex; align-items:center; gap:10px; margin-bottom:6px; }}
    .spotlight-badge {{ width:32px; height:32px; border-radius:50%; background:#FFFDF6; display:flex; align-items:center; justify-content:center; }}
    .spotlight-badge img {{ width:84%; height:84%; object-fit:contain; }}
    .spotlight-team {{ font-family:'Barlow Condensed', Arial, sans-serif; font-weight:600; letter-spacing:.08em; font-size:17px; text-transform:uppercase; color:#E8BE55; }}
    .spotlight-list {{ display:flex; flex-direction:column; }}
    .spotlight-row {{ padding:7px 0; border-top:1px solid rgba(244,239,225,.12); }}
    .spotlight-row-head {{ display:flex; align-items:flex-end; justify-content:space-between; gap:10px; }}
    .spotlight-name {{ font-family:'Barlow Condensed', Arial, sans-serif; font-weight:700; font-size:24px; line-height:1; text-transform:uppercase; }}
    .spotlight-points {{ font-family:'Protest Strike', Impact, sans-serif; font-size:32px; line-height:1; color:#E8BE55; }}
    .spotlight-meta {{ font-family:'Barlow Condensed', Arial, sans-serif; font-weight:600; letter-spacing:.06em; font-size:14px; text-transform:uppercase; color:rgba(244,239,225,.62); margin:3px 0 4px; }}
    .spotlight-scouts {{ display:flex; flex-wrap:wrap; gap:4px 8px; }}
    .scout-token {{ font-family:'Barlow Condensed', Arial, sans-serif; font-weight:700; font-size:17px; }}
    .scout-token.positive {{ color:#7BE0A3; }} .scout-token.negative {{ color:#FF8A7A; }}

    .footer {{ display:flex; justify-content:space-between; align-items:center; font-size:17px; color:#5A6B62; }}
    """

    return f"""<!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Protest+Strike&family=Barlow+Condensed:wght@600;700&display=block">
        <style>{css}</style>
    </head>
    <body>
        <div class="frame1"></div><div class="frame2"></div>
        <div id="capture">
            <div class="header">
                <div class="brand">
                    <img src="data:image/png;base64,{logo_b64}" alt="TCC">
                    <div class="title pt">Análise do Semáforo</div>
                </div>
                <div class="header-side">
                    <div class="round-chip pt">{html.escape(header_round)}</div>
                    <div class="lights" aria-label="{html.escape(light_label)}">
                        <span class="dot {'on red' if signal_class == 'red' else ''}"></span>
                        <span class="dot {'on yellow' if signal_class == 'yellow' else ''}"></span>
                        <span class="dot {'on green' if signal_class == 'green' else ''}"></span>
                    </div>
                </div>
            </div>

            <div class="hero">
                <div class="team-block">
                    <div class="shield"><img src="data:image/png;base64,{home_logo}" alt=""></div>
                    <div class="team-name pt">{html.escape(home_label)}</div>
                </div>
                <div class="hero-center">
                    <div class="score pt">{score_html}</div>
                    <div class="score-label lab">Placar de referência</div>
                </div>
                <div class="team-block">
                    <div class="shield"><img src="data:image/png;base64,{away_logo}" alt=""></div>
                    <div class="team-name pt">{html.escape(away_label)}</div>
                </div>
            </div>

            <div>
                <div class="section-title lab">Últimos {num_matches} jogos por mando</div>
                <div class="seq-grid">
                    {_render_sequence_panel(team_home, seq_home)}
                    {_render_sequence_panel(team_away, seq_away)}
                </div>
            </div>

            <div class="phrases-panel">
                {_render_phrase_box(team_home, summary_home)}
                {_render_phrase_box(team_away, summary_away)}
            </div>

            <div>
                <div class="section-title lab">Quem mais somou pontos nas últimas {num_matches} rodadas, por mando</div>
                <div class="spotlights">
                    {_render_spotlight_players(top_home or [], team_home)}
                    {_render_spotlight_players(top_away or [], team_away)}
                </div>
            </div>

            <div class="footer lab">
                <span>@renatovargesprof</span>
                <span>Análise TCC</span>
            </div>
        </div>
    </body>
    </html>"""
