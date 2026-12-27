# Sunum konuşma metni

Sakin bir tempoda yaklaşık 6–7 dakika sürer (sınır 10). Aynı metin slaytların not bölümünde de var.

## 1. Kan tahlili, alkol kullanımını ele verir mi?
**Ahmet**

Merhaba, biz LiverLens ekibiyiz. Ben Ahmet Buğra Arslan, ekip arkadaşım Abdulkadir Gedik. Projemizde şunu sorduk: Rutin bir sağlık taramasındaki ölçümlerden, kişinin alkol kullanıp kullanmadığı tahmin edilebilir mi? Bu soru önemli, çünkü alkol kullanımı genelde kişinin kendi beyanıyla öğreniliyor ve bu beyan eksik olabiliyor.

## 2. Kısa yanıt: evet, ama sınırlı ölçüde
**Ahmet**

Önce kısa yanıtı verelim. En iyi modelimiz test kümesinde 0,824 ROC-AUC ve 0,742 F1 elde etti. Önerimizde koyduğumuz hedefler 0,75 ve 0,70 idi, ikisini de geçtik. Ama önemli bir uyarımız var: Model, alkol kullanan kadınların yalnızca yüzde 40'ını yakalıyor. Bu yüzden tek başına karar aracı olarak kullanılamaz. Sunumun geri kalanında bu üç sayıya nasıl ulaştığımızı anlatacağız.

## 3. Yaklaşık 1 milyon tarama kaydı, dengeli sınıflar
**Ahmet**

Verimiz Kaggle'dan, kaynağı Güney Kore Ulusal Sağlık Sigortası Hizmeti. Tekrarları çıkarınca 991 bin 320 kişi ve 23 öznitelik kalıyor: yaş, boy, kilo, tansiyon, kan değerleri, karaciğer enzimleri ve sigara durumu. Sınıflar neredeyse tam yarı yarıya, bu yüzden dengeleme gerekmedi. Boş hücre yok gibi görünüyor ama gizli eksikler bulduk: Bel çevresinde 999, görmede 9,9 değerleri ölçüm değil, kod. Bunları eksik değer olarak ele aldık.

## 4. Yaş ve cinsiyet tek başına çok şey söylüyor
**Ahmet**

Keşifsel analizde en çarpıcı bulgu bu grafik. Erkeklerde alkol kullanımı 25-50 yaş arasında yüzde 70'in üzerinde. Kadınlarda ise yaşla birlikte hızla düşüyor ve 65 yaşından sonra yüzde 10'un altına iniyor. Bir de HDL var: Tüm veride hedefle ilişkisi yok gibi, ama kadınları ve erkekleri ayrı incelediğinizde ilişki ortaya çıkıyor. Bu bizi iki soruya götürdü: Laboratuvar değerleri bu basit bilgilerin üzerine ne katıyor? Ve öznitelikleri tek tek mi, birlikte mi değerlendirmeliyiz? Şimdi yöntemi Abdulkadir anlatacak.

## 5. Test kümesi en başta ayrıldı, bir kez kullanıldı
**Abdulkadir**

Teşekkürler Ahmet. Adil bir karşılaştırma için önce veriyi böldük: yüzde 80 eğitim, yüzde 20 test. Test kümesine en sona kadar dokunmadık. Ortak hazırlığımız şöyle: Kodlu değerleri temizledik, çarpık enzim değerlerine logaritma uyguladık, ölçekleme ve kodlama yaptık. Bunların hepsi scikit-learn Pipeline içinde, yani her katta yalnızca eğitim verisinden öğreniliyor ve sızıntı olmuyor. Modelleri eğitim kümesinden alınan 100 bin kişilik örneklemde, aynı beş katla karşılaştırdık. Son modelleri ise 793 bin kişinin tamamıyla eğittik.

## 6. İki farklı öznitelik seçim yolu denedik
**Abdulkadir**

Her üye farklı bir seçim yöntemi kullandı. Ahmet, L1 cezalı lojistik regresyonla öznitelikleri birlikte değerlendirdi ve 31 öznitelikten 20'sini tuttu. Ben ise karşılıklı bilgiyle öznitelikleri tek tek puanladım. Benim yöntemim HDL'yi 26. sıraya koydu, Ahmet'inki ise 5. sıraya. Çünkü HDL'nin bilgisi ancak cinsiyetle birlikte ortaya çıkıyor. Bu yüzden benim yolumda aynı başarı için 28 öznitelik gerekti. Tek tek bakan filtrelerin zayıf yanını kendi verimizde görmüş olduk.

## 7. Başarıyı seçim yolu değil, model belirledi
**Abdulkadir**

Sonuçlara gelelim. Çubuklar 0,5'ten, yani rastgele tahminden başlıyor. En iyi model 0,821 ile HistGradientBoosting. Rastgele orman ve Extra Trees hemen arkasında. İlginç olan şu: Basit lojistik regresyon yalnızca 0,007 geride, yani ilişkinin çoğu doğrusal. Naive Bayes ise belirgin biçimde geride kaldı. En iyi modelde öznitelik kümeleri arasındaki fark ise en çok 0,0002, yani pratikte yok. Bu modelde 20 öznitelik, 31 öznitelik kadar iyi çalışıyor. Diğer modellerde de fark 0,003'ü geçmiyor. Test sonucumuz 0,824 ve çapraz doğrulamayla uyumlu.

## 8. Laboratuvar değerleri 0,04 puan ekliyor
**Abdulkadir**

Peki laboratuvar gerçekten işe yarıyor mu? Yalnızca cinsiyet, yaş ve sigara ile 0,778 alıyoruz. Yalnızca kan, idrar ve tansiyon değerleriyle 0,767. İkisini birleştirince 0,820'ye çıkıyoruz. Yani laboratuvar değerleri yaklaşık 0,04 puan ekliyor; anlamlı ama başarının büyük kısmı demografiden geliyor. Model en çok yaşa ve gamma-GTP adlı karaciğer enzimine bakıyor. Ardından sigara, ALT, cinsiyet ve HDL geliyor. Bunlar ilişki, nedensellik değil. Sınırlılıkları Ahmet anlatacak.

## 9. Model, alkol kullanan kadınların çoğunu kaçırıyor
**Ahmet**

Bu, projemizin en önemli uyarısı. ROC-AUC kadınlarda ve erkeklerde aynı, 0,78. Ama tek bir 0,5 eşiği kullandığımızda model, alkol kullanan erkeklerin yüzde 88'ini, kadınların ise yalnızca yüzde 40'ını yakalıyor. 50-64 yaş arası kadınlarda bu oran yüzde 11'e düşüyor. Genç erkeklerde ise tersi oluyor ve model neredeyse herkese kullanıyor diyor. Yani model kısmen kişiyi değil, grubun ortalamasını tahmin ediyor. Genel doğruluğa baksaydık bunu göremezdik.

## 10. Yardımcı bir olasılık bilgisi, karar aracı değil
**Abdulkadir**

Toparlayalım. Rutin sağlık taraması değerleri alkol kullanımını şansın çok üzerinde ayırt ediyor, ama yaklaşık her dört kişiden biri yanlış sınıflanıyor. Verimiz kişi beyanına dayanıyor, miktar bilgisi içermiyor ve tek bir ülkeden geliyor. Bir sonraki adımda cinsiyete özel eşikler denemek ve alkol miktarını ölçen bir veriyle riskli kullanımı tahmin etmek isteriz. Kodlarımızın tamamı GitHub depomuzda. Dinlediğiniz için teşekkür ederiz.
