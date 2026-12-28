# Çiçek Atlası

Android üzerinde fotoğrafları çevrimdışı sınıflandıran bir ders projesi. Galeriden seçilen fotoğraf cihazda işlenir. Model yalnızca karahindiba, papatya, lale, ayçiçeği ve gül arasında seçim yapar. En yüksek skor %55'in altındaysa uygulama yeni bir fotoğraf önerir. Bu eşik diğer nesneleri güvenilir biçimde ayırt etmez.

## Veri ve deney

[TF Flowers](https://www.tensorflow.org/datasets/catalog/tf_flowers) veri setindeki 3.670 görüntüden piksel düzeyinde tekrarlar ve çelişkili etiketler elendikten sonra 3.666 görüntü kaldı. Sınıf oranları korunarak 2.566 eğitim, 550 doğrulama ve 550 test örneği ayrıldı. Benzer çekimlerin farklı bölümlere düşmesi hâlâ mümkün.

ImageNet ağırlıkları sabit tutularak iki modelin sınıflandırma katmanı eğitildi. Seçim ölçütü doğrulama makro F1 skoruydu.

| Model | Doğrulama makro F1 | Test doğruluğu | Test makro F1 |
|---|---:|---:|---:|
| EfficientNetB0 | %92,57 | %92,55 | %92,44 |
| MobileNetV2 | %89,59 | %89,45 | %89,28 |

Test sonuçları Colab'da ölçüldü. Mobil uygulama Android WebView içinde JavaScript ile EfficientNetB0 ağırlıklarını çalıştırır. Görüntü 224 × 224 RGB biçimine dönüştürülür. Tarayıcı ve TensorFlow yeniden boyutlandırma işlemleri küçük sayısal farklar yaratabilir. Xiaomi 11T Pro, Android 14 cihazında üç denemede model süreleri 1285, 1297 ve 1378 ms olarak ölçüldü. Bu üç deneme test kümesinden bağımsız bir kullanım kontrolüdür.

## Çalıştırma

1. Eğitim için `Cicek_Tanima.ipynb` dosyasını Colab'da GPU ile sırayla çalıştırın. Son hücre tam deney arşivini indirir. Eğitimde TensorFlow 2.22.0 ve tensorflow-datasets 4.9.10 kullanıldı. Deney tabloları ve grafikler `sonuclar` klasöründedir.
2. Eğitimi tekrarlamadan uygulamayı üretmek için depodaki `cicek_deneyi.zip` dosyasını olduğu gibi bırakın. Bu küçük arşiv yalnızca seçilen modeli ve etiketleri içerir.
3. Windows'ta Python 3.15 ve PowerShell 7.7 ile proje kökünde aşağıdaki komutları çalıştırın.

```powershell
python mobil/aktar.py
python mobil/android.py
python mobil/kontrol.py
```

İlk komut çevrimdışı çalışan `Cicek.html` dosyasını oluşturur. İkinci komut `CicekAtlasi.apk` dosyasını üretir. Son komut paket bütünlüğünü ve imzayı kontrol eder. Aktarım kodu bu deneydeki Keras ağırlık düzenine özeldir. Her derlemede geçici bir demo anahtarı oluşturulduğundan önceki kurulumun üzerine güncelleme yapılamaz.
