"""Ortak arayüz bileşenleri. SAHİBİ: Selami.

Her sayfa aynı şablonu izler (bkz. app/CLAUDE.md):
    page_header(...)  ->  sonuç cümlesi  ->  ana görsel  ->  tablo  ->  explain(...)
Yeni bir bileşen lazımsa önce burada var mı bak; yoksa Selami'ye söyle.
"""
import math

import networkx as nx
import pandas as pd
import streamlit as st
from pyvis.network import Network

from app.core import data
from app.core.theme import ACCENT, CSS, INK, LEAGUE_COLORS, LINE, MUTED, NO_GROUP, NODE_COLORS, OWNERS

# ---- veri (önbellekli sarmalayıcılar) --------------------------------------
read_output = st.cache_data(data.read_output)
club_profile = st.cache_data(data.club_profile)
finding = st.cache_data(data.finding)
scores = st.cache_data(data.scores)
nationality = st.cache_data(data.nationality)


@st.cache_resource
def inputs(season: str | None = None):
    return data.inputs(season)


# ---- ortak filtreler (her sayfada aynı yerde, aynı sırada) --------------------
ALL_SEASONS = "Tüm sezonlar"


def season_filter() -> str | None:
    """Kenar çubuğunun en üstündeki sezon seçimi. None = beş sezonun tamamı."""
    names = data.seasons()
    pick = st.sidebar.selectbox("Sezon", [ALL_SEASONS] + names if len(names) > 1 else [ALL_SEASONS])
    return None if pick == ALL_SEASONS else pick


def filters(min_edge: int = 2) -> tuple[str | None, list[str], int]:
    """Kenar çubuğu: Sezon, Lig, en az transfer. Döner: (sezon | None, ligler, alt sınır)."""
    sb = st.sidebar
    season = season_filter()
    present = set(inputs()[1]["league"])
    options = [l for l in LEAGUE_COLORS if l in present]
    leagues = sb.multiselect("Lig", options, default=options) or options
    weak = sb.slider("Bağ göstermek için en az transfer", 1, 5, 1 if season or len(data.seasons()) == 1 else min_edge,
                     key=f"min_edge_{season}", help="Yalnız haritayı sadeleştirir, sonuçları değiştirmez.")
    if season:
        st.caption(f"Harita ve sıralamalar **{season}** sezonunun ayrı ağından. "
                   "Üstteki sonuç cümlesi beş sezonun tamamı içindir.")
    return season, leagues, weak


def keep_leagues(G: nx.DiGraph, leagues: list[str]) -> nx.DiGraph:
    return G.subgraph([n for n, d in G.nodes(data=True) if d["league"] in leagues])


def group_colors(com: pd.DataFrame) -> dict:
    """{kulüp: renk}. -1 = o sezon bağlantısı olmayan kulüp."""
    palette = list(LEAGUE_COLORS.values())
    return {r.club: NO_GROUP if r.community < 0 else palette[r.community % len(palette)] for r in com.itertuples()}


# ---- tablolar: sütun adları her sayfada aynı Türkçe karşılıkla ------------------
COLUMNS = {
    "club": "Kulüp", "league": "Lig", "country": "Ülke", "community": "Grup",
    "pagerank_count": "PageRank (sayı)", "pagerank_fee": "PageRank (bonservis)",
    "reverse_pagerank": "Ters PageRank", "pagerank_u": "PageRank (yönsüz)", "divrank": "DivRank",
    "betweenness": "Köprülük", "degree": "Komşu kulüp", "in_degree": "Aldığı kulüp", "out_degree": "Sattığı kulüp",
    "a": "Kulüp A", "b": "Kulüp B", "probability": "Olasılık", "is_new": "Yeni bağ", "simrank": "SimRank",
    "club_simrank": "Kulüp ağı", "player_simrank": "Oyuncu–kulüp ağı", "seed": "Seed", "groups": "Grup sayısı",
    "modularity": "Modülerlik (Q)", "season": "Sezon", "transfers": "Transfer", "edges": "Kenar",
    "density": "Yoğunluk", "diameter": "Çap", "communities": "Grup sayısı", "fee_total": "Bonservis (M€)",
    "active_clubs": "Bağlı kulüp", "top_buyer": "En güçlü alıcı", "top_buyer_fee": "En güçlü alıcı (bonservis)",
    "top_bridge": "En büyük köprü", "players": "Oyuncu",
}


def table(df: pd.DataFrame, cols: list[str] | None = None, host=st, index: bool = False) -> None:
    """Tabloyu Türkçe sütun adlarıyla gösterir."""
    host.dataframe((df[cols] if cols else df).rename(columns=COLUMNS), hide_index=not index, width="stretch")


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
CELL_W, CELL_H = 250, 175      # kulüp adları birbirine girmesin diye ızgara aralığı


def clusters(by: dict) -> tuple[dict, dict]:
    """by: {kulüp: küme}. Döner: ({kulüp: (x, y)}, {küme: başlık konumu}).
    Aynı lig / grup yan yana durur. Hazır konum sayesinde harita yumak olmaz, her açılışta aynı görünür."""
    order = {l: i for i, l in enumerate(LEAGUE_COLORS)}
    keys = sorted(set(by.values()), key=lambda k: (order.get(k, 0), str(k) if k in order else k))
    members = {k: sorted(n for n in by if by[n] == k) for k in keys}
    cols = {k: math.ceil(math.sqrt(len(m))) for k, m in members.items()}
    rows = {k: math.ceil(len(m) / cols[k]) for k, m in members.items()}
    per_row = 3 if len(keys) > 4 else max(1, min(2, len(keys)))
    slots = [(i % per_row, i // per_row) for i in range(len(keys) + 1)]
    if len(keys) == 8:
        slots.remove((1, 1))            # ortası boş kalsın, bağlar oradan geçsin
    w, h = (max(cols.values()) + .7) * CELL_W, (max(rows.values()) + 1.5) * CELL_H
    pos, titles = {}, {}
    for k, (sx, sy) in zip(keys, slots):
        x0, y0 = sx * w - (cols[k] - 1) * CELL_W / 2, sy * h
        titles[k] = (sx * w, y0 - .8 * CELL_H)
        for i, n in enumerate(members[k]):
            r, c = divmod(i, cols[k])
            pos[n] = (x0 + c * CELL_W + (24 if r % 2 else -24), y0 + r * CELL_H)
    return pos, titles


def network(G: nx.DiGraph, score: dict | None = None, selected: str | None = None,
            color_by: dict | None = None, predicted: list[tuple[str, str]] | None = None,
            height: int = 620, min_edge: int = 1, cluster_by: dict | None = None) -> None:
    """pyvis ağı. score: daire boyutu, color_by: {kulüp: renk} (yoksa lig rengi),
    predicted: kesikli turuncu tahmin bağları. min_edge: daha az transferli bağlar çizilmez
    (seçili kulübün bağları her zaman çizilir). cluster_by: {kulüp: küme} (yoksa lig)."""
    score = score or {n: 1.0 for n in G}
    top = max(score.values()) or 1
    net = Network(height=f"{height}px", width="100%", directed=True,
                  cdn_resources="in_line", bgcolor="#FFFFFF")
    pos, titles = clusters({n: (cluster_by or {}).get(n, d.get("league")) for n, d in G.nodes(data=True)})
    for k, (x, y) in titles.items():
        name = k if isinstance(k, str) else ("Bağlantısı yok" if k < 0 else f"Grup {k}")
        net.add_node(f"küme:{k}", label=name, x=x, y=y, shape="text", title=name,
                     font={"size": 72, "bold": True, "color": INK, "strokeWidth": 8, "strokeColor": "#FFFFFF"})
    for n, d in G.nodes(data=True):
        s = score.get(n, 0)
        color = ACCENT if n == selected else (color_by or {}).get(n, LEAGUE_COLORS.get(d.get("league"), LINE))
        net.add_node(n, label=n, x=pos[n][0], y=pos[n][1], size=16 + 32 * s / top, title=f"{n}: {s:.3f}", color=color,
                     borderWidth=3 if n == selected else 1,
                     scaling={"label": {"drawThreshold": 2}},
                     font={"size": 44, "color": INK, "strokeWidth": 7, "strokeColor": "#FFFFFF"})
    hidden = 0
    for a, b, d in G.edges(data=True):
        mine = selected in (a, b)
        if d["count"] < min_edge and not mine:
            hidden += 1
            continue
        net.add_edge(a, b, width=min(d["count"], 6), title=f"{a} → {b}: {d['count']} transfer",
                     color={"color": MUTED if mine else NO_GROUP, "opacity": .95 if mine else .45},
                     arrowStrikethrough=False)
    for a, b in predicted or []:
        net.add_edge(a, b, dashes=[14, 10], color=ACCENT, width=6, arrows="", title="tahmin")
    net.set_edge_smooth("continuous")
    net.toggle_physics(False)
    st.iframe(net.generate_html(), height=height + 20)
    if hidden:
        st.caption(f"Okunaklı olsun diye {min_edge} transferden az olan {hidden} bağ gizli; "
                   "soldaki ayardan 1'e indirince hepsi görünür.")


def hetero_network(club: str, transfers: pd.DataFrame, clubs: pd.DataFrame, nationality: dict,
                   height: int = 600) -> None:
    """Bir kulübün heterojen çevresi: oyuncuları, karşı kulüpler, ligler ve ülkeler."""
    from src.graph import hetero_graph
    t = transfers[(transfers["from_club"] == club) | (transfers["to_club"] == club)]
    near = {club} | set(t["from_club"]) | set(t["to_club"])
    H = hetero_graph(t, clubs[clubs["club"].isin(near)], {p: nationality[p] for p in t["player"] if p in nationality})
    size, kind = {"player": 9, "club": 20, "league": 26, "country": 18}, NODE_TYPES
    label = {"from": "sattı", "to": "aldı", "plays_in": "liginde", "located_in": "ülkesinde", "nationality": "uyruğu"}
    net = Network(height=f"{height}px", width="100%", directed=True,
                  cdn_resources="in_line", bgcolor="#FFFFFF", font_color=INK)
    shape = {"player": "dot", "club": "dot", "league": "square", "country": "diamond"}
    for n in H:
        me = n == ("club", club)
        net.add_node(f"{n[0]}:{n[1]}", label=" " if n[0] == "player" and t["player"].nunique() > 25 else n[1], title=f"{kind[n[0]]}: {n[1]}", shape=shape[n[0]],
                     size=30 if me else size[n[0]], color=ACCENT if me else NODE_COLORS[n[0]])
    for a, b, d in H.edges(data=True):
        net.add_edge(f"{a[0]}:{a[1]}", f"{b[0]}:{b[1]}", color=NO_GROUP,
                     title=label[d["type"]] + (f" ({d['season']})" if "season" in d else ""))
    net.set_edge_smooth("continuous")
    st.iframe(net.generate_html(), height=height + 20)
    st.caption(" ".join(f'<span style="color:{NODE_COLORS[k]}">●</span> {v}' for k, v in kind.items())
               + f' <span style="color:{ACCENT}">●</span> seçili kulüp · Adı görünmeyen oyuncunun üzerine gel.', unsafe_allow_html=True)


NODE_TYPES = {"player": "Oyuncu", "club": "Kulüp", "league": "Lig", "country": "Ülke"}


# ---- kulüp kartı --------------------------------------------------------------
def club_card(club: str, league: str, season: str | None = None) -> None:
    p = club_profile(club, season)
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


def bars(df: pd.DataFrame, name: str, value: str, title: str) -> None:
    """Yatay çubuk grafik: sıra verideki gibi, renk temadan."""
    import altair as alt
    st.altair_chart(alt.Chart(df).mark_bar(color=INK).encode(
        y=alt.Y(f"{name}:N", sort=None, title=None, axis=alt.Axis(labelLimit=220)),
        x=alt.X(f"{value}:Q", title=title), tooltip=[alt.Tooltip(name, title="Ad"), alt.Tooltip(value, title=title)]
    ).properties(height=28 * len(df) + 40), width="stretch")


def degree_chart(dist: pd.DataFrame, height: int = 260) -> None:
    """Derece dağılımı: x = komşu kulüp sayısı, y = kaç kulüp."""
    import altair as alt
    st.altair_chart(alt.Chart(dist).mark_bar(color=INK).encode(
        x=alt.X("degree:Q", bin=alt.Bin(step=5), title="Komşu kulüp sayısı (derece)"),
        y=alt.Y("sum(clubs):Q", title="Kulüp"),
        tooltip=[alt.Tooltip("degree:Q", bin=alt.Bin(step=5), title="Derece"),
                 alt.Tooltip("sum(clubs):Q", title="Kulüp")]).properties(height=height), width="stretch")


def ccdf_chart(dist: pd.DataFrame, height: int = 260) -> None:
    """Geniş ağ: en az k komşusu olan kulüplerin oranı, iki eksen logaritmik."""
    import altair as alt
    st.altair_chart(alt.Chart(dist).mark_circle(color=ACCENT, size=45, opacity=.8).encode(
        x=alt.X("degree:Q", scale=alt.Scale(type="log", nice=False), title="Komşu kulüp sayısı k (log)"),
        y=alt.Y("ccdf:Q", scale=alt.Scale(type="log"), title="Oran (log)"),
        tooltip=[alt.Tooltip("degree:Q", title="k"), alt.Tooltip("ccdf:Q", format=".3f", title="Oran")]
    ).properties(height=height), width="stretch")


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
