"""Gruplar ve Köprüler. SAHİBİ: Selami. Bu dosyayı sadece Selami düzenler."""
import boot  # noqa: F401
import streamlit as st

from app.core import ui

ui.page_header("Gruplar ve Köprüler", "Selami", ui.finding("groups"))
season, leagues, weak = ui.filters()
_, clubs, G = ui.inputs(season)
ui.need("communities.csv"), ui.need("betweenness.csv")
com, bt = ui.scores("communities.csv", season), ui.scores("betweenness.csv", season)
scores = ui.read_output("community_scores.csv")
if scores is not None:
    s = dict(zip(scores["metric"], scores["value"]))
    c1, c2, c3 = st.columns(3)
    c1.metric("Modülerlik (Q)", f"{s['modularity']:.3f}")
    c2.metric("Grup–lig uyumu (NMI)", f"{s['nmi']:.2f}")
    c3.metric("Lig ötesi grup", int(s["cross_league_groups"]))
if com is not None and bt is not None:
    H = ui.keep_leagues(G, leagues)
    ui.network(H, dict(zip(bt["club"], bt["betweenness"])), color_by=ui.group_colors(com), min_edge=weak,
               cluster_by=dict(zip(com["club"], com["community"])))
    st.caption("Renk ve küme = Louvain grubu · Boyut = betweenness (köprülük)"
               + (" · Gri = o sezon bağlantısı yok" if season else ""))
    members = com[["club", "community"]].merge(clubs, on="club")
    members = members[members["league"].isin(leagues)]
    a, b = st.columns(2)
    with a:
        st.subheader("Grup × Lig")
        st.dataframe(members.pivot_table(index="community", columns="league", values="club",
                                         aggfunc="count", fill_value=0).rename_axis("Grup"), width="stretch")
    with b:
        st.subheader("En güçlü köprüler")
        ui.table(bt[bt["club"].isin(H)].nlargest(10, "betweenness"), ["club", "betweenness"])
    st.subheader("Gruplardaki kulüpler")
    ui.table(members.sort_values(["community", "league"]), ["community", "club", "league", "country"])

seeds = ui.read_output("community_seeds.csv")
if seeds is not None:
    with st.expander("Louvain kararlılığı: 20 farklı seed"):
        ui.table(seeds)

ui.explain(
    "Hangi kulüpler kendi aralarında çok transfer yapıyor, grupları kim bağlıyor?",
    "Louvain (seed=42, ağırlık=transfer sayısı) yönsüz ağda. Betweenness ağırlıksız hesaplanır. "
    "NMI grupların liglerle örtüşmesini ölçer (1 = birebir aynı). Üstteki üç sayı beş sezonun tamamı için.",
    "Gruplar liglerle örtüşmüyorsa lig ötesi transfer koridorları var demektir. Büyük daireler gruplar arası köprülerdir. "
    "Grup numarası sıralama değildir ve sezondan sezona aynı grubu göstermez.",
)
