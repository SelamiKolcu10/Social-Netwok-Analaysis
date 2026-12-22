# Sunum metni ve hoca onayı

## Hocaya gönderilecek kapsam mesajı (kopyala-yapıştır)

> Hocam merhaba, BLM4150 Grup 11 (PageRank FC) olarak öneride 400–800 kulüp ve Portekiz/Hollanda ligleri
> yazmıştık. Ağın okunabilir ve yorumlanabilir olması için kapsamı 6 ligin (Premier League, La Liga, Serie A,
> Bundesliga, Ligue 1, Süper Lig) kadro değeri en yüksek 8'er kulübüne, toplam 48 kulübe daralttık.
> 2021/22–2025/26 arasında bu kulüpler arasında 817 transfer var; ağ tek parça ve yoğunluğu 0,24, yani
> algoritmalar için yeterli. Bu kapsam değişikliği için onayınızı rica ederiz. Saygılarımızla.

## Prova metni (her kişi ~2 dk, sıra bölüm 8)

**1. Muhammet — problem, veri, PageRank**
- "Kulüpler arası transferleri bir ağ olarak inceledik: düğüm kulüp, ok satan→alan."
- Veri: Transfermarkt, 48 kulüp, 817 transfer, 5 sezon. Kiralık dönüşlerini sildik, yoksa kiralıklar iki kez sayılırdı.
- PageRank: önemli kulüplerden oyuncu alan kulüp önemlidir. Sayıya göre Fenerbahçe, bonservise göre Bayern önde.
- Mesaj: bonservis PageRank'i kadro değeriyle uyuşuyor (ρ=0,78), transfer sayısı uyuşmuyor (ρ=−0,14).
- Olası soru: "Neden Türk kulüpleri önde?" → Büyük kulüplerden çok sayıda bedelsiz/ucuz oyuncu alıyorlar.

**2. Selami — Louvain ve köprüler**
- Louvain modülerliği artıracak şekilde kulüpleri gruplar: 5 grup, Q=0,23 (20 seed'de 0,22–0,23, kararlı).
- Gruplar liglerle kısmen aynı (NMI=0,59). Fransız kulüpleri Almanya, İtalya ve İngiltere koridorlarına dağılıyor.
- Betweenness: en büyük köprü Rennes, sonra Galatasaray ve Fenerbahçe.
- Olası soru: "Q neden düşük?" → Transferlerin %68'i lig dışı; ağ çok bağlı (çap 3).

**3. Yunus — DivRank ve Node2Vec**
- DivRank'te puan o an güçlü komşuya akar; her bölgede bir lider kalır.
- İlk 10'da bağlı çift: yönsüz PageRank 33, DivRank 12; lig sayısı 5 → 6.
- Adil karşılaştırma: DivRank yönsüz ağda çalıştığı için PageRank'i de yönsüz ağda hesapladık.
- Node2Vec: rastgele yürüyüşlerde birlikte geçen kulüpler yakın vektör alır; haritada ligler kümeleniyor.

**4. Batuhan — SimRank ve tahmin**
- SimRank: benzer kulüplerden oyuncu alan kulüpler benzerdir. Dortmund–Freiburg en benzer.
- Tahmin: 21–24 ile eğit, 24/25'i bil; 22–25 ile 25/26'yı test et. Özellikler her seferinde sadece geçmiş sezonlardan hesaplandı.
- Random Forest ROC-AUC 0,688 / AP 0,251; sadece Adamic-Adar 0,661 / 0,220; rastgele AP 0,141.
- Olası soru: "Sızıntı var mı?" → Yok, testle kontrol ediliyor (`test_no_leakage`).

**5. Selami — canlı demo**
- `streamlit run app/Ana_Sayfa.py` → sol menüden Galatasaray seç → Kulüp Kartı (dört algoritmadaki sırası, benzer kulüpler, olası transferler).
- Yedek: internet/bilgisayar sorununa karşı her sayfanın ekran görüntüsü alınmış olsun.

## Prova kontrol listesi
- [ ] Herkes kendi bölümünü süre tutarak bir kez anlattı
- [ ] Herkes bir başkasının algoritmasını da anlatabiliyor (Selami→Yunus, Yunus→Batuhan, Batuhan→Muhammet, Muhammet→Selami)
- [ ] Demo bilgisayarında `python run_all.py` ve arayüz çalıştı
