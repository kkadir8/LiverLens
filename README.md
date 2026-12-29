# LiverLens

**Rutin sağlık taraması değerlerinden bir kişinin alkol kullanıp kullanmadığı tahmin edilebilir mi?**
Veri Madenciliği (FET445) final projesi · Rota: ikili sınıflandırma

| Üye | Öğrenci no | Yol |
|---|---|---|
| Ahmet Buğra Arslan | 23040301015 | EDA; L1 seçimi; lojistik regresyon, Naive Bayes, Extra Trees, HistGradientBoosting; alt grup ve hata analizi |
| Abdulkadir Gedik | 23040301069 | Veri hazırlığı; karşılıklı bilgi (MI) seçimi; karar ağacı, k-NN, rastgele orman, HistGradientBoosting; ekip karşılaştırması |

**Sunum videosu:** https://youtu.be/FIU8CCEoiPc · **Rapor:** `rapor/` · **Slaytlar ve MP4:** `sunum/`

## Sonuç
En iyi model HistGradientBoosting (tüm öznitelikler): ÇD ROC-AUC **0,821 ± 0,002**, test ROC-AUC **0,824**, F1 (Y) **0,742**, doğruluk **0,741**. Yalnız cinsiyet, yaş ve sigara 0,778 verir; laboratuvar değerleri buna yaklaşık 0,04 ekler. Model alkol kullanan kadınların yalnızca %40'ını yakalar, bu yüzden tarama aracı olarak tek başına kullanılmamalıdır.

## Kurulum ve çalıştırma
Python 3.13 ile, depo kök klasöründe:

```
python -m venv .venv
.venv\Scripts\activate            # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python src/download_data.py       # data/ içindeki zip dosyasını açar (yoksa Kaggle'dan indirir)
python src/run_all.py             # tüm not defterlerini sırayla çalıştırır
```

`download_data.py` çalışmazsa veriyi [Kaggle sayfasından](https://www.kaggle.com/datasets/sooyoungher/smoking-drinking-dataset) indirip `data/smoking_driking_dataset_Ver01.csv` olarak kaydedin.

16 çekirdekli, 32 GB bellekli bir dizüstünde modelleme defterleri (`_2`) 10–15'er dakika, diğerleri birkaç dakika veya daha az sürer.

## Çalıştırma sırası (`notebooks/`)
1. `AhmetBugraArslan_..._1`: veri sözlüğü ve EDA
2. `AbdulkadirGedik_..._1`: ortak veri hazırlığı ve sızıntı denetimi
3. `AhmetBugraArslan_..._2`: L1 yolu ve modeller
4. `AbdulkadirGedik_..._2`: MI yolu ve modeller
5. `AbdulkadirGedik_..._3`: ekip karşılaştırması ve öznitelik önemi
6. `AhmetBugraArslan_..._3`: değişken grupları, alt gruplar, hatalar

Yalnızca bir üyenin defterleri varsa (ALMS ZIP'i) `run_all.py` onları çalıştırır, diğer üyenin sonuçlarını `results/` klasöründen okur. Altı defterin tamamı [GitHub deposundadır](https://github.com/kkadir8/LiverLens).

## Klasörler
- `src/liverlens.py`: ortak veri, bölme, pipeline ve değerlendirme kodu (tohum 42)
- `results/`: tablolar ve veri sözlüğü · `figures/`: grafikler · `data/`: veri seti (zip) · `rapor/`: proje raporu · `sunum/`: slaytlar ve video

## Veri ve lisans
Soo.Y, "Smoking and Drinking Dataset with body signal," Kaggle, 2023. [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Depodaki zip, özgün CSV dosyasının değiştirilmemiş kopyasıdır ve aynı lisansa tabidir. Kaynak: Güney Kore Ulusal Sağlık Sigortası Hizmeti (NHIS).
