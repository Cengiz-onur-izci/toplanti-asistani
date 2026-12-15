---
name: toplanti
description: Kullanıcının girdiği toplantıyı (Meet, Zoom, Teams, Discord, herhangi bir görüntülü görüşme) ses ve görüntü olarak kaydedip konuşmacı ayrımlı döküm ve konuya göre not çıkarır. "toplantıya katıl", "toplantıyı dinle", "not al", "toplantıyı kaydet", "toplantı bitti, notları çıkar" denince ya da /toplanti ile kullan.
---

# Toplantı not alma

Araç: `{{ARAC}}/toplanti.py` (kaydedici `kaydet.py`).
Kullanıcı toplantıya kendi bilgisayarından katılır; araç aynı bilgisayarda şunları kaydeder:

- `diger.wav`: sistem sesi (WASAPI loopback), yani karşı taraf
- `ben.wav`: varsayılan mikrofon, yani kullanıcı
- `kareler/`: birincil ekranın görüntüsü 5 sn'de bir, yalnız ekran değiştiğinde (slayt, paylaşılan ekran, kamera görüntüleri)

Kayıtlar `{{ARAC}}/kayitlar/YYYY-AA-GG-SSDD-<ad>/` altına yazılır (`TOPLANTI_KAYITLAR` ortam değişkeniyle değiştirilebilir).

## 1. Başlat

Konuyu ve kimlerin katılacağını öğren (bilinmiyorsa bir kez sor, yoksa sonra doldur). Sonra:

```
python "{{ARAC}}/toplanti.py" baslat --ad "<kisa-ad>"
```

Çıktıdaki `kayit.log` iki satırını kontrol et: `diger.wav` doğru çıkış cihazında (kulaklık), `ben.wav` mikrofonda olmalı. Biri "açılamadı" diyorsa kullanıcıya söyle.

Kullanıcıya kısa hatırlat: katılımcılara kayıt alındığını söylemesi gerekir (KVKK / yerel mevzuat). Kulaklık yoksa mikrofon karşı tarafı da duyar, döküm çift satır olabilir.

Toplantı sürerken bekleme döngüsü kurma. İstenirse `toplanti.py durum` ile süre ve kare sayısına bak.

## 2. Durdur

Kullanıcı "bitti" deyince:

```
python "{{ARAC}}/toplanti.py" durdur
```

## 3. İşle (arka planda çalıştır, uzun sürebilir)

```
python "{{ARAC}}/toplanti.py" isle [klasör] [--kisi N]
```

- `--kisi N`: sistem sesindeki konuşmacı sayısı (kullanıcı hariç). Biliniyorsa ver; ayrım çok daha iyi olur.
- Whisper `large-v3-turbo` (yoksa `small`) önce NVIDIA GPU'yu (float16, sığmazsa int8) dener, olmazsa CPU'ya geçer. `--model whisper-small` ile küçük model seçilir.
- Turbo bazen kısa parçada aynı cümleyi tekrarlar ("… de olur. … de olur."); notu yazarken bunu hata say.
- Ham 48 kHz WAV'lar 16 kHz FLAC'a çevrilir ve WAV'lar silinir (1 saat ≈ 1,6 GB yer tasarrufu).
- Çıktı `dokum.md`: zamanlı satırlar `Ben`, `K0`, `K1`… ve `🖼 kareler/...`.

## 4. Notu yaz

1. `dokum.md`'yi baştan sona oku.
2. Kareleri seç ve aç: dökümde slayt ya da ekran paylaşımı geçen yerler ve kare sıçramaları. Hepsini açma; gerekenleri aç. İçerikteki metni (slayt başlığı, kod, tablo) nota aktar.
3. K0/K1… etiketlerini isimle eşleştir: konuşmadaki hitaplara ("Ayşe, sen…"), karelerdeki konuşan kutusuna ve kullanıcının söylediğine bak. Emin değilsen `K1 (muhtemelen Ayşe)` diye yaz.
4. Notu nereye yazacağını kullanıcıya sor (bir not klasörü ya da Obsidian vault'u varsa oraya; yoksa kayıt klasörüne `not.md`). Ad: `Toplantı GG.AA - <konu>.md`.
   Bölümler: Katılanlar · Özet (3–6 madde) · Kararlar · Görevler (`- [ ] kim: ne, tarih`) · Açık sorular · Konu konu ayrıntı (önemli yerlerde `` `SS:DD` `` zaman damgası) · Ekran görüntülerinden notlar.
   Dökümden alıntı ya da çıkarım ayrımı net olsun; döküm hatalı olabilir, anlamı belirsiz yerlere `(dökümde belirsiz)` yaz. Uydurma.
5. Kullanıcıya: notun yolu + 3–5 satır özet + görevler. Ses/kare dosyalarını silme; yalnız yerini söyle.

## Bilinen sorunlar

- Kayıt sırasında varsayılan ses çıkışı değişirse (kulaklık takıp çıkarmak) loopback eski cihazda kalır. Başlamadan önce kulaklığı tak.
- Model yoksa: `python "{{ARAC}}/modelleri_indir.py"`.
- `ffmpeg` PATH'te olmalı (`winget install Gyan.FFmpeg`).
