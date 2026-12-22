"""Gruplar ve Köprüler. SAHİBİ: Selami. Bu dosyayı sadece Selami düzenler."""
import boot  # noqa: F401
import streamlit as st

from app.core import ui
from app.core.theme import LEAGUE_COLORS

ui.page_header("Gruplar ve Köprüler", "Selami", ui.finding("groups"))
_, clubs, G = ui.inputs()
com, bt = ui.need("communities.csv"), ui.need("betweenness.csv")
scores = ui.read_output("community_scores.csv")
if scores is not None:
    s = dict(zip(scores["metric"], scores["value"]))
    c1, c2, c3 = st.columns(3)
    c1.metric("Modülerlik (Q)", f"{s['modularity']:.3f}")
    c2.metric("Grup–lig uyumu (NMI)", f"{s['nmi']:.2f}")
    c3.metric("Lig ötesi grup", int(s["cross_league_groups"]))
if com is not None and bt is not None:
    palette = list(LEAGUE_COLORS.values())
    color_by = {r.club: palette[r.community % len(palette)] for r in com.itertuples()}
    ui.network(G, dict(zip(bt["club"], bt["betweenness"])), color_by=color_by)
    st.caption("Renk = Louvain grubu · Boyut = betweenness (köprülük)")
    a, b = st.columns(2)
    with a:
        st.subheader("Grup × Lig")
        table = ui.read_output("community_league.csv")
        if table is not None:
            st.dataframe(table, width="stretch")
    with b:
        st.subheader("En güçlü köprüler")
        st.dataframe(bt.head(10), hide_index=True, width="stretch")
    st.subheader("Gruplardaki kulüpler")
    members = ui.read_output("communities.csv").merge(clubs, on="club")
    st.dataframe(members.sort_values(["community", "league"]), hide_index=True, width="stretch")

seeds = ui.read_output("community_seeds.csv")
if seeds is not None:
    with st.expander("Louvain kararlılığı: 20 farklı seed"):
        st.dataframe(seeds, hide_index=True, width="stretch")

ui.explain(
    "Hangi kulüpler kendi aralarında çok transfer yapıyor, grupları kim bağlıyor?",
    "Louvain (seed=42, ağırlık=transfer sayısı) yönsüz ağda. Betweenness ağırlıksız hesaplanır. "
    "NMI grupların liglerle örtüşmesini ölçer (1 = birebir aynı).",
    "Gruplar liglerle örtüşmüyorsa lig ötesi transfer koridorları var demektir. Büyük daireler gruplar arası köprülerdir.",
)
