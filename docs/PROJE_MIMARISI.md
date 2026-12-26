# PageRank FC: Futbol Transfer Ağı

**BLM4150 Sosyal Ağ Analizine Giriş · Grup 11 · Güz 2026-2027**
Selami Kolcu · Muhammet Akdaş · Yunus İnak · Batuhan Aktaş

> 8 ligin değerli kulüpleri arasındaki transferleri ağ olarak kuruyoruz. Bu ağda en güçlü kulüpleri, transfer gruplarını, birbirine benzeyen kulüpleri ve gelecekte olabilecek transferleri buluyoruz.

## 1. Kim ne yapıyor?

Herkesin iki algoritması, bir ortak işi ve arayüzde bir sayfası var.

| Kişi | 1. algoritma | 2. algoritma | Ortak iş | Arayüz sayfası |
|---|---|---|---|---|
| **Selami** | Louvain (topluluk) | Betweenness (köprü kulüpler) | Arayüzün iskeleti, sezon sonuçları ve süzgeci | Ana Sayfa, Gruplar ve Köprüler |
| **Muhammet** | PageRank | Ters PageRank (satıcı kulüpler) | Veri, temizleme, heterojen ağ, geniş ağ, görünüm karşılaştırması | Güç Sıralaması, Ağın Tamamı |
| **Yunus** | DivRank | Node2Vec (kulüp vektörleri) | Derece dağılımı, yoğunluk, çap, Gephi dosyaları | Çeşitlilik |
| **Batuhan** | SimRank | Random Forest (transfer tahmini) | Yeni bağ tahmini, oyuncu–kulüp SimRank, testler | Benzerlik ve Tahmin |

**Kalan işler (27 Aralık 2026):**

| Kişi | Yapacağı |
|---|---|
| **Muhammet** | Geniş ağın yeni kuralını (`prepare.py`: küme düşenler dahil, en az 5 transfer) kontrol eder, rapor 1–2'yi son hâline getirir |
| **Selami** | Kapsam mesajını hocaya gönderir (`docs/SUNUM.md`), rapor 3 ve 6'yı son hâline getirir, demoyu dener |
| **Yunus** | Rapor 4'e eklenen Gephi görüntüsünü ve yeni geniş ağ derece sayılarını kontrol eder, bölümünü son hâline getirir |
| **Batuhan** | Testleri kendi bilgisayarında çalıştırır, iki kulüp sorgusunu dener (Benzerlik ve Tahmin), rapor 5'i son hâline getirir |
| **Herkes** | Bölümünü 2 dakikada anlatır, yedek konusunu okur, toplu prova yapar |

**Louvain ile betweenness neden aynı kişide?** Louvain ağı gruplara ayırır, betweenness o grupları birbirine bağlayan kulüpleri bulur. İkisi tek bir hikâye anlatır: "Transfer grupları bunlar, aralarındaki köprüler de şu kulüpler."

**İşler nerede birbirine bağlı?**
- Yunus'un DivRank listesinin çeşitliliği, Selami'nin Louvain gruplarıyla ölçülür.
- Batuhan'ın tahmin modeli PageRank, betweenness, Louvain, DivRank, SimRank ve Node2Vec sonuçlarını kullanır.
- Herkes Muhammet'in hazırladığı ağı kullanır. O bitene kadar bölüm 9'daki örnek veriyle çalışılır, kimse beklemez.

## 2. Mimari

```mermaid
flowchart TD
    A["Transfermarkt CSV dosyaları"] --> B["1. Temizleme<br/>prepare.py"]
    B --> C["2. Ağ kurma<br/>graph.py"]
    C --> H["Heterojen ağ<br/>Oyuncu, Kulüp, Lig, Ülke"]
    H --> G["Muhammet<br/>Görünüm karşılaştırması"]
    G --> O
    H --> K["Homojen kulüp ağı<br/>satan → alan"]
    K --> S["Selami<br/>Louvain, Betweenness"]
    K --> M["Muhammet<br/>PageRank, Ters PageRank"]
    K --> Y["Yunus<br/>DivRank, Node2Vec"]
    K --> T["Batuhan<br/>SimRank"]
    M --> R["Batuhan<br/>Random Forest"]
    Y --> R
    T --> R
    S --> O["outputs/ klasörü<br/>sonuç CSV'leri"]
    M --> O
    Y --> O
    T --> O
    R --> O
    O --> U["Streamlit + pyvis arayüzü"]
```

**Temel kural:** Arayüz hesap yapmaz, `outputs/` klasöründeki hazır sonuçları okur. Böylece sunumda hızlı açılır ve bir kişinin kodu bozulursa diğer sayfalar çalışmaya devam eder.

### Klasör yapısı

```text
pagerank-fc/
├── data/
│   ├── raw/                  # indirilen CSV'ler (GitHub'a yüklenmez)
│   ├── processed/            # transfers_clean, clubs, club_values, players (uyruk), wide_*
│   └── sample/               # bölüm 9'daki örnek veri
├── src/
│   ├── prepare.py            # Muhammet
│   ├── graph.py              # Muhammet
│   ├── pagerank.py           # Muhammet
│   ├── hetero.py             # Muhammet: heterojen ve geniş ağ
│   ├── community.py          # Selami: Louvain, Betweenness
│   ├── seasons.py            # Selami: sezon sezon sonuçlar
│   ├── findings.py           # Selami: sayfa sonuç cümleleri
│   ├── dashboard.py          # Selami: docs/PageRankFC.html verisi
│   ├── divrank.py            # Yunus
│   ├── stats.py              # Yunus
│   ├── export.py             # Yunus: Gephi dosyaları
│   ├── embedding.py          # Yunus: Node2Vec
│   ├── simrank.py            # Batuhan
│   └── predict.py            # Batuhan: Random Forest
├── outputs/                  # herkesin sonuç dosyaları
├── app/
│   ├── Ana_Sayfa.py          # Selami
│   └── pages/                # herkes kendi sayfasını yazar
├── requirements.txt
└── README.md
```

## 3. Veri

**Kaynak:** Kaggle'da "Football Data from Transfermarkt" (`dcaribou/transfermarkt-datasets`). Ücretsiz, API gerekmez.

**Kapsam:** Premier League, La Liga, Serie A, Bundesliga ve Ligue 1'den kadro değeri en yüksek 12'şer; Süper Lig, Liga Portugal ve Eredivisie'den 8'er kulüp, toplam 84. Sezonlar: 2021/22 – 2025/26. **Geniş ağ:** 5 sezonda 8 ligde oynamış kulüpler (küme düşenler dahil) ve onlarla iş yapanlar; en az 5 transferli olanlar (714).

| Dosya | Ne için? |
|---|---|
| `transfers.csv` | Oyuncu, eski kulüp, yeni kulüp, tarih, sezon, bonservis |
| `players.csv` | Uyruk, piyasa değeri, şimdiki kulüp |
| `clubs.csv` | Kulüp adı ve ligi |
| `competitions.csv` | Lig ve ülke |

### Temizleme adımları

1. Sadece 5 sezonu tut. Dosyada 2026 yazının ilk transferleri de olabilir, onları çıkar.
2. 84 kulübü seç. `clubs.csv` içindeki kadro değeri boşsa, `players.csv` içindeki oyuncu değerlerini kulübe göre topla.
3. Hem satanı hem alanı bu 84 kulüpten olan transferleri tut.
4. Tekrarlanan satırları ve aynı kulüpten aynı kulübe görünen satırları sil.
5. **Kiralık dönüşlerini çıkar.** Dosyada "kiralık" sütunu görünmüyor. Bir oyuncu A'dan B'ye gidip yaklaşık bir yıl içinde bedelsiz olarak A'ya dönmüşse, dönüş satırını sil. Yoksa kiralıklar iki kez sayılır.
6. Bonservisi boş olanları silme. Transfer sayısında kalsınlar, bonservis ağırlığında sayılmasınlar.

> **İlk gün kontrolü:** Temizlikten sonra kulüpler arasında kaç transfer kaldığına bakın. Kulüp sayısı `prepare.py` içindeki `CLUBS_PER_LEAGUE` ile değişir.

### Ortak dosya formatı

Herkes bu iki dosyayı okur. Sütun adlarını kimse tek başına değiştirmez.

- `transfers_clean.csv`: `player, from_club, to_club, season, fee`
- `clubs.csv`: `club, league, country`
- Ek dosyalar: `players.csv` (`player, nationality`), `wide_transfers.csv`, `wide_clubs.csv` (aynı sütunlar)

## 4. Ağ

| | Heterojen ağ | Homojen kulüp ağı |
|---|---|---|
| Düğümler | Oyuncu, Kulüp, Lig, Ülke | Sadece kulüp |
| Kenarlar | Transfer, ligi, ülkesi, uyruk | Satan kulüp → alan kulüp |
| Ağırlık | Yok | Transfer sayısı veya toplam bonservis |
| Nerede kullanılır? | Kulüp ağını türetmek, görünüm karşılaştırması, SimRank karşılaştırması | Bütün diğer algoritmalar |

**Yön her algoritmada aynı kullanılmaz:**

| Algoritma | Ağ |
|---|---|
| PageRank, Ters PageRank, SimRank | Yönlü |
| Louvain, Betweenness, DivRank, Node2Vec, çap | Yönsüz |

```python
# src/graph.py
import networkx as nx
import pandas as pd

def club_graph(transfers: pd.DataFrame, clubs: pd.DataFrame) -> nx.DiGraph:
    """Yönlü kulüp ağı. count = transfer sayısı, fee = toplam bonservis."""
    G = nx.DiGraph()
    for r in clubs.itertuples():
        G.add_node(r.club, league=r.league)
    for (a, b), g in transfers.groupby(["from_club", "to_club"]):
        G.add_edge(a, b, count=len(g), fee=float(g["fee"].fillna(0).sum()))
    return G

def undirected(G: nx.DiGraph) -> nx.Graph:
    """A→B ve B→A varsa ağırlıkları toplar. G.to_undirected() bunu yapmaz."""
    U = nx.Graph()
    U.add_nodes_from(G.nodes(data=True))
    for a, b, d in G.edges(data=True):
        old = U.get_edge_data(a, b, {"count": 0, "fee": 0.0})
        U.add_edge(a, b, count=old["count"] + d["count"], fee=old["fee"] + d["fee"])
    return U

def hetero_graph(transfers, clubs, nationality=None) -> nx.MultiDiGraph:
    """Dört düğüm türlü ağ. nationality: {oyuncu: ülke}"""
    H = nx.MultiDiGraph()
    for r in clubs.itertuples():
        H.add_edge(("club", r.club), ("league", r.league), type="plays_in")
        H.add_edge(("league", r.league), ("country", r.country), type="located_in")
    for r in transfers.itertuples():
        H.add_edge(("player", r.player), ("club", r.from_club), type="from", season=r.season)
        H.add_edge(("player", r.player), ("club", r.to_club), type="to", season=r.season)
    for p, c in (nationality or {}).items():
        H.add_edge(("player", p), ("country", c), type="nationality")
    return H
```

## 5. Kişi kişi yapılacaklar

"Örnek sonuç" satırları bölüm 9'daki 24 transferlik küçük ağdan gelir. Kodunuz doğruysa aynı sayıları görürsünüz. Bunlar projenin sonucu değildir.

### 5.1 Selami: Louvain ve Betweenness

**Louvain: "Hangi kulüpler kendi aralarında çok transfer yapıyor?"**
Başta her kulüp ayrı bir gruptur. Bir kulüp komşusunun grubuna geçince gruplaşma kalitesi (modülerlik) artıyorsa oraya geçer. Artış bitene kadar devam eder.

**Betweenness: "Grupları kim bağlıyor?"**
Kulüpler arasındaki en kısa yolların ne kadarı bu kulüpten geçiyor? Çok geçiyorsa kulüp bir köprüdür.

```python
# src/community.py
import networkx as nx
import pandas as pd

def louvain(U: nx.Graph, seed: int = 42):
    groups = nx.community.louvain_communities(U, weight="count", seed=seed)
    groups = sorted(groups, key=len, reverse=True)
    q = nx.community.modularity(U, groups, weight="count")
    rows = [(c, i) for i, g in enumerate(groups) for c in sorted(g)]
    return pd.DataFrame(rows, columns=["club", "community"]), q

def betweenness(U: nx.Graph) -> pd.DataFrame:
    # Ağırlık verilmez: NetworkX ağırlığı "uzaklık" sayar, çok transfer uzak görünür.
    s = pd.Series(nx.betweenness_centrality(U), name="betweenness")
    return s.sort_values(ascending=False).rename_axis("club").reset_index()
```

- **Örnek sonuç:** Modülerlik yaklaşık 0,61. En güçlü köprüler: Man City 0,377, Newcastle 0,263, Arsenal 0,237.
- **Dikkat:** Louvain rastgelelik içerir. Örnek ağda `seed` değişince 5 veya 6 grup çıkıyor. `seed=42` sabit kalsın. Raporda 20 farklı seed deneyip modülerlik aralığını yazın.
- **Cevaplanacak soru:** Gruplar liglerle aynı mı, yoksa ligleri aşan gruplar var mı?
- **Sezonlar:** `seasons.py` her sezonu ayrı ağ olarak hesaplar, arayüzdeki sezon seçimi bunu okur.
- **Çıktılar:** `communities.csv`, `betweenness.csv`, `season_scores.csv`, `season_stats.csv`
- [x] Louvain · [x] Betweenness · [x] Grup ve lig tablosu · [x] Sezon sonuçları · [x] Arayüz iskeleti · [x] Gruplar ve Köprüler sayfası

### 5.2 Muhammet: PageRank ve Ters PageRank

**PageRank: "En güçlü alıcı kim?"** Önemli kulüplerden oyuncu alan kulüp de önemli olur.
**Ters PageRank: "En etkili satıcı kim?"** Oklar ters çevrilir, aynı hesap tekrar yapılır.

```python
# src/pagerank.py
import networkx as nx
import pandas as pd

def pagerank_table(G: nx.DiGraph, alpha: float = 0.85) -> pd.DataFrame:
    df = pd.DataFrame({
        "pagerank_count": nx.pagerank(G, alpha=alpha, weight="count"),
        "pagerank_fee": nx.pagerank(G, alpha=alpha, weight="fee"),
        "reverse_pagerank": nx.pagerank(G.reverse(), alpha=alpha, weight="count"),
    })
    return df.sort_values("pagerank_count", ascending=False).rename_axis("club").reset_index()
```

- **Örnek sonuç:** Sayıya göre ilk sırada Beşiktaş (0,128). Ters PageRank'te ilk sırada PSG (0,088).
- **Cevaplanacak soru:** Transfer sayısı ile bonservis farklı kulüpleri mi öne çıkarıyor?
- **Ek kontrol:** PageRank sırası ile kadro değeri sırası ne kadar uyuşuyor? (Spearman korelasyonu)
- **Heterojen ve geniş ağ:** `hetero.py` dört düğüm türünü sayar, PageRank'i heterojen ve geniş ağda da hesaplar, görünümleri karşılaştırır.
- **Çıktılar:** `pagerank.csv`, `pagerank_value.csv`, `hetero_stats.csv`, `nationality.csv`, `views.csv`, `views_compare.csv`, `wide_stats.csv`, `wide_scores.csv`
- [x] Veri ve temizleme · [x] Ağ kurma · [x] PageRank · [x] Ters PageRank · [x] Heterojen ve geniş ağ · [x] Güç Sıralaması ve Ağın Tamamı sayfaları

### 5.3 Yunus: DivRank ve Node2Vec

**DivRank: "Önemli ama birbirinin kopyası olmayan kulüpler kim?"** Puan, o an güçlü olan komşuya daha çok akar. Her bölgede bir lider öne çıkar, komşuları geriler.
**Node2Vec: "Kulüpleri sayılara nasıl çeviririz?"** Ağda rastgele yürüyüşler yapılır. Yürüyüşlerde yan yana geçen kulüpler benzer vektör alır.

```python
# src/divrank.py
import networkx as nx
import numpy as np
import pandas as pd

def divrank(U: nx.Graph, alpha=0.25, lam=0.9, max_iter=1000, tol=1e-10) -> pd.DataFrame:
    nodes = list(U)
    A = nx.to_numpy_array(U, nodelist=nodes, weight="count")
    row = A.sum(axis=1, keepdims=True)
    P0 = np.divide(alpha * A, row, out=np.zeros_like(A), where=row > 0)
    P0 += np.diag(np.where(row.ravel() > 0, 1 - alpha, 1.0))   # kendinde kalma payı
    prior = np.ones(len(nodes)) / len(nodes)
    pi = prior.copy()
    for _ in range(max_iter):
        W = P0 * pi                              # güçlü düğüm daha çok çeker
        W /= W.sum(axis=1, keepdims=True)
        new = (1 - lam) * prior + lam * (pi @ W)
        done = np.abs(new - pi).sum() < tol
        pi = new
        if done:
            break
    df = pd.DataFrame({"club": nodes, "divrank": pi})
    return df.sort_values("divrank", ascending=False, ignore_index=True)
```

```python
# src/embedding.py
import networkx as nx
import pandas as pd

def node2vec_vectors(U: nx.Graph, dim=32, seed=42) -> pd.DataFrame:
    from node2vec import Node2Vec
    n2v = Node2Vec(U, dimensions=dim, walk_length=20, num_walks=100,
                   weight_key="count", workers=1, seed=seed, quiet=True)
    model = n2v.fit(window=5, min_count=1, seed=seed)
    return pd.DataFrame({c: model.wv[str(c)] for c in U}).T.rename_axis("club")
```

- **Örnek sonuç:** DivRank ilk 4: Man City, Beşiktaş, Liverpool, Milan. İlk 8'de birbirine bağlı kulüp çifti PageRank'te 4, DivRank'te 1.
- **Adil karşılaştırma:** DivRank yönsüz ağda çalışır. Bu yüzden karşılaştırılan PageRank da yönsüz ağda hesaplanır.
- **Çeşitlilik nasıl ölçülür?** İlk 10'da (1) kaç farklı lig, (2) kaç farklı Louvain grubu, (3) birbirine bağlı kaç çift var?
- **Dikkat:** DivRank "her ligden bir kulüp" garantisi vermez, ağdaki komşuluğa bakar. Örnek ağda DivRank ilk 8'inde 4 farklı lig var, PageRank'te ise 8. sıradaki eşitliğe göre 4 veya 5. Yani lig sayısı artmadı, fark bağlı çift sayısında görüldü. Gerçek veride üç ölçüyü de raporlayın.
- **Çıktılar:** `divrank.csv`, `embeddings.csv`, `stats.csv`, `degree_distribution.csv`, `gephi/*.gexf`
- [x] Derece dağılımı, yoğunluk, çap · [x] DivRank · [x] PageRank karşılaştırması · [x] Node2Vec · [x] Gephi dosyaları · [x] Gephi görüntüsü rapora · [x] Çeşitlilik sayfası

> **Çap notu:** Ağ tek parça olmayabilir. Çap, en büyük bağlı parçada hesaplanır. Örnek ağda bu parça 18 kulüp ve çapı 7.

### 5.4 Batuhan: SimRank ve Random Forest

**SimRank: "Hangi kulüpler benziyor?"** Benzer kulüplerden oyuncu alan iki kulüp birbirine benzer.
**Random Forest: "Bu iki kulüp gelecek sezon transfer yapar mı?"** Her kulüp çifti bir satırdır, cevap 1 veya 0'dır.

```python
# src/simrank.py
import networkx as nx
import pandas as pd

def simrank_table(G: nx.DiGraph, c: float = 0.8) -> pd.DataFrame:
    s = nx.simrank_similarity(G, importance_factor=c)
    return pd.DataFrame(s).rename_axis("club")

def most_similar(sim: pd.DataFrame, club: str, k: int = 3) -> pd.Series:
    return sim.loc[club].drop(club).nlargest(k)
```

- **Örnek sonuç (c = 0,8):** Arsenal–Tottenham 0,40. Galatasaray–Trabzonspor 0,32, ortak satıcıları olmadığı hâlde.
- **Öneriyle uyum:** Öneride SimRank oyuncu–kulüp ağında yazıyor. Orada bir oyuncu az sayıda kulübe bağlı olduğu için skorlar küçük kalıyor (örnekte 0,12 ve 0,06). Ana sonuç olarak kulüp ağını kullanın, oyuncu–kulüp sonucunu karşılaştırma olarak gösterin.

**Tahmin modeli nasıl kurulur?**

| | Özellikler hangi sezonlardan? | Cevap hangi sezondan? |
|---|---|---|
| Eğitim | 2021/22 – 2023/24 | 2024/25 |
| Test | 2022/23 – 2024/25 | 2025/26 |

1. 84 kulüpten 3.486 farklı çift çıkar. Her çift bir satır olur.
2. Özellikler: ortak komşu, Adamic-Adar, geçmişteki transfer sayısı, aynı lig mi, aynı Louvain grubu mu, PageRank / DivRank / betweenness / derece toplamları, SimRank, Node2Vec benzerliği.
3. Random Forest eğitilir ve test sezonunda denenir.
4. Başarı ROC-AUC ile ölçülür. Transfer yapan çift az olacağı için Average Precision da yazılır.
5. Basit bir yöntemle (sadece Adamic-Adar) karşılaştırılır. Model onu geçemiyorsa bu da raporlanır.
6. **Yeni bağlar** (daha önce hiç transfer yapmamış çiftler) ayrıca ölçülür ve arayüzde kesikli çizgiyle gösterilir.

```python
# src/predict.py
from itertools import combinations
import networkx as nx
import numpy as np
import pandas as pd

def pair_features(U: nx.Graph, pr: dict, sim: pd.DataFrame, emb=None) -> pd.DataFrame:
    pairs = list(combinations(sorted(U), 2))
    aa = {(a, b): s for a, b, s in nx.adamic_adar_index(U, pairs)}
    rows = []
    for a, b in pairs:
        cos = 0.0
        if emb is not None:
            x, y = emb.loc[a].to_numpy(float), emb.loc[b].to_numpy(float)
            cos = float(x @ y / (np.linalg.norm(x) * np.linalg.norm(y)))
        rows.append({
            "a": a, "b": b,
            "common": len(set(U[a]) & set(U[b])),
            "adamic_adar": aa[(a, b)],
            "past": U.get_edge_data(a, b, {}).get("count", 0),
            "same_league": int(U.nodes[a]["league"] == U.nodes[b]["league"]),
            "pr_sum": pr[a] + pr[b],
            "simrank": sim.loc[a, b],
            "n2v_cos": cos,
        })
    return pd.DataFrame(rows)

def train_and_test(X_train, y_train, X_test, y_test, seed=42):
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.metrics import average_precision_score, roc_auc_score
    cols = [c for c in X_train if c not in ("a", "b")]
    model = RandomForestClassifier(n_estimators=300, min_samples_leaf=3,
                                   class_weight="balanced", random_state=seed)
    model.fit(X_train[cols], y_train)
    p = model.predict_proba(X_test[cols])[:, 1]
    scores = {
        "rf_auc": roc_auc_score(y_test, p),
        "rf_ap": average_precision_score(y_test, p),
        "baseline_auc": roc_auc_score(y_test, X_test["adamic_adar"]),
    }
    return model, X_test[["a", "b"]].assign(probability=p), scores
```

- **En önemli kural:** Bütün ağ özellikleri, tahmin için **sadece özellik sezonlarıyla** yeniden hesaplanır. 5 sezonluk hazır sonuçlar kullanılırsa model cevabı önceden görmüş olur.
- **Node2Vec notu:** Eğitim ve test için iki ayrı Node2Vec çalışır, vektörlerin sütunları birbirine denk gelmez. Bu yüzden vektörün kendisi değil, iki kulübün benzerliği (kosinüs) modele verilir.
- **Çıktılar:** `simrank.csv`, `player_simrank.csv`, `predictions.csv`, `model_scores.csv`
- [x] SimRank · [x] İki ağda karşılaştırma · [x] Çift tablosu · [x] Random Forest · [x] Yeni bağ tahmini · [x] Benzerlik ve Tahmin sayfası

## 6. Arayüz tasarımı

**Ana fikir: Kulüp Kartı.** Haritadan veya listeden bir kulüp seçilir. Sağda futbolcu kartı gibi tek bir kart açılır ve dört kişinin sonucu aynı kartta görünür. Aşağıdaki sayılar temsilîdir.

```text
┌──────────────┬────────────────────────────────────┬──────────────────────┐
│ PageRank FC  │  Kulüp   Transfer   Lig   Grup     │  MAN CITY            │
│              │   84        …        8      …      │  Premier League      │
│ Lig      [▾] ├────────────────────────────────────┤ ──────────────────── │
│ Sezon    [▾] │                                    │  Güç            #1   │
│ Renk     [▾] │          ●───────●                 │  Çeşitlilik     #1   │
│  Lig / Grup  │         ╱ ╲       ╲                │  Köprü          #1   │
│ Boyut    [▾] │        ●   ●───────●               │  Grup           2    │
│  PageRank    │         ╲         ╱                │ ──────────────────── │
│  DivRank     │          ●───────●                 │  En benzer 3 kulüp   │
│  Köprü       │                                    │  Olası 3 transfer    │
│ İlk N  ──●── │       interaktif transfer ağı      │                      │
├──────────────┴────────────────────────────────────┴──────────────────────┤
│  Seçilen kulübün transferleri: oyuncu · nereden · nereye · bonservis     │
└──────────────────────────────────────────────────────────────────────────┘
```

**Sayfalar:** Ana Sayfa (harita ve kart) · Güç Sıralaması · Gruplar ve Köprüler · Çeşitlilik · Benzerlik ve Tahmin · Ağın Tamamı (heterojen ağ, geniş ağ, Gephi)

**Görsel kurallar:**

| Öğe | Seçim |
|---|---|
| Arka plan / yazı | `#FFFFFF` / `#1B365D` |
| Vurgu (seçili kulüp, buton) | `#D85A30` |
| Premier League / La Liga | `#7F77DD` / `#D4537E` |
| Serie A / Bundesliga | `#378ADD` / `#E24B4A` |
| Ligue 1 / Süper Lig | `#1D9E75` / `#EF9F27` |
| Liga Portugal / Eredivisie | `#7A8B2A` / `#8A5A3C` |
| Daire boyutu | Seçilen algoritmanın puanı |
| Ok kalınlığı | Transfer sayısı |
| Tahmin edilen bağ | Kesikli turuncu çizgi |

Her sayfada bir başlık, bir ana görsel, bir tablo ve en üstte tek cümlelik sonuç olsun. Daha fazlası sayfayı kalabalıklaştırır.

> pyvis'te daireye tıklamak Streamlit'e bilgi göndermez. Kulüp seçimini `st.selectbox` ile yapın. Harita sürüklenir ve yakınlaşır, kart ise seçim kutusundan açılır.

```python
# app/Ana_Sayfa.py
import networkx as nx
import streamlit as st
from pyvis.network import Network

COLORS = {"Premier League": "#7F77DD", "La Liga": "#D4537E", "Serie A": "#378ADD",
          "Bundesliga": "#E24B4A", "Ligue 1": "#1D9E75", "Süper Lig": "#EF9F27",
          "Liga Portugal": "#7A8B2A", "Eredivisie": "#8A5A3C"}

def draw(G: nx.DiGraph, score: dict, selected=None, height=560) -> str:
    net = Network(height=f"{height}px", width="100%", directed=True, cdn_resources="in_line")
    top = max(score.values()) or 1
    for n, d in G.nodes(data=True):
        net.add_node(n, label=n, size=10 + 30 * score[n] / top, title=f"{n}: {score[n]:.3f}",
                     color="#D85A30" if n == selected else COLORS[d["league"]])
    for a, b, d in G.edges(data=True):
        net.add_edge(a, b, width=d["count"], title=f"{d['count']} transfer")
    return net.generate_html()

def show(G, score):
    club = st.sidebar.selectbox("Kulüp", sorted(G))
    st.iframe(draw(G, score, club), height=580)
```

## 7. Yol haritası

Haftalar öneridir, teslim tarihine göre sıkıştırın.

| Aşama | Muhammet | Selami | Yunus | Batuhan | Aşama ne zaman biter? |
|---|---|---|---|---|---|
| **1. Hazırlık** | Veriyi indirir, temizler | GitHub deposu, arayüz iskeleti | DivRank'i örnek veriyle yazar | SimRank'i örnek veriyle yazar | Herkesin kodu örnek veride çalışınca |
| **2. Algoritmalar** | Ağ, PageRank | Louvain, Betweenness | DivRank, istatistikler | SimRank | Sonuçlar `outputs/` içinde olunca |
| **3. Yapay zekâ** | Kadro değeri karşılaştırması | Ana sayfa ve kulüp kartı | Node2Vec | Random Forest | Model test sezonunda ölçülünce |
| **4. Birleştirme** | Kendi sayfası | Sayfaları birleştirir | Kendi sayfası | Kendi sayfası, kontrol | Arayüz baştan sona açılınca |
| **5. Teslim** | Rapor: veri, PageRank | Rapor: gruplar, arayüz | Rapor: DivRank, Node2Vec | Rapor: SimRank, tahmin | Herkes prova yapınca |

**Çalışma düzeni:**
- Herkes kendi dalında çalışır: `selami/louvain`, `yunus/divrank` gibi.
- Ana dala eklemeden önce kod örnek veride bir kez çalıştırılır.
- Herkes bir başkasının kodunu okur: Selami → Yunus, Yunus → Batuhan, Batuhan → Muhammet, Muhammet → Selami. Böylece hoca sorunca herkes en az iki konuyu bilir.

### Kurulum

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install pandas networkx scipy scikit-learn node2vec streamlit pyvis matplotlib
pip freeze > requirements.txt
streamlit run app/Ana_Sayfa.py
```

## 8. Riskler ve sunum

| Risk | Çözüm |
|---|---|
| Ağ çok seyrek çıkar | Lig başına kulüp sayısını artırın |
| Node2Vec kurulmaz | Python 3.11 veya 3.12 deneyin. Olmazsa model `emb=None` ile de çalışır |
| Random Forest basit yöntemi geçemez | İkisini de raporlayın, nedenini tartışın |
| Sunumda internet yok | Arayüz yerel çalışır, ekran görüntülerini de yanınıza alın |

**Hocaya söylenecek kapsam değişikliği:** Önerideki 8 lig ve 400–800 kulüp ölçeğini 714 kulüplük geniş ağ karşılıyor. Ayrıntılı analizler okunabilir olsun diye 84 kulüpte. Toplam düğüm (7.318) tahminin altında. Mesaj metni: `docs/SUNUM.md`.

**Sunum sırası:**
1. Muhammet: problem, veri, ağ, PageRank
2. Selami: Louvain grupları ve köprü kulüpler
3. Yunus: DivRank ile PageRank farkı, Node2Vec
4. Batuhan: SimRank ve transfer tahmini
5. Selami: arayüzde bir kulübün kartını canlı açar

**Teslimden önce:**
- [x] Kesin düğüm ve kenar sayıları rapora yazıldı
- [x] Örnek ağın sonuçları gerçek sonuç gibi kullanılmadı
- [x] Tahmin modelinde gelecek sezon bilgisi yok
- [ ] Herkes kendi algoritmasını tahtada anlatabiliyor

## 9. Örnek veri

Gerçek veri hazır olana kadar bunu `data/sample/` içine kaydedin. 2026 yazından 24 transfer içerir, bonservisler milyon sterlindir. Boş olanlar bilinmiyor.

`transfers_clean.csv`

```csv
player,from_club,to_club,season,fee
Enzo Fernández,Chelsea,Man City,26/27,125
Morgan Rogers,Aston Villa,Chelsea,26/27,117
Yan Diomande,RB Leipzig,Real Madrid,26/27,107
Bradley Barcola,PSG,Liverpool,26/27,106
Sandro Tonali,Newcastle,Tottenham,26/27,92.5
Ayyoub Bouaddi,Lille,Man City,26/27,81
Bruno Guimarães,Newcastle,Arsenal,26/27,75
Savinho,Man City,Tottenham,26/27,75
Anthony Gordon,Newcastle,Barcelona,26/27,69.3
Rodri,Man City,Barcelona,26/27,65
Gonçalo Ramos,PSG,Milan,26/27,63.7
Jeremy Jacquet,Rennes,Liverpool,26/27,55
Bernardo Silva,Man City,Real Madrid,26/27,0
Rafael Leão,Milan,Galatasaray,26/27,
Mason Greenwood,Marseille,Fenerbahçe,26/27,
Nathan Aké,Man City,Fenerbahçe,26/27,
Romelu Lukaku,Napoli,Fenerbahçe,26/27,
Leandro Trossard,Arsenal,Beşiktaş,26/27,
Dušan Vlahović,Juventus,Beşiktaş,26/27,
Fabio Miretti,Juventus,Beşiktaş,26/27,
Alexander Nübel,Bayern,Beşiktaş,26/27,
Salih Özcan,Dortmund,Beşiktaş,26/27,
Ernest Poku,Leverkusen,Beşiktaş,26/27,
Mohamed Salah,Liverpool,Trabzonspor,26/27,
```

`clubs.csv`

```csv
club,league,country
Chelsea,Premier League,İngiltere
Man City,Premier League,İngiltere
Aston Villa,Premier League,İngiltere
Liverpool,Premier League,İngiltere
Newcastle,Premier League,İngiltere
Tottenham,Premier League,İngiltere
Arsenal,Premier League,İngiltere
Real Madrid,La Liga,İspanya
Barcelona,La Liga,İspanya
Milan,Serie A,İtalya
Napoli,Serie A,İtalya
Juventus,Serie A,İtalya
RB Leipzig,Bundesliga,Almanya
Bayern,Bundesliga,Almanya
Dortmund,Bundesliga,Almanya
Leverkusen,Bundesliga,Almanya
PSG,Ligue 1,Fransa
Lille,Ligue 1,Fransa
Rennes,Ligue 1,Fransa
Marseille,Ligue 1,Fransa
Galatasaray,Süper Lig,Türkiye
Fenerbahçe,Süper Lig,Türkiye
Beşiktaş,Süper Lig,Türkiye
Trabzonspor,Süper Lig,Türkiye
```

## 10. Kaynaklar

- Veri: https://github.com/dcaribou/transfermarkt-datasets
- PageRank: Page, Brin, Motwani, Winograd (1999)
- Louvain: Blondel, Guillaume, Lambiotte, Lefebvre (2008), *Fast unfolding of communities in large networks*
- Betweenness: Freeman (1977), *A set of measures of centrality based on betweenness*
- DivRank: Mei, Guo, Radev (2010), KDD
- SimRank: Jeh, Widom (2002), KDD
- Node2Vec: Grover, Leskovec (2016), KDD
- Random Forest: Breiman (2001)
