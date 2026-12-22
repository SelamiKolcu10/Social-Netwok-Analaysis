"""Ortak arayüz bileşenleri. SAHİBİ: Selami.

Her sayfa aynı şablonu izler (bkz. app/CLAUDE.md):
    page_header(...)  ->  sonuç cümlesi  ->  ana görsel  ->  tablo  ->  explain(...)
Yeni bir bileşen lazımsa önce burada var mı bak; yoksa Selami'ye söyle.
"""
import networkx as nx
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from pyvis.network import Network

from app.core import data
from app.core.theme import ACCENT, CSS, INK, LEAGUE_COLORS, LINE, OWNERS

# ---- veri (önbellekli sarmalayıcılar) --------------------------------------
read_output = st.cache_data(data.read_output)
club_profile = st.cache_data(data.club_profile)
finding = st.cache_data(data.finding)


@st.cache_resource
def inputs():
    return data.inputs()


# ---- sayfa iskeleti ---------------------------------------------------------
def setup(title: str) -> None:
    st.set_page_config(page_title=f"{title} · PageRank FC", layout="wide")
    st.markdown(CSS, unsafe_allow_html=True)


def page_header(title: str, owner: str, finding: str | None) -> None:
    """Başlık + sahiplik rozeti + tek cümlelik sonuç.
    finding=None ise 'henüz yazılmadı' olarak gri görünür."""
    setup(title)
    st.markdown(f'<div class="pfc-owner">Sayfa sahibi <b>{owner}</b> · {OWNERS[owner]}</div>',
                unsafe_allow_html=True)
    st.title(title)
    if finding:
        st.markdown(f'<p class="pfc-finding">{finding}</p>', unsafe_allow_html=True)
    else:
        st.markdown(f'<p class="pfc-finding todo">Sonuç cümlesi henüz yazılmadı — {owner}.</p>',
                    unsafe_allow_html=True)


def need(name: str) -> pd.DataFrame | None:
    """Çıktıyı okur; yoksa kimin üreteceğini söyleyen boş durum gösterir."""
    df = read_output(name)
    if df is None:
        who = data.OUTPUT_OWNERS.get(name, "?")
        st.markdown(f'<div class="pfc-empty"><b>outputs/{name}</b> yok. '
                    f'Üreten: {who} — <code>python run_all.py</code></div>', unsafe_allow_html=True)
    return df


def explain(what: str, how: str, read: str) -> None:
    """Sunumda anlatım için: algoritma ne yapar, nasıl hesaplandı, nasıl okunur."""
    with st.expander("Bu sayfa nasıl okunur?"):
        st.markdown(f"**Ne soruyor?** {what}\n\n**Nasıl hesaplandı?** {how}\n\n**Nasıl okunur?** {read}")


def league_legend() -> None:
    chips = " ".join(f'<span style="color:{c}">●</span> {l}' for l, c in LEAGUE_COLORS.items())
    st.caption(chips, unsafe_allow_html=True)


# ---- ağ çizimi ----------------------------------------------------------------
def network(G: nx.DiGraph, score: dict | None = None, selected: str | None = None,
            color_by: dict | None = None, predicted: list[tuple[str, str]] | None = None,
            height: int = 560) -> None:
    """pyvis ağı. score: daire boyutu, color_by: {kulüp: renk} (yoksa lig rengi),
    predicted: kesikli turuncu tahmin bağları."""
    score = score or {n: 1.0 for n in G}
    top = max(score.values()) or 1
    net = Network(height=f"{height}px", width="100%", directed=True,
                  cdn_resources="in_line", bgcolor="#FFFFFF", font_color=INK)
    for n, d in G.nodes(data=True):
        s = score.get(n, 0)
        color = ACCENT if n == selected else (color_by or {}).get(n, LEAGUE_COLORS.get(d.get("league"), LINE))
        net.add_node(n, label=n, size=10 + 30 * s / top, title=f"{n}: {s:.3f}", color=color,
                     borderWidth=3 if n == selected else 1)
    for a, b, d in G.edges(data=True):
        net.add_edge(a, b, width=d["count"], title=f"{d['count']} transfer", color="#B8C2CF")
    for a, b in predicted or []:
        net.add_edge(a, b, dashes=True, color=ACCENT, width=2, arrows="", title="tahmin")
    net.toggle_physics(True)
    components.html(net.generate_html(), height=height + 20)


# ---- kulüp kartı --------------------------------------------------------------
def club_card(club: str, league: str) -> None:
    p = club_profile(club)
    fmt = lambda r: f"#{r}" if r else "—"
    rows = [("Güç (PageRank)", fmt(p["power"])), ("Satıcı (Ters PR)", fmt(p["seller"])),
            ("Çeşitlilik (DivRank)", fmt(p["diversity"])), ("Köprü (Betweenness)", fmt(p["bridge"])),
            ("Grup (Louvain)", "—" if p["group"] is None else str(p["group"]))]
    html = "".join(f'<div class="pfc-row"><span>{k}</span><span>{v}</span></div>' for k, v in rows)
    sim = p["similar"]
    sim_html = "".join(f'<div class="pfc-row"><span>{c}</span><span>{v:.2f}</span></div>'
                       for c, v in (sim.items() if sim is not None else []))
    lik_html = "".join(f'<div class="pfc-row"><span>{c}</span><span>{v:.0%}</span></div>'
                       for c, v in (p["likely"] or []))
    st.markdown(f"""<div class="pfc-card">
      <h3>{club}</h3><div class="league" style="color:{LEAGUE_COLORS.get(league, INK)}">{league}</div>
      <div class="pfc-sub">Dört algoritma</div>{html}
      <div class="pfc-sub">En benzer 3 kulüp · SimRank</div>{sim_html or '<div class="pfc-row"><span>—</span></div>'}
      <div class="pfc-sub">Olası 3 transfer · Tahmin</div>{lik_html or '<div class="pfc-row"><span>—</span></div>'}
    </div>""", unsafe_allow_html=True)


# ---- dağılım grafiği ------------------------------------------------------------
def league_scatter(df: pd.DataFrame, x: str = "x", y: str = "y", height: int = 460) -> None:
    """Kulüp noktaları, lig renginde ve etiketli (Node2Vec 2B görünümü için).
    df: club, league, x, y sütunları."""
    import altair as alt
    color = alt.Color("league:N", title="Lig", scale=alt.Scale(domain=list(LEAGUE_COLORS),
                                                              range=list(LEAGUE_COLORS.values())))
    base = alt.Chart(df).encode(x=alt.X(x, title=None, axis=alt.Axis(labels=False, ticks=False)),
                                y=alt.Y(y, title=None, axis=alt.Axis(labels=False, ticks=False)))
    points = base.mark_circle(size=110, opacity=.9).encode(color=color, tooltip=["club", "league"])
    labels = base.mark_text(dx=7, align="left", fontSize=11, color=INK).encode(text="club")
    st.altair_chart((points + labels).properties(height=height), width="stretch")
