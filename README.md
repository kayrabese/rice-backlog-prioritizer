# RICE Backlog Prioritizer

CSV formatındaki ürün backlog listesini RICE metodolojisine göre puanlayıp, belirlenen sprint kapasitesine göre önceliklendiren küçük bir Python aracı.

Ürün geliştirme süreçlerinde hangi özelliğin mevcut sprinte alınacağına sezgisel değil, veri odaklı karar verebilmek için hazırlandı. Harici bir paket gerektirmez, yalnızca Python standart kütüphaneleriyle çalışır.

## Nasıl Çalışır?

Her özellik için RICE skoru şu formülle hesaplanır:

```text
RICE = (Reach * Impact * Confidence) / Effort
```

- **Reach:** Belirli bir dönemde özellikten etkilenecek tahmini kullanıcı sayısı
- **Impact:** Kullanıcı veya iş hedefi üzerindeki etki katsayısı (0.25 ile 3 arası)
- **Confidence:** Tahminlere duyulan güven oranı (0 ile 1 arası)
- **Effort:** Geliştirme için gereken tahmini adam-saat

Script, tüm maddeleri RICE skoruna göre büyükten küçüğe sıralar. Verilen sprint kapasitesini aşmayacak şekilde en yüksek değerli işleri mevcut sprinte alır, kalanları bir sonraki sprinte erteler ve sonucu `sprint_plan.md` dosyasına yazar.

## Dosya Yapısı

```text
rice-backlog-prioritizer/
├── data/
│   └── features.csv      # Örnek backlog verisi
├── prioritizer.py        # Hesaplama, sıralama ve raporlama scripti
└── README.md
```

## Kullanım

Python 3.10 ve üzeri yeterlidir. Kurulum gerektirmez.

```bash
# Varsayılan ayarlarla çalıştır (data/features.csv, 40 saat kapasite)
python prioritizer.py

# Farklı kapasite veya dosya yolu ile çalıştır
python prioritizer.py --input data/features.csv --capacity 60 --output sprint_plan.md
```

## Örnek Çıktı

`data/features.csv` dosyası 40 saatlik sprint kapasitesiyle çalıştırıldığında:

```text
=== SPRINT PLANI (38/40 saat) ===
1. [F-06] Mobil Odeme Hatasi Duzeltmesi | Efor: 14s | RICE: 154.29
2. [F-01] Tek Tikla Google ile Giris | Efor: 16s | RICE: 135.00
3. [F-05] CSV Disa Aktarma (Raporlama) | Efor: 8s | RICE: 74.38

Rapor olusturuldu: sprint_plan.md
```

## Kendi Verini Kullanma

`data/features.csv` dosyasını aynı sütun başlıklarını koruyarak kendi backlog listenle değiştirebilirsin:

```csv
id,feature,category,reach,impact,confidence,effort_hours
F-01,Ornek Ozellik,Core,500,2,0.8,10
```

Not: `effort_hours` değeri 0'dan büyük olmalıdır.
