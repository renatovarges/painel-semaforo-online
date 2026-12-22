"""PAINEL ÚNICO DO SEMÁFORO — uma planilha, uma rodada, um clique:
sai o Semáforo Premium (TCC), o carrossel do Instagram e os slides do vídeo do YouTube."""
import io
import json
import os
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

import streamlit as st

import data_processor as dp
import rodadas_parser as rp

AQUI = Path(__file__).resolve().parent
os.chdir(AQUI)

st.set_page_config(page_title="Painel do Semáforo", layout="wide", page_icon="🚦")


@st.cache_resource(show_spinner="Preparando o gerador de artes (só na primeira vez)...")
def _preparar_navegador():
    """No servidor online o navegador que tira a 'foto' das artes precisa ser baixado uma vez."""
    try:
        subprocess.run([sys.executable, "-m", "playwright", "install", "chromium"], capture_output=True, timeout=600)
    except Exception:
        pass
    return True


_preparar_navegador()

# ------------------------------------------------------------------ versão online: arquivos guardados em segredo + senha
ESCONDIDOS = ["assets/fonts/Decalotype-Black.otf", "assets/fonts/Decalotype-Bold.otf",
              "assets/fonts/Decalotype-SemiBold.otf", "assets/fonts/Decalotype-Medium.otf", "input/foto_renato.png"]


def _segredo(nome):
    try:
        return st.secrets.get(nome, "")
    except Exception:
        return ""


@st.cache_resource(show_spinner="Buscando a fonte e a foto guardadas em segredo...")
def _buscar_escondidos():
    token = _segredo("GH_TOKEN")
    faltando = [p for p in ESCONDIDOS if not (AQUI / p).exists()]
    if not faltando or not token:
        return faltando
    import requests
    erros = []
    for p in faltando:
        try:
            r = requests.get(f"https://api.github.com/repos/renatovarges/PAINEL-SEMAFORO/contents/{p}",
                             headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github.raw"}, timeout=30)
            r.raise_for_status()
            (AQUI / p).parent.mkdir(parents=True, exist_ok=True)
            (AQUI / p).write_bytes(r.content)
        except Exception:
            erros.append(p)
    return erros


_falta = _buscar_escondidos()
if _falta:
    st.warning("Não consegui buscar: " + ", ".join(_falta) + ". As artes podem sair com outra fonte ou sem a foto.")

_senha = _segredo("SENHA")
if _senha and not st.session_state.get("liberado"):
    st.title("🚦 Painel do Semáforo")
    tentativa = st.text_input("Senha", type="password")
    if tentativa:
        if tentativa == _senha:
            st.session_state["liberado"] = True
            st.rerun()
        st.error("Senha errada.")
    st.stop()

st.markdown("""
<style>
.block-container { padding-top: 1.6rem; max-width: 1400px; }
h1 { color:#0F3D28; letter-spacing:.01em; }
.linha-jogo { padding:10px 14px; border-radius:12px; border:1px solid #E3DCC8; background:#FBF8F1; margin-bottom:4px; }
.jogo { display:flex; align-items:center; gap:8px; white-space:nowrap; overflow:hidden; font-weight:700; font-size:.98rem; color:#0F3D28; }
.jogo img { width:28px; height:28px; flex-shrink:0; }
.jogo .t { overflow:hidden; text-overflow:ellipsis; }
.jogo .x { color:#8A958F; font-weight:400; }
div[data-testid="stHorizontalBlock"] { border-bottom:1px solid #EEE7D6; padding:2px 0; }
.contador { font-size:1.05rem; color:#0F3D28; font-weight:600; }
div[role="radiogroup"] label { font-size:1.05rem !important; }
</style>
""", unsafe_allow_html=True)

st.title("🚦 Painel do Semáforo")
st.caption("Classifique os jogos da rodada, coloque o placar de referência e gere tudo de uma vez: "
           "Semáforo Premium, carrossel do Instagram e slides do vídeo.")

# ------------------------------------------------------------------ barra lateral
if "rounds_data" not in st.session_state:
    st.session_state.rounds_data = rp.parse_rodadas()

st.sidebar.header("1. Planilha da rodada")
arquivo = st.sidebar.file_uploader("Suba a planilha (Scouts Pós ...)", type=["xlsx"])
if arquivo is not None and st.session_state.get("planilha_nome") != arquivo.name:
    with st.spinner("Lendo a planilha..."):
        st.session_state.raw_data = dp.load_data(arquivo)
        st.session_state.planilha_nome = arquivo.name
if st.session_state.get("planilha_nome"):
    st.sidebar.success(f"Planilha carregada: {st.session_state.planilha_nome}")

st.sidebar.header("2. Rodada")
rodadas = list(st.session_state.rounds_data.keys())
rodada = st.sidebar.selectbox("Rodada", rodadas, format_func=lambda x: str(x).split(" (")[0])
jogos = st.session_state.rounds_data[rodada]
rod_nome = str(rodada).split(" (")[0]

st.sidebar.header("3. Filtros")
n_prem = st.sidebar.number_input("Últimos N jogos — Premium", 1, 38, 5)
n_insta = st.sidebar.number_input("Últimos N jogos — Instagram", 1, 38, 3)
mando = st.sidebar.selectbox("Filtro de mando", ["Por Mando", "Todos os Jogos"]) == "Por Mando"

st.sidebar.header("4. O que gerar")
quer_prem = st.sidebar.checkbox("Semáforo Premium (TCC)", True)
quer_insta = st.sidebar.checkbox("Carrossel do Instagram", True)
quer_video = st.sidebar.checkbox("Slides do vídeo (YouTube)", True)

# ------------------------------------------------------------------ escolhas guardadas da rodada
ARQ = AQUI / "input" / "painel_escolhas.json"


def _ler():
    try:
        return json.loads(ARQ.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _gravar(d):
    try:
        ARQ.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    except Exception:
        pass


escolhas = st.session_state.setdefault("escolhas", _ler())
da_rodada = escolhas.setdefault(rod_nome, {})


@st.cache_data(show_spinner=False, ttl=1800)
def _agenda(rodada_key):
    try:
        import agenda as ag
        return {f"{k[0]}|{k[1]}": v for k, v in ag.buscar(ag.numero_rodada(rodada_key), "2027").items()}
    except Exception:
        return {}


agenda = _agenda(rodada)


def _info_auto(h, a):
    try:
        import agenda as ag
        return agenda.get(f"{ag.slug_time(h)}|{ag.slug_time(a)}", "")
    except Exception:
        return ""


@st.cache_data(show_spinner=False)
def _escudo_mini(time):
    try:
        import renderer as prem
        return prem.escudo(time, 96)
    except Exception:
        return ""


# ------------------------------------------------------------------ lista de jogos
st.subheader(f"{rod_nome} — jogos da rodada")
OPC = ["🟢", "🟡", "🔴"]
COR = {"🟢": "Verde", "🟡": "Amarelo", "🔴": "Vermelho"}
INV = {v: k for k, v in COR.items()}

LARG = [3.3, 2.2, 1.0, 2.5]
cab = st.columns(LARG)
cab[0].markdown("**Jogo**")
cab[1].markdown("**Cor** (🟢 🟡 🔴)")
cab[2].markdown("**Placar**")
cab[3].markdown("**Dia · estádio · horário** (vazio = CBF/ge)")

PLACAR_PADRAO = {"🟢": "1x0", "🟡": "2x1", "🔴": "1x1"}   # a favor do mandante; dá para inverter (0x1, 1x2)


def _placar_automatico(kcor, kpl):
    """Ao escolher a cor, o placar entra sozinho — só se o campo estiver vazio ou com um placar automático."""
    atual = (st.session_state.get(kpl) or "").strip()
    if atual == "" or atual in PLACAR_PADRAO.values():
        st.session_state[kpl] = PLACAR_PADRAO.get(st.session_state.get(kcor), "")


for h, a in jogos:
    chave = f"{h} x {a}"
    salvo = da_rodada.setdefault(chave, {"cor": "", "placar": "", "info": ""})
    c = st.columns(LARG, vertical_alignment="center")
    eh, ea = _escudo_mini(h), _escudo_mini(a)
    c[0].markdown(
        f'<div class="jogo"><img src="{eh}"><span class="t">{h.upper()}</span><span class="x">x</span>'
        f'<span class="t">{a.upper()}</span><img src="{ea}"></div>', unsafe_allow_html=True)
    kcor, kpl = f"cor2|{rod_nome}|{chave}", f"pl|{rod_nome}|{chave}"
    if kcor not in st.session_state:
        st.session_state[kcor] = INV.get(salvo["cor"])
    if kpl not in st.session_state:
        st.session_state[kpl] = salvo["placar"]
    v = c[1].radio(chave, OPC, horizontal=True, key=kcor, label_visibility="collapsed",
                   on_change=_placar_automatico, args=(kcor, kpl))
    salvo["cor"] = COR.get(v or "", "")
    salvo["placar"] = c[2].text_input("placar", key=kpl, placeholder="", label_visibility="collapsed").strip()
    salvo["info"] = c[3].text_input("info", salvo["info"], key=f"in|{rod_nome}|{chave}", placeholder=_info_auto(h, a) or "ex.: não vale pra rodada",
                                    label_visibility="collapsed").strip()
_gravar(escolhas)

prontos = sum(1 for h, a in jogos if da_rodada[f"{h} x {a}"]["cor"] and da_rodada[f"{h} x {a}"]["placar"])
st.markdown(f'<div class="contador">✅ {prontos} de {len(jogos)} jogos com cor e placar</div>', unsafe_allow_html=True)


# ------------------------------------------------------------------ geração
def _fontes_locais(html):
    """Troca o link do Google Fonts pelas fontes guardadas na pasta: a arte sai igual mesmo sem internet."""
    if "fonts.googleapis.com" not in html:
        return html
    import base64
    import re as _re

    def b64(arq):
        p = AQUI / "assets" / "fonts" / arq
        return base64.b64encode(p.read_bytes()).decode() if p.exists() else ""
    ps, bc = b64("ProtestStrike.woff2"), b64("BarlowCondensed-Bold.woff2")
    css = ""
    if ps:
        css += f"@font-face{{font-family:'Protest Strike';font-weight:400;src:url(data:font/woff2;base64,{ps}) format('woff2');}}"
    if bc:
        for w in (500, 600, 700):
            css += f"@font-face{{font-family:'Barlow Condensed';font-weight:{w};src:url(data:font/woff2;base64,{bc}) format('woff2');}}"
    return _re.sub(r'<link[^>]+fonts\.googleapis\.com[^>]*>', f"<style>{css}</style>", html)


def _renderizar(tarefas, barra, pasta):
    """tarefas: lista de (nome, html, w, h, scale). Abre o navegador uma vez só e grava cada PNG direto na pasta
    (nada de guardar dezenas de imagens grandes na memória: importante no servidor online)."""
    with tempfile.TemporaryDirectory(prefix="painel_") as tmp:
        tmp = Path(tmp)
        lista = []
        for i, (nome, html, w, h, sc) in enumerate(tarefas):
            hp = tmp / f"{i:03d}.html"
            hp.write_text(_fontes_locais(html), encoding="utf-8")
            destino = pasta / nome
            destino.parent.mkdir(parents=True, exist_ok=True)
            lista.append({"html": str(hp), "png": str(destino), "w": w, "h": h, "scale": sc})
        (tmp / "lista.json").write_text(json.dumps(lista), encoding="utf-8")
        proc = subprocess.Popen([sys.executable, str(AQUI / "lote_png_worker.py"), str(tmp / "lista.json")],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        feitos = 0
        for linha in proc.stdout:
            if linha.startswith("ok"):
                feitos += 1
                barra.progress(feitos / len(lista), text=f"Gerando artes... {feitos} de {len(lista)}")
        erro = proc.stderr.read()
        proc.wait()
        if proc.returncode != 0:
            raise RuntimeError(erro.strip()[-800:] or "Falha ao gerar as artes.")
        return [nome for nome, *_r in tarefas]


def _dados(df, time, casa, n):
    m = True if casa else False
    f = (m if mando else None)
    return {
        "metricas": dp.calculate_team_phrases(df, time, is_home=f, num_matches=n),
        "seq": dp.get_match_sequence(df, time, is_home=f, num_matches=n),
        "res": dp.get_result_sequence(df, time, is_home=f, num_matches=n),
        "top": dp.get_top_players(df, time, is_home=f, num_matches=n),
        "comp": dp.get_comparison_stats(df, time, is_home=f, num_matches=n),
    }


st.divider()
falta_planilha = "raw_data" not in st.session_state and (quer_prem or quer_insta)
if falta_planilha:
    st.info("👈 Suba a planilha da rodada na barra lateral para gerar o Premium e o carrossel.")
if prontos < len(jogos):
    st.warning("Ainda tem jogo sem cor ou sem placar. Pode gerar assim mesmo: os jogos incompletos ficam de fora do Premium e do carrossel, "
               "e no vídeo entram só os que têm cor.")

if st.button("🚦 Gerar todas as artes", type="primary", disabled=falta_planilha, use_container_width=True):
    barra = st.progress(0.0, text="Preparando...")
    try:
        tarefas = []
        completos = [(h, a, da_rodada[f"{h} x {a}"]) for h, a in jogos
                     if da_rodada[f"{h} x {a}"]["cor"] and da_rodada[f"{h} x {a}"]["placar"]]
        com_cor = [(h, a, da_rodada[f"{h} x {a}"]) for h, a in jogos if da_rodada[f"{h} x {a}"]["cor"]]
        df = st.session_state.get("raw_data")

        if quer_prem and df is not None:
            import renderer as prem
            for i, (h, a, s) in enumerate(completos, 1):
                dh, da = _dados(df, h, True, n_prem), _dados(df, a, False, n_prem)
                html = prem.generate_html(
                    match_info=str(rodada).split(" (")[0].upper(), placar_ref=s["placar"], team_home=h, team_away=a,
                    color_theme=s["cor"], data_home=dp.get_team_phrases(dh["metricas"]), data_away=dp.get_team_phrases(da["metricas"]),
                    seq_home=dh["seq"], seq_away=da["seq"], is_mando_filter=mando, num_matches=n_prem,
                    seq_result_home=dh["res"], seq_result_away=da["res"], top_home=dh["top"], top_away=da["top"],
                    comp_home=dh["comp"], comp_away=da["comp"])
                tarefas.append((f"1 - Semaforo Premium/{i:02d} - {h} x {a}.png", html, prem.CANVAS_W, prem.CANVAS_H, 2))

        if quer_insta and df is not None:
            import instagram_renderer as ir
            import capa_semaforo_renderer as cr
            import final_semaforo_renderer as fr
            tarefas.append(("2 - Instagram/00 - Capa.png", cr.generate_cover_html(rodada, jogos), cr.CANVAS_W, cr.CANVAS_H, 3))
            for i, (h, a, s) in enumerate(completos, 1):
                dh, da = _dados(df, h, True, n_insta), _dados(df, a, False, n_insta)
                html = ir.generate_instagram_html(
                    round_label=rodada, team_home=h, team_away=a, color_theme=s["cor"], placar_ref=s["placar"], num_matches=n_insta,
                    seq_home=dh["seq"], seq_away=da["seq"], comp_home=dh["comp"], comp_away=da["comp"],
                    summary_home=dp.get_instagram_summary_phrases(dh["metricas"]),
                    summary_away=dp.get_instagram_summary_phrases(da["metricas"]),
                    top_home=dh["top"], top_away=da["top"])
                tarefas.append((f"2 - Instagram/{i:02d} - {h} x {a}.png", html, ir.CANVAS_W, ir.CANVAS_H, 4))
            js = [(h, a, s["cor"], s["info"] or _info_auto(h, a)) for h, a, s in com_cor]
            tarefas.append((f"2 - Instagram/{len(completos) + 1:02d} - Arte final.png",
                            fr.generate_final_html(rodada, js), fr.CANVAS_W, fr.CANVAS_H, 4))

        if quer_video and com_cor:
            import final_semaforo_renderer as fr
            js = [(h, a, s["cor"], s["info"] or _info_auto(h, a)) for h, a, s in com_cor]
            for k in range(1, min(len(js), 10) + 1):
                tarefas.append((f"3 - Video YouTube/{k:02d}.png", fr.generate_video_html(rodada, js, mostrar=k), 1920, 1080, 2))  # 3840x2160 (4K)

        if not tarefas:
            st.error("Nada para gerar: dê cor e placar aos jogos e marque o que quer gerar.")
        else:
            import shutil
            pasta = AQUI / "ARTES GERADAS" / rod_nome
            shutil.rmtree(pasta, ignore_errors=True)   # cada geração substitui a anterior da mesma rodada
            nomes_feitos = _renderizar(tarefas, barra, pasta)
            # prévias pequenas, só para conferir na tela
            from PIL import Image
            previas = {}
            for nome in nomes_feitos:
                with Image.open(pasta / nome) as im:
                    im = im.convert("RGB")
                    im.thumbnail((720, 720))
                    b = io.BytesIO()
                    im.save(b, format="JPEG", quality=85)
                previas[nome] = b.getvalue()
            st.session_state["previas"] = previas
            st.session_state["pasta"] = str(pasta)
            st.session_state.pop("zip_pronto", None)
            barra.progress(1.0, text=f"Pronto! {len(nomes_feitos)} artes geradas.")
    except Exception as exc:
        st.error(f"Falha ao gerar as artes: {exc}")

PARTES = {"1 - ": ("Premium", "Semáforo Premium"), "2 - ": ("Instagram", "Carrossel do Instagram"), "3 - ": ("Video", "Slides do vídeo (4K)")}


def _zip_da_parte(prefixo):
    pasta = Path(st.session_state["pasta"])
    sub = [p for p in pasta.iterdir() if p.is_dir() and p.name.startswith(prefixo)]
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_STORED) as z:
        for d in sub:
            for f in sorted(d.glob("*.png")):
                z.write(f, f.name)
    return buf.getvalue()


if st.session_state.get("previas") and Path(st.session_state.get("pasta", "")).exists():
    previas = st.session_state["previas"]
    if sys.platform.startswith("win"):
        st.success(f"As artes foram salvas na pasta: {st.session_state['pasta']}")
        if st.button("📂 Abrir a pasta das artes"):
            os.startfile(st.session_state["pasta"])
    else:
        st.success("Artes prontas! Baixe cada parte abaixo (uma de cada vez deixa o site mais leve).")
    cols_b = st.columns(3)
    for col, (prefixo, (rotulo, nome)) in zip(cols_b, PARTES.items()):
        if not any(n.startswith(prefixo) for n in previas):
            continue
        pronto = st.session_state.get("zip_pronto")
        if pronto and pronto[0] == prefixo:
            col.download_button(f"⬇️ Baixar {nome}", pronto[1], file_name=f"Semaforo_{rod_nome.replace(' ', '_')}_{rotulo}.zip",
                                mime="application/zip", use_container_width=True, key=f"dl_{rotulo}", type="primary")
        elif col.button(f"📦 Preparar {nome}", use_container_width=True, key=f"prep_{rotulo}"):
            st.session_state["zip_pronto"] = None
            st.session_state["zip_pronto"] = (prefixo, _zip_da_parte(prefixo))
            st.rerun()
    abas = st.tabs(["Semáforo Premium", "Instagram", "Vídeo YouTube"])
    for aba, prefixo in zip(abas, ["1 - ", "2 - ", "3 - "]):
        with aba:
            itens = [(n, b) for n, b in previas.items() if n.startswith(prefixo)]
            if not itens:
                st.caption("Nada gerado nesta parte.")
            cols = st.columns(4)
            for j, (n, b) in enumerate(itens):
                with cols[j % 4]:
                    st.image(b, caption=n.split("/")[-1], use_container_width=True)
                    arq = Path(st.session_state["pasta"]) / n
                    if arq.exists():
                        st.download_button("⬇️ esta arte", arq.read_bytes() if st.session_state.get("ver_" + n) else b"",
                                           file_name=arq.name, mime="image/png", key="dl1_" + n,
                                           disabled=not st.session_state.get("ver_" + n))
                        if not st.session_state.get("ver_" + n) and st.button("preparar", key="pv_" + n):
                            st.session_state["ver_" + n] = True
                            st.rerun()
