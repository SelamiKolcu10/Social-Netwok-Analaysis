"""Ana Sayfa: harita + Kulüp Kartı. SAHİBİ: Selami."""
import boot  # noqa: F401
import streamlit as st

from app.core import data, ui

ui.page_header("PageRank FC", "Selami",
               ui.finding("home") or "8 ligin değerli kulüpleri arasındaki transfer ağı: kim güçlü, kim köprü, kim kime benziyor.")

# ---- filtreler ----
season, leagues, weak = ui.filters()
transfers, clubs, G = ui.inputs(season)
com = ui.scores("communities.csv", season)
sb = st.sidebar
color_mode = sb.radio("Renk", ["Lig", "Grup"], horizontal=True)
SIZE = {"PageRank": ("pagerank.csv", "pagerank_count"), "PageRank (bonservis)": ("pagerank.csv", "pagerank_fee"),
        "Ters PageRank": ("pagerank.csv", "reverse_pagerank"), "DivRank": ("divrank.csv", "divrank"),
        "Köprü": ("betweenness.csv", "betweenness")}
size_by = sb.selectbox("Algoritma (daire boyutu)", list(SIZE))
names = sorted(G)
club = sb.selectbox("Kulüp", names, index=names.index("Galatasaray") if "Galatasaray" in names else 0)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Kulüp", G.number_of_nodes())
c2.metric("Transfer", len(transfers))
c3.metric("Lig", clubs["league"].nunique())
c4.metric("Grup", com.loc[com["community"] >= 0, "community"].nunique() if com is not None else "—")

H = ui.keep_leagues(G, leagues)
df = ui.scores(SIZE[size_by][0], season)
score = dict(zip(df["club"], df[SIZE[size_by][1]])) if df is not None else None
color_by = ui.group_colors(com) if color_mode == "Grup" and com is not None else None

left, right = st.columns([2.2, 1])
with left:
    ui.network(H, score, selected=club, color_by=color_by, min_edge=weak,
               cluster_by=dict(zip(com["club"], com["community"])) if color_by else None)
    if color_by:
        st.caption("Renk ve küme = Louvain grubu")
    else:
        ui.league_legend()
with right:
    ui.club_card(club, G.nodes[club]["league"], season)

st.subheader(f"{club} transferleri")
t = transfers[(transfers["from_club"] == club) | (transfers["to_club"] == club)]
st.dataframe(t.rename(columns={"player": "Oyuncu", "from_club": "Nereden", "to_club": "Nereye",
                               "season": "Sezon", "fee": data.fee_label()}),
             hide_index=True, width="stretch")

per_season = ui.read_output("season_stats.csv")
if per_season is not None and len(per_season) > 1:
    st.subheader("Sezon sezon ağ")
    ui.table(per_season, ["season", "transfers", "active_clubs", "edges", "density", "diameter", "communities",
                          "modularity", "fee_total", "top_buyer", "top_buyer_fee", "top_bridge"])

ui.explain(
    "Hangi kulüpler birbirine oyuncu veriyor, seçtiğin kulüp ağın neresinde?",
    "Her daire bir kulüp, her ok satandan alana en az bir transfer. Soldan sezon, lig ve algoritma seçilir. "
    "Bir sezon seçince bütün algoritmaların o sezonun ağında ayrıca hesaplanmış sonucu gösterilir.",
    "Daire büyüdükçe kulüp seçili algoritmada daha yukarıda. Kart, dört kişinin sonucunu tek kulüp için toplar; "
    "SimRank ve tahmin her zaman beş sezonun tamamından gelir.",
)
