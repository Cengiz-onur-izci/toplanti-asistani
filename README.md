# Toplantı Asistanı

**Türkçe** · [English](#english)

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

---

<a id="english"></a>

# Meeting Assistant (English)

A tool that records video meetings (Meet, Zoom, Teams, Discord…) on your own computer and produces a **speaker-separated transcript**, plus a [Claude Code](https://claude.com/claude-code) skill that turns the transcript into meeting notes.

Everything runs locally: audio and screen never leave your machine, and no cloud service is used for transcription.

> The command names, folder names and the skill's instructions are in Turkish, and transcription is set to Turkish (`language="tr"` in `toplanti.py`). To transcribe another language, change that parameter (or remove it for auto-detection).

## What it does

1. **Records:** system audio (the other participants, via WASAPI loopback), your microphone, and a screenshot whenever the screen changes (slides, shared screens).
2. **Processes:** separates speakers ([sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx)), transcribes with Whisper ([faster-whisper](https://github.com/SYSTRAN/faster-whisper), on an NVIDIA GPU if available) and writes `dokum.md` ("transcript"). Lines are labelled `Ben` (you, from the microphone), `K0`, `K1`… (other speakers) and `🖼` (screenshot).
3. **Writes notes (Claude Code):** reads the transcript and the relevant screenshots, then writes a note with attendees, summary, decisions, action items and open questions.

## Requirements

- **Windows 10/11** (system audio capture relies on WASAPI; macOS/Linux are not supported)
- **Python 3.10+**
- **ffmpeg** on PATH: `winget install Gyan.FFmpeg`
- Disk: ~2.1 GB for models (~0.5 GB with `--kucuk`)
- Optional: NVIDIA GPU (falls back to CPU, slower)
- [Claude Code](https://claude.com/claude-code) for note writing (recording and transcription work without it)

## Installation

```powershell
git clone https://github.com/Cengiz-onur-izci/toplanti-asistani.git
cd toplanti-asistani
python kur.py          # with an NVIDIA GPU: python kur.py --gpu
```

`kur.py` ("install") installs the Python packages, downloads the models into `modeller/` and copies the skill to `~/.claude/skills/toplanti/` with this folder's path filled in. Options: `--kucuk` ("small": skip the large Whisper model), `--gpu` (CUDA libraries), `--yalniz-skill` ("skill only": reinstall just the skill, e.g. after moving the folder).

## Usage

**With Claude Code:** before the meeting say "record the meeting" (or type `/toplanti`); afterwards, "the meeting is over, write the notes".

**Manually:**

```powershell
python toplanti.py baslat --ad "project-meeting"   # start
python toplanti.py durum                           # status
python toplanti.py durdur                          # stop
python toplanti.py isle --kisi 3                   # process; --kisi = number of other speakers, if known
```

Recordings go to `kayitlar/YYYY-MM-DD-HHMM-<name>/`. Environment variables: `TOPLANTI_KAYITLAR` (recordings folder), `TOPLANTI_MODELLER` (models folder).

## Tips

- **Plug in headphones** before recording. Without them the microphone also picks up the other side; if the output device changes mid-recording, loopback stays on the old device.
- Passing the number of speakers (`--kisi`) noticeably improves separation.
- Whisper turbo sometimes repeats a sentence in short segments; keep that in mind when reading the transcript.

## Legal note

**Tell participants and get their consent** before recording (GDPR, KVKK or your local law). You are responsible for how you use this tool.

## License and models

Code: [MIT](LICENSE). Downloaded models keep their own licenses: Whisper (MIT), pyannote segmentation 3.0 ONNX (MIT), 3D-Speaker ERes2Net base ONNX (Apache-2.0). Sources are listed in the table above.
