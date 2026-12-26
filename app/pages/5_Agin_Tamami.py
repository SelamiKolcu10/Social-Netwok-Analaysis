"""Ağın Tamamı: heterojen ağ, geniş ağ, görünüm karşılaştırması. SAHİBİ: Muhammet. Bu dosyayı sadece Muhammet düzenler."""
import boot  # noqa: F401
import streamlit as st

from app.core import data, ui

ui.page_header("Ağın Tamamı", "Muhammet", ui.finding("network"))
season = ui.season_filter()
transfers, clubs, G = ui.inputs(season)
counts = ui.need("hetero_stats.csv")
EDGES = {"from": "Oyuncu → satan kulüp", "to": "Oyuncu → alan kulüp", "nationality": "Oyuncu → ülke (uyruk)",
         "plays_in": "Kulüp → lig", "located_in": "Lig → ülke"}
NETS = {"main": "Ana ağ", "wide": "Geniş ağ"}
if counts is not None:
    main = counts[(counts["network"] == "main") & (counts["kind"] == "node")].set_index("type")["count"]
    for c, (k, v) in zip(st.columns(4), ui.NODE_TYPES.items()):
        c.metric(v, f"{main.get(k, 0):,}".replace(",", "."))

st.subheader("Bir kulübün çevresi: oyuncu, kulüp, lig, ülke")
names = sorted(G)
club = st.selectbox("Kulüp", names, index=names.index("Galatasaray") if "Galatasaray" in names else 0)
ui.hetero_network(club, transfers, clubs, ui.nationality())

if counts is not None:
    a, b = st.columns(2)
    for host, kind, title, labels in ((a, "node", "Düğüm türleri", ui.NODE_TYPES), (b, "edge", "Kenar türleri", EDGES)):
        t = counts[counts["kind"] == kind].pivot(index="type", columns="network", values="count").reindex(labels)
        t.loc["Toplam"] = t.sum()
        host.subheader(title)
        host.dataframe(t.rename(index=labels, columns=NETS).rename_axis("Tür").astype("Int64"), width="stretch")
    st.caption("Ana ağ: 8 ligin seçili kulüpleri. Geniş ağ: 5 sezonda bu 8 ligde oynamış kulüpler "
               "ve onlarla iş yapanlar (en az 5 transfer).")

nat = ui.read_output("nationality.csv")
if nat is not None and len(nat):
    st.subheader("Oyuncular hangi ülkelerden?")
    ui.bars(nat.head(15), "country", "players", "Oyuncu")

cmp_, views = ui.read_output("views_compare.csv"), ui.read_output("views.csv")
if cmp_ is not None and views is not None:
    st.subheader("Farklı görünümler aynı kulüpleri mi öne çıkarıyor?")
    VIEWS = {"club_count": "Kulüp ağı (sayı)", "club_fee": "Kulüp ağı (bonservis)", "hetero": "Heterojen ağ",
             "wide": "Geniş kulüp ağı"}
    shown = [v for v in VIEWS if v in views]
    for c, v in zip(st.columns(len(shown)), shown):
        c.markdown(f"**{VIEWS[v]}**")
        c.markdown("\n".join(f"{i}. {n}" for i, n in enumerate(views.nlargest(10, v)["club"], 1)))
    st.dataframe(cmp_.assign(a=cmp_["a"].map(VIEWS), b=cmp_["b"].map(VIEWS)).rename(columns={
        "a": "Görünüm A", "b": "Görünüm B", "spearman": "Spearman ρ", "top10": "İlk 10'da ortak"}),
        hide_index=True, width="stretch")
    st.caption("Hepsi PageRank, aynı kulüpler. ρ 1'e yakınsa iki görünüm aynı sırayı veriyor.")

wide, ws = ui.read_output("wide_scores.csv"), ui.read_output("wide_stats.csv")
if wide is not None and ws is not None:
    st.subheader("Geniş kulüp ağı")
    w = dict(zip(ws["metric"], ws["value"].astype(float)))
    cells = [("Kulüp", f"{w['nodes']:.0f}"), ("Kenar", f"{w['edges']:.0f}"), ("Yoğunluk", f"{w['density']:.3f}"),
             ("Çap", f"{w['diameter']:.0f}"), ("Modülerlik", f"{w['modularity']:.2f}"), ("Grup", f"{w['communities']:.0f}")]
    for c, (k, v) in zip(st.columns(len(cells)), cells):
        c.metric(k, v)
    ui.table(wide.head(50), ["club", "league", "pagerank_count", "pagerank_fee", "reverse_pagerank",
                             "divrank", "betweenness", "community"])
    st.caption("Transfer sayısı PageRank'ine göre ilk 50 kulüp. Ligi boş olanlar veri setinin lig listesinde yok.")

files = data.gephi_files()
if files:
    st.subheader("Gephi dosyaları")
    TITLES = {"kulup_agi": "Kulüp ağı", "heterojen_ag": "Heterojen ağ", "genis_ag": "Geniş ağ"}
    for c, f in zip(st.columns(len(files)), files):
        c.download_button(TITLES.get(f.stem, f.stem) + " (.gexf)", f.read_bytes(), file_name=f.name, width="stretch")
    st.caption("Gephi'de File → Open ile açılır. Renk, boyut ve konum hazır gelir.")

ui.explain(
    "Yalnız kulüplere değil, oyunculara, liglere ve ülkelere de bakınca ağ nasıl görünüyor?",
    "Dört düğüm türü: oyuncu, kulüp, lig, ülke. Kulüp ağı bu ağdan türetilir: oyuncu A'dan B'ye gittiyse A → B oku. "
    "Heterojen PageRank dört tür birlikteyken, yönsüz hesaplanır; yalnız kulüpler sıralanır.",
    "Görünümler farklı sorulara cevap verir: kulüp ağı 'kimden alıyor', heterojen ağ 'ne kadar çok oyuncu, lig ve ülkeye "
    "bağlı' der. Sıralar aynı çıkmıyorsa bu bir hata değil, bakış farkıdır.",
)
