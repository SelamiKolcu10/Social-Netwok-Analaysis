"""Gruplar ve Köprüler. SAHİBİ: Selami. Bu dosyayı sadece Selami düzenler."""
import boot  # noqa: F401
import pandas as pd
import streamlit as st

from app.core import ui
from app.core.theme import LEAGUE_COLORS

# TODO(Selami): gerçek veriden sonra sonuç cümlesini yaz.
ui.page_header("Gruplar ve Köprüler", "Selami", None)
_, clubs, G = ui.inputs()
com, bt = ui.need("communities.csv"), ui.need("betweenness.csv")
if com is not None and bt is not None:
    palette = list(LEAGUE_COLORS.values())
    color_by = {r.club: palette[r.community % len(palette)] for r in com.itertuples()}
    ui.network(G, dict(zip(bt["club"], bt["betweenness"])), color_by=color_by)
    st.caption("Renk = Louvain grubu · Boyut = betweenness (köprülük)")
    a, b = st.columns(2)
    with a:
        st.subheader("Grup × Lig")
        st.dataframe(pd.crosstab(com.merge(clubs, on="club")["community"],
                                 com.merge(clubs, on="club")["league"]), width="stretch")
    with b:
        st.subheader("En güçlü köprüler")
        st.dataframe(bt.head(10), hide_index=True, width="stretch")

ui.explain(
    "Hangi kulüpler kendi aralarında çok transfer yapıyor, grupları kim bağlıyor?",
    "Louvain (seed=42, ağırlık=transfer sayısı) yönsüz ağda. Betweenness ağırlıksız hesaplanır.",
    "Gruplar liglerle örtüşmüyorsa lig ötesi transfer koridorları var demektir. Büyük daireler gruplar arası köprülerdir.",
)
