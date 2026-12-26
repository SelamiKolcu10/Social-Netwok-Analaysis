"""Çeşitlilik. SAHİBİ: Yunus. Bu dosyayı sadece Yunus düzenler."""
import boot  # noqa: F401
import streamlit as st

from app.core import ui

ui.page_header("Çeşitlilik", "Yunus", ui.finding("diversity"))
season, leagues, weak = ui.filters()
_, clubs, G = ui.inputs(season)
ui.need("divrank.csv")
dr, stats = ui.scores("divrank.csv", season), ui.read_output("stats.csv")
STAT_LABELS = {"nodes": "Kulüp", "edges": "Kenar", "transfers": "Transfer", "density": "Yoğunluk",
               "components": "Parça", "giant_size": "En büyük parça", "diameter": "Çap",
               "avg_degree": "Ort. derece"}
if stats is not None:
    cols = st.columns(len(stats))
    for c, r in zip(cols, stats.itertuples()):
        v = float(r.value)
        c.metric(STAT_LABELS.get(r.metric, r.metric), f"{v:.0f}" if v == int(v) else f"{v:.3g}")
if dr is not None:
    H = ui.keep_leagues(G, leagues)
    ui.network(H, dict(zip(dr["club"], dr["divrank"])), min_edge=weak)
    ui.league_legend()
    div = ui.read_output("diversity.csv")
    if div is not None:
        st.subheader("İlk 10 ne kadar çeşitli?")
        st.dataframe(div.rename(columns={"ranking": "Sıralama", "leagues": "Farklı lig",
                                         "groups": "Farklı Louvain grubu",
                                         "connected_pairs": "Birbirine bağlı çift (45'te)"}),
                     hide_index=True, width="stretch")
        st.caption("Beş sezonun tamamı.")
    st.subheader("İlk 10: yönsüz PageRank ve DivRank")
    a, b = st.columns(2)
    if "pagerank_u" in dr:
        ui.table(dr.nlargest(10, "pagerank_u").merge(clubs, on="club"), ["club", "pagerank_u", "league"], host=a)
    ui.table(dr.nlargest(10, "divrank").merge(clubs, on="club"), ["club", "divrank", "league"], host=b)

dist, deg = ui.read_output("degree_distribution.csv"), ui.read_output("degrees.csv")
if dist is not None:
    st.subheader("Derece dağılımı")
    wide = dist[dist["network"] == "wide"]
    a, b = st.columns(2)
    with a:
        st.markdown("**Ana ağ:** kaç kulübün kaç ortağı var?")
        ui.degree_chart(dist[dist["network"] == "main"])
    if len(wide):
        with b:
            st.markdown("**Geniş ağ:** çok ortaklı kulüpler ne kadar az?")
            ui.ccdf_chart(wide)
    st.caption("Derece = bir kulübün en az bir transfer yaptığı farklı kulüp sayısı. Geniş ağda kulüplerin çoğunun "
               "ortağı az, küçük bir azınlığın çok fazla.")
    if deg is not None:
        with st.expander("Bütün kulüplerin dereceleri"):
            ui.table(deg, ["club", "degree", "in_degree", "out_degree"])

xy = ui.read_output("embeddings_2d.csv")
if xy is not None:
    st.subheader("Node2Vec haritası")
    ui.league_scatter(xy.merge(clubs, on="club"), height=560)
    st.caption("Her nokta bir kulüp. Yürüyüşlerde birlikte geçen kulüpler yakın düşer (32 boyut → PCA ile 2 boyut). "
               "Beş sezonun tamamı.")

ui.explain(
    "Önemli ama birbirinin kopyası olmayan kulüpler kim? Ağ ne kadar sıkı bağlı?",
    "DivRank (α=0,25, λ=0,9) yönsüz ağda; puan o an güçlü komşuya akar. Adil karşılaştırma için PageRank de yönsüz ağda. "
    "Derece, yoğunluk ve çap beş sezonun tamamından hesaplanır.",
    "DivRank ilk 10'unda bağlı çift sayısı PageRank'ten azsa liste daha çeşitlidir. "
    "DivRank 'her ligden bir kulüp' garantisi vermez, ağdaki komşuluğa bakar.",
)
