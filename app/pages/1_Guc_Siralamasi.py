"""Güç Sıralaması. SAHİBİ: Muhammet. Bu dosyayı sadece Muhammet düzenler."""
import boot  # noqa: F401
import streamlit as st

from app.core import ui

ui.page_header("Güç Sıralaması", "Muhammet", ui.finding("power"))
season, leagues, weak = ui.filters()
_, clubs, G = ui.inputs(season)
ui.need("pagerank.csv")
pr = ui.scores("pagerank.csv", season)
LABELS = {"pagerank_count": "Transfer sayısı", "pagerank_fee": "Bonservis",
          "reverse_pagerank": "Satıcı (Ters PR)"}
if pr is not None:
    by = st.radio("Sırala", list(LABELS), horizontal=True, format_func=LABELS.get)
    H = ui.keep_leagues(G, leagues)
    pr = pr[pr["club"].isin(H)].sort_values(by, ascending=False)
    ui.network(H, dict(zip(pr["club"], pr[by])), selected=pr.iloc[0]["club"], min_edge=weak)
    ui.league_legend()
    st.subheader("İlk 10")
    ui.bars(pr.head(10), "club", by, f"PageRank puanı · {LABELS[by]}")
    ui.table(pr.merge(clubs, on="club"), ["club", "league", *LABELS])

    val = ui.read_output("pagerank_value.csv")
    if val is not None:
        st.subheader("PageRank ile kadro değeri uyuşuyor mu?")
        st.dataframe(val.assign(measure=val["measure"].map(LABELS),
                                p_value=val["p_value"].map(lambda p: "< 0,001" if p < .001 else f"{p:.2f}".replace(".", ","))).rename(
            columns={"measure": "Sıralama", "spearman": "Spearman ρ", "p_value": "p"}),
            hide_index=True, width="stretch")
        st.caption("ρ 1'e yakınsa sıralama kadro değeriyle aynı yönde, 0'a yakınsa ilgisiz. Beş sezonun tamamı.")

ui.explain(
    "En güçlü alıcı ve en etkili satıcı kulüp kim?",
    "PageRank (α=0,85) yönlü satan→alan ağında. Ters PageRank'te oklar çevrilir. "
    "Kadro değeri: kulübün güncel oyuncularının piyasa değeri toplamı (Transfermarkt).",
    "Önemli kulüplerden oyuncu alan kulüp yükselir. Sayı ve bonservis ağırlığı farklı kulüpleri öne çıkarabilir: "
    "çok sayıda ucuz/bedelsiz transfer yapan kulüp sayıda, pahalı transfer yapan bonserviste öne geçer. "
    "Lig filtresi listeyi daraltır, puanları yeniden hesaplamaz.",
)
