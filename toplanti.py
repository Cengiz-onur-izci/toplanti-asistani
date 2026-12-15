"""Toplantı asistanı.

  python toplanti.py baslat --ad "hackathon-ekip"   kaydı arka planda başlatır
  python toplanti.py durum                          süren kayıt
  python toplanti.py durdur                         kaydı bitirir
  python toplanti.py isle [klasör] [--kisi N]       konuşmacı ayrımı + döküm + kare dizini -> dokum.md

Kayıtlar: kayitlar/YYYY-AA-GG-SSDD-<ad>/  (TOPLANTI_KAYITLAR ile değiştirilebilir)
Modeller: modeller/  (modelleri_indir.py indirir; TOPLANTI_MODELLER ile değiştirilebilir)
dokum.md'yi Claude okur, karelere bakar ve toplantı notunu yazar.
"""
import argparse, datetime, json, os, subprocess, sys, time

KOK = os.path.dirname(os.path.abspath(__file__))
KAYITLAR = os.environ.get("TOPLANTI_KAYITLAR", os.path.join(KOK, "kayitlar"))
AKTIF = os.path.join(KOK, "aktif.json")
MODEL = os.environ.get("TOPLANTI_MODELLER", os.path.join(KOK, "modeller"))
FFMPEG = "ffmpeg"


def baslat(ad, aralik):
    if os.path.exists(AKTIF):
        sys.exit(f"Süren kayıt var: {json.load(open(AKTIF))['klasor']} (önce durdur)")
    ad = "".join(c if c.isalnum() or c in "-_" else "-" for c in ad.strip()) or "toplanti"
    klasor = os.path.join(KAYITLAR, time.strftime("%Y-%m-%d-%H%M-") + ad)
    os.makedirs(klasor, exist_ok=True)
    py = sys.executable.replace("python.exe", "pythonw.exe")
    p = subprocess.Popen([py, os.path.join(KOK, "kaydet.py"), klasor, str(aralik)],
                         creationflags=0x00000008 | 0x00000200)  # DETACHED | NEW_GROUP
    for _ in range(30):
        if os.path.exists(os.path.join(klasor, "kayit.json")):
            break
        time.sleep(0.5)
    else:
        sys.exit("Kaydedici başlamadı; kayit.log'a bak: " + klasor)
    json.dump({"klasor": klasor, "pid": p.pid}, open(AKTIF, "w"))
    print("Kayıt başladı:", klasor)
    print(open(os.path.join(klasor, "kayit.log"), encoding="utf-8").read())


def durum():
    if not os.path.exists(AKTIF):
        print("Süren kayıt yok."); return
    k = json.load(open(AKTIF))["klasor"]
    t0 = json.load(open(os.path.join(k, "kayit.json")))["baslangic"]
    kare = len(os.listdir(os.path.join(k, "kareler")))
    print(f"Kayıt sürüyor: {k}\nSüre: {(time.time() - t0) / 60:.1f} dk · kare: {kare}")


def durdur():
    if not os.path.exists(AKTIF):
        sys.exit("Süren kayıt yok.")
    k = json.load(open(AKTIF))["klasor"]
    open(os.path.join(k, "DUR"), "w").close()
    for _ in range(60):
        if os.path.exists(os.path.join(k, "BITTI")):
            break
        time.sleep(0.5)
    else:
        sys.exit("Kaydedici 30 sn içinde durmadı; kayit.log'a bak: " + k)
    os.remove(AKTIF)
    print("Kayıt bitti:", k)
    print(open(os.path.join(k, "kayit.log"), encoding="utf-8").read())


# ---------- işleme ----------

def cuda_dll():
    import site
    for sp in site.getsitepackages() + [site.getusersitepackages()]:
        for alt in ("nvidia/cublas/bin", "nvidia/cudnn/bin", "nvidia/cuda_nvrtc/bin"):
            d = os.path.join(sp, alt)
            if os.path.isdir(d):
                os.add_dll_directory(d); os.environ["PATH"] = d + os.pathsep + os.environ["PATH"]


def ondalti(k, ad):
    """48 kHz stereo WAV -> 16 kHz mono FLAC; başarılıysa ham WAV silinir (büyük)."""
    ham, hedef = os.path.join(k, ad + ".wav"), os.path.join(k, ad + "-16k.flac")
    if not os.path.exists(hedef) and os.path.exists(ham):
        subprocess.run([FFMPEG, "-v", "error", "-y", "-i", ham, "-ac", "1", "-ar", "16000", hedef], check=True)
    if os.path.exists(hedef) and os.path.exists(ham) and os.path.getsize(hedef) > 1000:
        os.remove(ham)
    return hedef if os.path.exists(hedef) else None


WHISPER = None  # --model ile seçilir; boşsa önce turbo, yoksa small


def whisper_model():
    from faster_whisper import WhisperModel
    adlar = [WHISPER] if WHISPER else ["whisper-large-v3-turbo", "whisper-small"]
    yol = next((os.path.join(MODEL, a) for a in adlar if os.path.exists(os.path.join(MODEL, a, "model.bin"))), None)
    if not yol:
        sys.exit(f"Whisper modeli yok: {adlar} ({MODEL}). Önce: python modelleri_indir.py")
    cuda_dll()
    for tur in ("float16", "int8_float16"):  # 4 GB VRAM'e sığmazsa int8
        try:
            m = WhisperModel(yol, device="cuda", compute_type=tur)
            print(f"whisper: {os.path.basename(yol)} GPU {tur}", flush=True); return m
        except Exception as e:
            hata = e
    print(f"whisper: {os.path.basename(yol)} CPU (GPU olmadı: {hata})", flush=True)
    return WhisperModel(yol, device="cpu", compute_type="int8", cpu_threads=os.cpu_count())


def sessiz_mi(parca):
    import numpy as np
    return parca.size == 0 or float(np.sqrt((parca ** 2).mean())) < 0.003


def isle(k, kisi):
    import numpy as np, soundfile as sf
    bilgi = json.load(open(os.path.join(k, "kayit.json")))
    BAS = datetime.datetime.fromtimestamp(bilgi["baslangic"])
    saat = lambda sn: (BAS + datetime.timedelta(seconds=sn)).strftime("%H:%M:%S")
    satirlar = []  # (sn, tür, metin)
    model = whisper_model()

    # 1) Mikrofon = kaydı alan kişi
    ben = ondalti(k, "ben")
    if ben:
        ses, sr = sf.read(ben, dtype="float32")
        if not sessiz_mi(ses):
            segs, _ = model.transcribe(ses, language="tr", vad_filter=True, beam_size=5)
            for s in segs:
                if s.text.strip():
                    satirlar.append((s.start, "Ben", s.text.strip()))
            print("mikrofon döküldü", flush=True)

    # 2) Sistem sesi = diğerleri, konuşmacılara ayır
    diger = ondalti(k, "diger")
    if diger:
        import sherpa_onnx
        ses, sr = sf.read(diger, dtype="float32")
        if not sessiz_mi(ses):
            T = os.cpu_count() or 4
            kume = (sherpa_onnx.FastClusteringConfig(num_clusters=kisi) if kisi
                    else sherpa_onnx.FastClusteringConfig(threshold=0.6))
            cfg = sherpa_onnx.OfflineSpeakerDiarizationConfig(
                segmentation=sherpa_onnx.OfflineSpeakerSegmentationModelConfig(
                    pyannote=sherpa_onnx.OfflineSpeakerSegmentationPyannoteModelConfig(
                        model=os.path.join(MODEL, "sherpa-onnx-pyannote-segmentation-3-0", "model.onnx")),
                    num_threads=T),
                embedding=sherpa_onnx.SpeakerEmbeddingExtractorConfig(
                    model=os.path.join(MODEL, "emb.onnx"), num_threads=T),
                clustering=kume, min_duration_on=0.3, min_duration_off=0.5)
            d = sherpa_onnx.OfflineSpeakerDiarization(cfg)
            parcalar = d.process(ses).sort_by_start_time()
            print(f"ayrım: {len(parcalar)} parça", flush=True)
            for p in parcalar:
                if p.end - p.start < 0.6:
                    continue
                segs, _ = model.transcribe(ses[int(p.start * sr):int(p.end * sr)], language="tr", beam_size=5)
                metin = " ".join(s.text.strip() for s in segs).strip()
                if not metin:
                    continue
                # Üst üste binen parçalarda aynı cümle iki konuşmacıya düşebiliyor: yakın ve benzerse tekini tut
                import difflib
                tekrar = next((j for j in range(len(satirlar) - 1, max(-1, len(satirlar) - 4), -1)
                               if satirlar[j][1].startswith("K") and abs(satirlar[j][0] - p.start) < 4
                               and difflib.SequenceMatcher(None, satirlar[j][2].lower(), metin.lower()).ratio() > 0.75),
                              None)
                if tekrar is not None:
                    if len(metin) > len(satirlar[tekrar][2]):
                        satirlar[tekrar] = (satirlar[tekrar][0], satirlar[tekrar][1], metin)
                    continue
                satirlar.append((p.start, f"K{p.speaker}", metin))
            print("sistem sesi döküldü", flush=True)

    # 3) Kareler
    kd = os.path.join(k, "kareler")
    for f in sorted(os.listdir(kd)) if os.path.isdir(kd) else []:
        if f.startswith("kare-") and f.endswith(".jpg"):
            satirlar.append((int(f[5:10]), "KARE", f"kareler/{f}"))

    satirlar.sort(key=lambda x: (x[0], x[1] != "KARE"))
    with open(os.path.join(k, "dokum.md"), "w", encoding="utf-8") as f:
        f.write(f"# Döküm · {BAS:%d.%m.%Y %H:%M}\n\n"
                "Ben = kaydı alanın mikrofonu · K0, K1… = sistem sesindeki konuşmacılar (kimlik eşleştirilmeli)"
                " · KARE = ekran değişti\n\n")
        for sn, tur, metin in satirlar:
            f.write(f"- `{saat(sn)}` **{tur}**: {metin}\n" if tur != "KARE" else f"- `{saat(sn)}` 🖼 {metin}\n")
    konusma = sum(1 for s in satirlar if s[1] != "KARE")
    print(f"dokum.md yazıldı: {konusma} konuşma satırı, {len(satirlar) - konusma} kare\n{os.path.join(k, 'dokum.md')}")


def main():
    ap = argparse.ArgumentParser()
    alt = ap.add_subparsers(dest="komut", required=True)
    b = alt.add_parser("baslat"); b.add_argument("--ad", default="toplanti"); b.add_argument("--aralik", type=float, default=5)
    alt.add_parser("durum"); alt.add_parser("durdur")
    i = alt.add_parser("isle"); i.add_argument("klasor", nargs="?"); i.add_argument("--kisi", type=int)
    i.add_argument("--model", help="modeller/ altındaki klasör, örn. whisper-small")
    a = ap.parse_args()
    global WHISPER
    WHISPER = getattr(a, "model", None)
    if a.komut == "baslat": baslat(a.ad, a.aralik)
    elif a.komut == "durum": durum()
    elif a.komut == "durdur": durdur()
    else:
        adaylar = [os.path.join(KAYITLAR, d) for d in os.listdir(KAYITLAR)] if os.path.isdir(KAYITLAR) else []
        if not a.klasor and not adaylar:
            sys.exit("İşlenecek kayıt yok: " + KAYITLAR)
        k = a.klasor or max(adaylar, key=os.path.getmtime)
        isle(k, a.kisi)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
