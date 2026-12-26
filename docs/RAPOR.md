# PageRank FC — Rapor Taslağı (Grup 11, BLM4150)

> Sayılar `python run_all.py` çıktısından (gerçek veri, `seed=42`). Veri yeniden üretilirse
> bu belgedeki sayıları `outputs/*.csv` ile karşılaştırın. Her bölümün sahibi kendi bölümünü
> son hâline getirir ve sunumda anlatır.

## 1. Veri ve ağ — Muhammet

**Kaynak:** Kaggle "Football Data from Transfermarkt" (`davidcariboo/player-scores`, 2026-09-05 sürümü).

**Kapsam:** Premier League, La Liga, Serie A, Bundesliga ve Ligue 1'den 12'şer; Süper Lig, Liga Portugal ve
Eredivisie'den 8'er kulüp → **8 lig, 84 kulüp**. Seçim 2025/26 kadro değerine göre (güncel oyuncuların piyasa
değeri toplamı). Sezonlar 2021/22 – 2025/26.

**Temizleme** (`src/prepare.py`): 5 sezon dışı ve 26/27 transferleri çıkarıldı; iki ucu da 84 kulüpte olan
transferler tutuldu; tekrar ve aynı kulüp satırları silindi; **kiralık dönüşleri** (A→B'den sonra ≤400 gün içinde
bedelsiz B→A) silindi; bonservisi boş olan 11 transfer sayıda kaldı, bonservis ağırlığına girmedi; aynı adlı farklı
oyuncular numarayla ayrıldı.

### 1.1 Heterojen ağ (ana ağ) ve geniş ağ

| | Ana ağ | Geniş ağ | Önerideki tahmin |
|---|---|---|---|
| Oyuncu / kulüp / lig / ülke | 1.240 / 84 / 8 / 94 | 6.438 / 714 / 31 / 135 | kulüp: 400–800 |
| **Toplam düğüm** | 1.426 | **7.318** | 10.000–15.000 |
| **Toplam kenar** | 5.050 | **32.360** | 25.000–40.000 |
| Kulüpler arası kenar | 1.309 | **9.982** | 5.000–10.000 |

Kenar türleri: oyuncu→satan kulüp, oyuncu→alan kulüp, oyuncu→uyruğu, kulüp→lig, lig→ülke. Geniş ağ: beş sezonun
en az birinde 8 ligde oynamış kulüpler (küme düşenler dahil) ve onlarla iş yapan kulüpler; en az 5 transferi olanlar
alındı. Kulüp, kulüp kenarı ve toplam kenar önerideki aralıkta. **Toplam düğüm tahminin altında kaldı**, çünkü aynı
oyuncu birden çok transfer yapıyor. Veri setindeki bütün liglerin kulüpleri alınınca düğüm yaklaşık 12.200'e çıkıyor, ama
kulüp kenarı 15.978, toplam kenar yaklaşık 55.000 oluyor ve öneriyi aşıyor. Bu yüzden 8 ligde kaldık.

En çok oyuncu veren ülkeler (ana ağ): Fransa 132 · İspanya 118 · Hollanda 85 · Almanya 73 · İtalya 66.

### 1.2 Farklı görünümler aynı kulüpleri mi öne çıkarıyor?

Aynı 84 kulüp, hepsinde PageRank:

| İki görünüm | Spearman ρ | İlk 10'da ortak |
|---|---|---|
| Kulüp ağı sayı – kulüp ağı bonservis | 0,29 | 1 |
| Kulüp ağı sayı – heterojen ağ | 0,60 | 4 |
| Kulüp ağı sayı – geniş ağ | 0,31 | 4 |
| Kulüp ağı bonservis – heterojen ağ | 0,79 | 3 |
| Kulüp ağı bonservis – geniş ağ | −0,46 | 0 |
| Heterojen ağ – geniş ağ | −0,17 | 1 |

Cevap: hayır. Liste, ağa hangi görünümden bakıldığına bağlı.

### 1.3 Kulüp ağı

| Ölçü | Değer |
|---|---|
| Kulüp (düğüm) | 84 |
| Transfer | 1.859 (21/22: 275 · 22/23: 371 · 23/24: 392 · 24/25: 384 · 25/26: 437) |
| Yönlü kenar (farklı satan→alan çifti) | 1.309 |
| Yoğunluk (yönlü) | 0,188 |
| Bağlı parça / çap (yönsüz) | 1 / 3 |
| Ortalama derece (yönsüz) | 25,7 |
| Lig dışı transfer oranı | %66,1 |
| Bonservisli / bedelsiz / bilinmiyor | 894 / 954 / 11 · toplam 16.428 M€ |

## 2. PageRank ve Ters PageRank — Muhammet

| Sıralama | İlk 5 |
|---|---|
| PageRank (transfer sayısı) | Fenerbahçe 0,025 · Galatasaray 0,022 · Marseille 0,020 · Beşiktaş 0,020 · Nott'm Forest 0,018 |
| PageRank (bonservis) | Chelsea 0,053 · Liverpool 0,047 · Man Utd 0,047 · Bayern 0,043 · Newcastle 0,043 |
| Ters PageRank (satıcı) | Chelsea 0,033 · Juventus 0,025 · Barcelona 0,024 · PSG 0,023 · RB Leipzig 0,023 |

- **Sayı mı para mı?** İki sıralamanın ilk 10'unda yalnızca **1 ortak kulüp** var (Nott'm Forest). Sayıya göre ilk
  10'da 4 Süper Lig kulübü var. Fenerbahçe'nin puanının yaklaşık %42'si ağda az satış yapan Samsunspor, Göztepe ve
  Rizespor'dan geliyor: az çıkışı olan satıcı, puanını az kulübe böler.
- **Kadro değeriyle uyum (Spearman, n=84):** bonservis PageRank'i ρ = 0,90 (p < 0,001), Ters PageRank ρ = 0,72
  (p < 0,001), sayı PageRank'i ρ = 0,09 (p = 0,44, anlamsız).

## 3. Louvain, Betweenness ve sezonlar — Selami

- **Modülerlik:** Q = 0,237 (`seed=42`, 6 grup). 20 farklı seed: Q = 0,219 – 0,241; 14 seed'de 6, 6 seed'de 5 grup.
- **Gruplar ligler mi?** Büyük ölçüde. NMI = 0,69, ARI = 0,52.

| Grup | Kulüpler | Yorum |
|---|---|---|
| 0 | 12 Bundesliga, 6 Ligue 1, Liverpool, PSV | Almanya + Fransa |
| 1 | 8 Süper Lig, 8 Liga Portugal, PSG, Nice | Türkiye + Portekiz |
| 2 | 12 Serie A, 3 Ligue 1, Bournemouth, AZ Alkmaar | İtalya + Fransa |
| 3 | 12 La Liga, Man City, Man Utd, Tottenham, Aston Villa | İspanya + İngiltere |
| 4 | 6 Premier League, Strasbourg | İngiltere (Chelsea–Strasbourg aynı sahip) |
| 5 | 6 Eredivisie | Hollanda |

- Ligue 1 kulüpleri 4 gruba dağılıyor; tek bir Fransız grubu yok.
- **Köprüler (betweenness, ağırlıksız):** Fenerbahçe 0,028 · Galatasaray 0,027 · Benfica 0,024 · RB Leipzig 0,020 ·
  Rennes 0,020. Değerler küçük çünkü ağ çok bağlı (çap 3).

**Sezon sezon** (her sezon ayrı ağ, `season_stats.csv`):

| Sezon | Transfer | Grup | Q | En güçlü alıcı (sayı) | En büyük köprü |
|---|---|---|---|---|---|
| 21/22 | 275 | 6 | 0,40 | Rizespor | Aston Villa |
| 22/23 | 371 | 7 | 0,31 | Marseille | Chelsea |
| 23/24 | 392 | 8 | 0,32 | Fenerbahçe | Nott'm Forest |
| 24/25 | 384 | 7 | 0,31 | Beşiktaş | Roma |
| 25/26 | 437 | 8 | 0,33 | Fenerbahçe | Marseille |

Tek sezonluk ağlar seyrek olduğu için liderler değişken; ana sonuçlar beş sezonun tamamından.

## 4. DivRank, derece dağılımı ve Node2Vec — Yunus

**Derece dağılımı:** Ana ağda 84 kulübün 55'inin 20–39 ortağı var; en az Vitória Guimarães (6), en çok Galatasaray (43).
Geniş ağda dağılım eşitsiz: 714 kulübün 301'inin 10'dan az, 5'inin 100 ve üstü ortağı var (yoğunluk 0,020, çap 5,
ortalama 24,9). Resmî bir güç yasası testi yapılmadı.

DivRank (α=0,25, λ=0,9) ve adil karşılaştırma için **yönsüz** PageRank:

| İlk 10 | Farklı lig | Farklı Louvain grubu | Birbirine bağlı çift |
|---|---|---|---|
| PageRank (yönlü) | 6 | 4 | 25 |
| PageRank (yönsüz) | 6 | 5 | 35 |
| **DivRank** | **8** | **6** | **7** |

- DivRank ilk 10: Chelsea, Juventus, Galatasaray, Braga, Stuttgart, Utrecht, Paris FC, Valencia, Wolfsburg, Sevilla.
  Sekiz ligin hepsinden kulüp var. Puanın %85'i ilk altı kulüpte; 7–10. sıraların puanı çok küçük (≤ 0,009).
- **Node2Vec** (32 boyut, yürüyüş 20, 100 yürüyüş/düğüm, yönsüz, ağırlık=sayı): aynı ligdeki çiftlerin ortalama kosinüsü
  0,51, farklı liglerdekilerin 0,34; kulüplerin %79'unun en yakın komşusu kendi liginden.
- **Gephi:** `outputs/gephi/` içindeki `.gexf` dosyaları Gephi'de File → Open ile açılır (renk, boyut, konum hazır).

![Kulüp transfer ağı, Gephi](gephi_kulup_agi.png)

*Şekil: 84 kulüplük yönlü transfer ağı (1.309 kenar), Gephi. Daire boyutu PageRank (transfer sayısı). Renk lig: turuncu
Süper Lig, mor Premier League, mavi Serie A, pembe La Liga, kırmızı Bundesliga, yeşil Ligue 1, zeytin Liga Portugal,
kahverengi Eredivisie.*

## 5. SimRank ve transfer tahmini — Batuhan

**SimRank (c=0,8, yönlü kulüp ağı):** Famalicão–Vitória Guimarães 0,128 · Estoril–Vitória Guimarães 0,119 ·
AZ Alkmaar–Vitória Guimarães 0,119. Vitória Guimarães'in yalnızca 2 farklı satıcısı var; SimRank satıcı çiftlerinin
ortalamasını aldığı için az satıcılı kulüplerin skoru kolay yükseliyor. Bu yöntemin bir sınırı.

**Oyuncu–kulüp ağında SimRank** (öneride yazan): Sporting–Vitória Guimarães 0,092 · Başakşehir–Rizespor 0,091 ·
Chelsea–Strasbourg 0,089 (ortak sahiplik). İki ağın sıralamaları arasında Spearman ρ = 0,39.

**Tahmin (Random Forest, 300 ağaç):**

| | Özellik sezonları | Cevap sezonu |
|---|---|---|
| Eğitim | 21/22 – 23/24 | 24/25 |
| Test | 22/23 – 24/25 | 25/26 |
| Gelecek tahmini | 23/24 – 25/26 | 26/27 |

Bütün özellikler her satırda **sadece özellik sezonlarıyla** yeniden hesaplandı (sızıntı testi:
`tests/test_predict.py::test_no_leakage`). 3.486 çift, 11 özellik.

| Yöntem | Bütün çiftler: ROC-AUC / AP | Yalnız yeni bağlar: ROC-AUC / AP |
|---|---|---|
| **Random Forest** | **0,690 / 0,206** | 0,625 / 0,113 |
| Sadece Adamic-Adar | 0,662 / 0,166 | **0,651 / 0,118** |
| Rastgele | 0,500 / 0,103 | 0,500 / 0,070 |

- Model bütün çiftlerde basit yöntemi küçük farkla geçiyor (8 farklı seed'de ROC-AUC 0,687–0,696).
- **Yeni bağlarda** (daha önce hiç transfer yapmamış 2.587 çift) basit yöntemi **geçemiyor**. Üstünlüğü eski
  ortaklıkları tanımasından geliyor.
- Özellik önemi: Adamic-Adar 0,14 · Node2Vec 0,13 · SimRank 0,12 · betweenness toplamı 0,12 · DivRank toplamı 0,11 ·
  PageRank toplamı 0,11 · derece toplamı 0,09 · geçmiş transfer 0,07 · ortak komşu 0,06 · aynı lig 0,04 · aynı grup 0,01.
- 26/27 için en olası çiftler: Bayern–Leverkusen, Leverkusen–Werder Bremen, PSV–Utrecht (eski ortaklar).
  En olası **yeni** bağlar: Juventus–Man City, Aston Villa–Tottenham, Girona–Sevilla, Nice–Paris FC, Lazio–Sassuolo.
- **İki kulüp sorgusu:** arayüzde seçilen herhangi iki kulüp için model puanı, 3.486 çift içindeki sırası ve ipuçları
  (Node2Vec benzerliği, ortak komşu, son 3 sezondaki transfer, SimRank) görünür. Örnek: Juventus–Man City 0,57 puanla 49. sırada,
  yeni bağlar içinde birinci. Puan kalibre edilmiş bir olasılık değildir; sıralama için kullanılır.
- Sınır: veri setinde 26/27 eksik (84 kulüp arasında 42 transfer), gelecek tahmini doğrulanamadı.

## 6. Arayüz — Selami

Streamlit, 6 sayfa: Ana Sayfa (harita + Kulüp Kartı), Güç Sıralaması, Gruplar ve Köprüler, Çeşitlilik,
Benzerlik ve Tahmin, Ağın Tamamı. Sol menüden lig, sezon ve algoritma seçilir. Arayüz hesap yapmaz, yalnızca `outputs/*.csv` okur; sayfa sonuç cümleleri `src/findings.py`
ile pipeline'da üretilir. Veri katmanı (`app/core/data.py`) Streamlit'e bağımlı değil (ileride mobil/API'ye taşınabilir).

## 7. Tekrarlanabilirlik

```bash
.venv\Scripts\python -m src.prepare --download   # isteğe bağlı: ham veriden baştan
.venv\Scripts\python run_all.py                   # tüm analizler → outputs/
.venv\Scripts\python -m pytest -q                 # 40 test: örnek veri, temizleme, ağlar, sızıntı, arayüz
.venv\Scripts\streamlit run app/Ana_Sayfa.py
```

## Teslimden önce

- [x] Kesin düğüm ve kenar sayıları rapora yazıldı (ana ağ 84 / 1.309, geniş ağ 714 / 9.982)
- [x] Örnek ağın sonuçları gerçek sonuç gibi kullanılmadı (örnek veri yalnızca testlerde)
- [x] Tahmin modelinde gelecek sezon bilgisi yok (sızıntı testi)
- [ ] Herkes kendi algoritmasını tahtada anlatabiliyor (prova)
- [x] Gephi görüntüsü 4. bölüme eklendi
- [ ] Hocaya kapsam bilgisi gönderildi (84 kulüplük ana ağ + 714 kulüplük geniş ağ)
