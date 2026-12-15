# Toplantı Asistanı

Görüntülü toplantıları (Meet, Zoom, Teams, Discord…) kendi bilgisayarında kaydedip **konuşmacı ayrımlı Türkçe döküm** çıkaran bir araç ve bu dökümden toplantı notunu yazdıran bir [Claude Code](https://claude.com/claude-code) skill'i.

Her şey yerelde çalışır: ses ve ekran bilgisayarından dışarı çıkmaz, döküm için bulut servisi kullanılmaz.

## Ne yapar

1. **Kaydeder:** sistem sesi (karşı taraf, WASAPI loopback), mikrofon (sen) ve ekran değiştikçe ekran görüntüsü (slaytlar, paylaşılan ekran).
2. **İşler:** konuşmacıları ayırır ([sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx)), Whisper ile döker ([faster-whisper](https://github.com/SYSTRAN/faster-whisper), NVIDIA GPU varsa GPU'da) ve `dokum.md` üretir:

   ```
   - `14:03:12` **Ben**: Demoyu cumaya yetiştirebiliriz.
   - `14:03:18` **K0**: Tamam, ben arayüzü alırım.
   - `14:03:25` 🖼 kareler/kare-00193.jpg
   ```

3. **Not yazar (Claude Code):** dökümü ve gerekli ekran görüntülerini okuyup Katılanlar · Özet · Kararlar · Görevler · Açık sorular bölümleriyle not çıkarır.

## Gereksinimler

- **Windows 10/11** (sistem sesi kaydı WASAPI'ye bağlı; macOS/Linux desteklenmiyor)
- **Python 3.10+**
- **ffmpeg** PATH'te: `winget install Gyan.FFmpeg`
- Disk: modeller için ~2,1 GB (`--kucuk` ile ~0,5 GB)
- İsteğe bağlı: NVIDIA GPU (yoksa CPU'da çalışır, daha yavaş)
- Not yazdırma için [Claude Code](https://claude.com/claude-code) (kayıt ve döküm onsuz da çalışır)

## Kurulum

```powershell
git clone https://github.com/Cengiz-onur-izci/toplanti-asistani.git
cd toplanti-asistani
python kur.py          # NVIDIA GPU varsa: python kur.py --gpu
```

`kur.py` paketleri kurar, modelleri `modeller/` klasörüne indirir ve skill'i `~/.claude/skills/toplanti/` altına, bu klasörün yoluyla kopyalar. Repoyu başka yere taşırsan `python kur.py --yalniz-skill` çalıştır.

## Kullanım

**Claude Code ile:** toplantıdan önce "toplantıyı kaydet" de, bitince "toplantı bitti, notları çıkar".

**Elle:**

```powershell
python toplanti.py baslat --ad "proje-toplantisi"
python toplanti.py durum
python toplanti.py durdur
python toplanti.py isle --kisi 3     # --kisi: karşı taraftaki konuşmacı sayısı (biliniyorsa)
```

Kayıtlar `kayitlar/YYYY-AA-GG-SSDD-<ad>/` altına gider. Ortam değişkenleri: `TOPLANTI_KAYITLAR` (kayıt klasörü), `TOPLANTI_MODELLER` (model klasörü).

## İpuçları

- **Kulaklık tak**, kayıttan önce. Kulaklıksız mikrofon karşı tarafı da duyar; kayıt sırasında ses çıkışı değişirse loopback eski cihazda kalır.
- Konuşmacı sayısını (`--kisi`) vermek ayrımı belirgin biçimde iyileştirir.
- Whisper turbo kısa parçalarda bazen bir cümleyi tekrarlar; dökümü okurken bunu göz önünde tut.

## Hukuki not

Toplantıyı kaydetmeden önce **katılımcılara haber ver ve onay al** (Türkiye'de KVKK; başka ülkelerde yerel mevzuat). Bu aracın kullanımından kullanıcı sorumludur.

## Lisans ve modeller

Kod: [MIT](LICENSE). İndirilen modellerin kendi lisansları geçerlidir:

| Model | Kaynak | Lisans |
|---|---|---|
| Whisper large-v3-turbo / small (CTranslate2) | [mobiuslabsgmbh](https://huggingface.co/mobiuslabsgmbh/faster-whisper-large-v3-turbo), [Systran](https://huggingface.co/Systran/faster-whisper-small) | MIT |
| pyannote segmentation 3.0 (ONNX) | [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx/releases/tag/speaker-segmentation-models) | MIT |
| 3D-Speaker ERes2Net base (ONNX) | [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx/releases/tag/speaker-recongition-models) | Apache-2.0 |
