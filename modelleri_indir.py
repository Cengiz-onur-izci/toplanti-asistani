"""Modelleri indirir (bir kez).

  python modelleri_indir.py            turbo + small + konuşmacı ayrımı (~2,1 GB)
  python modelleri_indir.py --kucuk    yalnız small + konuşmacı ayrımı (~0,5 GB)

Hedef: modeller/ (TOPLANTI_MODELLER ile değiştirilebilir). Var olan model atlanır.
"""
import argparse, os, sys, tarfile, urllib.request

KOK = os.path.dirname(os.path.abspath(__file__))
MODEL = os.environ.get("TOPLANTI_MODELLER", os.path.join(KOK, "modeller"))
SHERPA = "https://github.com/k2-fsa/sherpa-onnx/releases/download"
SEG = f"{SHERPA}/speaker-segmentation-models/sherpa-onnx-pyannote-segmentation-3-0.tar.bz2"
EMB = f"{SHERPA}/speaker-recongition-models/3dspeaker_speech_eres2net_base_sv_zh-cn_3dspeaker_16k.onnx"


def indir(url, hedef):
    gecici = hedef + ".part"
    print("indiriliyor:", url, flush=True)
    urllib.request.urlretrieve(url, gecici)
    os.replace(gecici, hedef)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kucuk", action="store_true", help="large-v3-turbo'yu indirme")
    a = ap.parse_args()
    os.makedirs(MODEL, exist_ok=True)

    seg = os.path.join(MODEL, "sherpa-onnx-pyannote-segmentation-3-0")
    if not os.path.exists(os.path.join(seg, "model.onnx")):
        arsiv = os.path.join(MODEL, "seg.tar.bz2")
        indir(SEG, arsiv)
        with tarfile.open(arsiv) as t:
            t.extractall(MODEL, filter="data")
        os.remove(arsiv)

    emb = os.path.join(MODEL, "emb.onnx")
    if not os.path.exists(emb):
        indir(EMB, emb)

    from faster_whisper.utils import download_model
    for ad in (["small"] if a.kucuk else ["large-v3-turbo", "small"]):
        hedef = os.path.join(MODEL, "whisper-" + ad)
        if os.path.exists(os.path.join(hedef, "model.bin")):
            continue
        print("indiriliyor: whisper", ad, flush=True)
        download_model(ad, output_dir=hedef)

    print("Modeller hazır:", MODEL)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
