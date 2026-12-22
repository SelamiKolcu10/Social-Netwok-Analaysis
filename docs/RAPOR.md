# PageRank FC — Rapor Taslağı (Grup 11, BLM4150)

> Sayılar `python run_all.py` çıktısından (gerçek veri, `seed=42`). Veri yeniden üretilirse
> bu belgedeki sayıları `outputs/*.csv` ile karşılaştırın. Her bölümün sahibi kendi bölümünü
> son hâline getirir ve sunumda anlatır.

## 1. Veri ve ağ — Muhammet

**Kaynak:** Kaggle "Football Data from Transfermarkt" (`davidcariboo/player-scores`, 2026-09-05 sürümü).

**Kapsam:** Premier League, La Liga, Serie A, Bundesliga, Ligue 1, Süper Lig. Her ligden 2025/26 kadro değeri
(güncel oyuncuların piyasa değeri toplamı) en yüksek 8 kulüp → **48 kulüp**. Sezonlar 2021/22 – 2025/26.

**Temizleme** (`src/prepare.py`): 5 sezon dışı ve 26/27 transferleri çıkarıldı; iki ucu da 48 kulüpte olan
transferler tutuldu; tekrar ve aynı kulüp satırları silindi; **kiralık dönüşleri** (A→B'den sonra ≤400 gün içinde
bedelsiz B→A) silindi; bonservisi boş olan 5 transfer sayıda kaldı, bonservis ağırlığına girmedi.

| Ölçü | Değer |
|---|---|
| Kulüp (düğüm) | 48 |
| Transfer | 817 (21/22: 124 · 22/23: 142 · 23/24: 166 · 24/25: 183 · 25/26: 202) |
| Yönlü kenar (farklı satan→alan çifti) | 542 |
| Yoğunluk (yönlü) | 0,240 |
| Bağlı parça / çap (yönsüz) | 1 / 3 |
| Ortalama derece (yönsüz) | 18,0 |
| Lig dışı transfer oranı | %67,8 |
| Bonservisli / bedelsiz / bilinmiyor | 397 / 415 / 5 · toplam 9.115 M€ |

**Kapsam kararı:** Ağ seyrek çıkmadı (tek parça, yoğunluk 0,24), bu yüzden lig başına 8 kulüpte kalındı.
Öneride yazan 400–800 kulüp yerine 48 kulüp: "ağ okunabilir olsun diye kapsamı daralttık" (hocanın onayı alınmalı).

## 2. PageRank ve Ters PageRank — Muhammet

| Sıralama | İlk 5 |
|---|---|
| PageRank (transfer sayısı) | Fenerbahçe 0,043 · Galatasaray 0,037 · Rizespor 0,035 · Beşiktaş 0,033 · Marseille 0,033 |
| PageRank (bonservis) | Bayern 0,074 · Chelsea 0,063 · Liverpool 0,060 · Man Utd 0,059 · PSG 0,043 |
| Ters PageRank (satıcı) | Chelsea 0,064 · PSG 0,038 · RB Leipzig 0,036 · Barcelona 0,036 · Man City 0,035 |

- **Sayı mı para mı?** İki sıralamanın ilk 10'unda yalnızca **1 ortak kulüp** var. Sayıya göre ilk 10'da 6 Süper Lig
  kulübü var: Türk kulüpleri büyük kulüplerden çok sayıda (çoğu bedelsiz/ucuz) oyuncu alıyor. Bonservis ağırlığı
  ise pahalı alıcıları (Bayern, Chelsea, Liverpool) öne çıkarıyor.
- **Kadro değeriyle uyum (Spearman, n=48):** bonservis PageRank'i ρ = 0,78 (p < 0,001), Ters PageRank ρ = 0,72
  (p < 0,001), sayı PageRank'i ρ = −0,14 (p = 0,33, anlamsız).

## 3. Louvain ve Betweenness — Selami

- **Modülerlik:** Q = 0,231 (`seed=42`, 5 grup). 20 farklı seed: Q = 0,220 – 0,233; 18 seed'de 5, 2 seed'de 4 grup.
  Gruplaşma zayıf-orta düzeyde: transferlerin %68'i lig dışı.
- **Gruplar ligler mi?** Kısmen. NMI = 0,59, ARI = 0,43.

| Grup | Kulüpler | Yorum |
|---|---|---|
| 0 | Arsenal, Bournemouth, Chelsea, Liverpool, Newcastle, Leverkusen, Lyon, Monaco, Strasbourg, Real Madrid, Real Sociedad | Premier League + Fransa (Chelsea–Strasbourg aynı sahip) — **lig ötesi grup** |
| 1 | 8 Süper Lig kulübü + Man Utd, Napoli | Süper Lig |
| 2 | 7 Bundesliga kulübü + PSG, Rennes | Bundesliga + Fransa |
| 3 | 6 La Liga kulübü + Man City, Tottenham, Como | La Liga |
| 4 | 6 Serie A kulübü + Lens, Lille, Marseille | Serie A + Fransa koridoru |

- Ligue 1 ve Premier League kulüpleri 3'er gruba dağılıyor: Fransız kulüpleri tek bir grup değil, Almanya, İtalya ve
  İngiltere'ye giden ayrı koridorlar oluşturuyor.
- **Köprüler (betweenness, ağırlıksız):** Rennes 0,056 · Galatasaray 0,055 · Fenerbahçe 0,047 · Chelsea 0,029 · PSG 0,029.
  Değerler küçük çünkü ağ çok bağlı (çap 3); yine de Türk kulüpleri Süper Lig grubunu diğer liglere bağlıyor.

## 4. DivRank, istatistikler ve Node2Vec — Yunus

DivRank (α=0,25, λ=0,9) ve adil karşılaştırma için **yönsüz** PageRank:

| İlk 10 | Farklı lig | Farklı Louvain grubu | Birbirine bağlı çift |
|---|---|---|---|
| PageRank (yönlü) | 4 | 4 | 30 |
| PageRank (yönsüz) | 5 | 5 | 33 |
| **DivRank** | **6** | 5 | **12** |

- DivRank ilk 8: Chelsea, Galatasaray, PSG, Marseille, Stuttgart, Como, Real Betis, Liverpool. Puan birkaç
  "bölge liderinde" toplanıyor (Chelsea 0,32), komşuları geriliyor.
- Yönsüz PageRank ilk 10'unda 45 olası çiftten 33'ü birbirine transfer yapmış; DivRank'te 12. Gerçek veride DivRank
  hem bağlı çift sayısını azalttı hem de lig sayısını 5'ten 6'ya çıkardı (örnek veride lig sayısı artmamıştı).
- **Node2Vec** (32 boyut, yürüyüş 20, 100 yürüyüş/düğüm, yönsüz, ağırlık=sayı) vektörleri tahmin modelinde kosinüs
  benzerliği olarak kullanıldı; arayüzde PCA ile 2 boyutlu harita gösteriliyor.

## 5. SimRank ve transfer tahmini — Batuhan

**SimRank (c=0,8, yönlü kulüp ağı):** Dortmund–Freiburg 0,17 · Göztepe–Rizespor 0,16 · Athletic Club–Real Sociedad 0,15 ·
Rizespor–Samsunspor 0,14. Aynı ligin benzer büyüklükteki kulüpleri, benzer kulüplerden oyuncu aldıkları için benzer çıkıyor.

**Oyuncu–kulüp ağında SimRank** (öneriyle uyum): skorlar daha küçük (en yüksek Chelsea–Strasbourg 0,13, ortak sahiplik).
İki ağın çift sıralamaları arasında Spearman ρ = 0,35: ana sonuç kulüp ağından verildi.

**Tahmin (Random Forest, 300 ağaç):**

| | Özellik sezonları | Cevap sezonu |
|---|---|---|
| Eğitim | 21/22 – 23/24 | 24/25 |
| Test | 22/23 – 24/25 | 25/26 |
| Gelecek tahmini | 23/24 – 25/26 | 26/27 |

PageRank, SimRank ve Node2Vec her satırda **sadece özellik sezonlarıyla** yeniden hesaplandı (sızıntı testi:
`tests/test_predict.py::test_no_leakage`). 1.128 çift; test sezonunda transfer yapan çift oranı %14,1.

| Yöntem | ROC-AUC | Average Precision |
|---|---|---|
| **Random Forest** | **0,688** | **0,251** |
| Sadece Adamic-Adar | 0,661 | 0,220 |
| Rastgele | 0,500 | 0,141 |

- Model basit yöntemi küçük ama tutarlı bir farkla geçiyor; AP pozitif oranının yaklaşık 1,8 katı.
- Özellik önemi: Adamic-Adar 0,22 · Node2Vec kosinüs 0,22 · PageRank toplamı 0,20 · SimRank 0,19 · ortak komşu 0,08 ·
  geçmiş transfer 0,06 · aynı lig 0,03.
- 26/27 için en olası çiftler: Lyon–Rennes, Inter–Roma, Atalanta–Roma, Lens–Marseille, Inter–Lens.
- Sınır: veri setinde 26/27 transferleri eksik (48 kulüp arasında yalnızca 20), bu yüzden gelecek tahmini doğrulanamadı.

## 6. Arayüz — Selami

Streamlit, 5 sayfa: Ana Sayfa (harita + Kulüp Kartı), Güç Sıralaması, Gruplar ve Köprüler, Çeşitlilik,
Benzerlik ve Tahmin. Arayüz hesap yapmaz, yalnızca `outputs/*.csv` okur; sayfa sonuç cümleleri `src/findings.py`
ile pipeline'da üretilir. Veri katmanı (`app/core/data.py`) Streamlit'e bağımlı değil (ileride mobil/API'ye taşınabilir).

## 7. Tekrarlanabilirlik

```bash
.venv\Scripts\python -m src.prepare --download   # isteğe bağlı: ham veriden baştan
.venv\Scripts\python run_all.py                   # tüm analizler → outputs/
.venv\Scripts\python -m pytest -q                 # 20 test: örnek veri sayıları, temizleme, sızıntı, arayüz
.venv\Scripts\streamlit run app/Ana_Sayfa.py
```

## Teslimden önce

- [x] Kesin düğüm ve kenar sayıları rapora yazıldı (48 / 542 / 817 transfer)
- [x] Örnek ağın sonuçları gerçek sonuç gibi kullanılmadı (örnek veri yalnızca testlerde)
- [x] Tahmin modelinde gelecek sezon bilgisi yok (sızıntı testi)
- [ ] Herkes kendi algoritmasını tahtada anlatabiliyor (prova)
- [ ] Hocadan kapsam değişikliği onayı (48 kulüp)
