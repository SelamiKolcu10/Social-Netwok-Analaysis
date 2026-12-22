"""Ana Sayfa: harita + Kulüp Kartı. SAHİBİ: Selami."""
import boot  # noqa: F401
import streamlit as st

from app.core import data, ui
from app.core.theme import LEAGUE_COLORS

ui.page_header("PageRank FC", "Selami",
               ui.finding("home") or "6 ligin değerli kulüpleri arasındaki transfer ağı: kim güçlü, kim köprü, kim kime benziyor.")
transfers, clubs, G = ui.inputs()
com = ui.read_output("communities.csv")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Kulüp", G.number_of_nodes())
c2.metric("Transfer", len(transfers))
c3.metric("Lig", clubs["league"].nunique())
c4.metric("Grup", com["community"].nunique() if com is not None else "—")

# ---- filtreler ----
sb = st.sidebar
leagues = sb.multiselect("Lig", list(LEAGUE_COLORS), default=list(LEAGUE_COLORS))
color_mode = sb.radio("Renk", ["Lig", "Grup"], horizontal=True)
SIZE = {"PageRank": ("pagerank.csv", "pagerank_count"), "DivRank": ("divrank.csv", "divrank"),
        "Köprü": ("betweenness.csv", "betweenness")}
size_by = sb.selectbox("Boyut", list(SIZE))
club = sb.selectbox("Kulüp", sorted(G))

keep = [n for n, d in G.nodes(data=True) if d["league"] in leagues] or list(G)
H = G.subgraph(keep)
df = ui.read_output(SIZE[size_by][0])
score = dict(zip(df["club"], df[SIZE[size_by][1]])) if df is not None else None
color_by = None
if color_mode == "Grup" and com is not None:
    palette = list(LEAGUE_COLORS.values())
    color_by = {r.club: palette[r.community % len(palette)] for r in com.itertuples()}

left, right = st.columns([2.2, 1])
with left:
    ui.network(H, score, selected=club, color_by=color_by)
    ui.league_legend()
with right:
    ui.club_card(club, G.nodes[club]["league"])

st.subheader(f"{club} transferleri")
t = transfers[(transfers["from_club"] == club) | (transfers["to_club"] == club)]
st.dataframe(t.rename(columns={"player": "Oyuncu", "from_club": "Nereden", "to_club": "Nereye",
                               "season": "Sezon", "fee": data.fee_label()}),
             hide_index=True, width="stretch")
