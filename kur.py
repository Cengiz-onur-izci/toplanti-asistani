"""Kurulum: Python paketleri + modeller + Claude Code skill'i.

  python kur.py              hepsi
  python kur.py --kucuk      büyük Whisper modelini indirme (zayıf makine / az disk)
  python kur.py --gpu        NVIDIA GPU için CUDA kütüphanelerini de kur
  python kur.py --yalniz-skill   yalnız skill'i (yeniden) kopyala
"""
import argparse, os, platform, shutil, subprocess, sys

KOK = os.path.dirname(os.path.abspath(__file__))


def pip(dosya):
    subprocess.run([sys.executable, "-m", "pip", "install", "-r", os.path.join(KOK, dosya)], check=True)


def skill_kur():
    hedef = os.path.join(os.path.expanduser("~"), ".claude", "skills", "toplanti")
    os.makedirs(hedef, exist_ok=True)
    metin = open(os.path.join(KOK, "skill", "SKILL.md"), encoding="utf-8").read()
    metin = metin.replace("{{ARAC}}", KOK.replace("\\", "/"))
    with open(os.path.join(hedef, "SKILL.md"), "w", encoding="utf-8") as f:
        f.write(metin)
    print("Skill kuruldu:", hedef)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kucuk", action="store_true")
    ap.add_argument("--gpu", action="store_true")
    ap.add_argument("--yalniz-skill", action="store_true")
    a = ap.parse_args()

    if platform.system() != "Windows":
        sys.exit("Bu araç yalnız Windows'ta çalışır (sistem sesi WASAPI loopback ile kaydediliyor).")
    if sys.version_info < (3, 10):
        sys.exit("Python 3.10 ya da üstü gerekli.")

    if not a.yalniz_skill:
        if not shutil.which("ffmpeg"):
            print("UYARI: ffmpeg bulunamadı. Kur: winget install Gyan.FFmpeg (sonra terminali yeniden aç)")
        pip("requirements.txt")
        if a.gpu:
            pip("requirements-gpu.txt")
        komut = [sys.executable, os.path.join(KOK, "modelleri_indir.py")] + (["--kucuk"] if a.kucuk else [])
        subprocess.run(komut, check=True)

    skill_kur()
    print("\nHazır. Claude Code'da \"toplantıyı kaydet\" de ya da /toplanti yaz.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
