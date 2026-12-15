"""Toplantı kaydedici (arka planda çalışır; toplanti.py başlatır).

Klasöre üç şey yazar:
  diger.wav   sistem sesi (WASAPI loopback): karşı taraf
  ben.wav     varsayılan mikrofon: kaydı alan kişi
  kareler/    ekran görüntüsü, ARALIK saniyede bir, yalnız ekran değiştiyse
Klasörde DUR dosyası oluşunca durur ve BITTI yazar.
Loopback sessizlikte veri göndermez; boşluklar duvar saatine göre sıfırla doldurulur,
böylece iki ses dosyasının ve karelerin zaman çizgisi aynı kalır.
"""
import json, os, sys, threading, time, wave

import numpy as np
import pyaudiowpatch as pa
from PIL import ImageGrab

klasor = sys.argv[1]
aralik = float(sys.argv[2]) if len(sys.argv) > 2 else 5.0
DUR = os.path.join(klasor, "DUR")
os.makedirs(os.path.join(klasor, "kareler"), exist_ok=True)
log = open(os.path.join(klasor, "kayit.log"), "a", encoding="utf-8")


def yaz(m):
    log.write(time.strftime("%H:%M:%S ") + m + "\n"); log.flush()


class Iz:
    """Bir giriş akışını WAV'a yazar, eksik süreyi sessizlikle doldurur."""

    def __init__(self, ad, cihaz, t0):
        self.oran = int(cihaz["defaultSampleRate"])
        self.kanal = max(1, min(2, int(cihaz["maxInputChannels"])))
        self.t0 = t0
        self.yazilan = 0
        self.kilit = threading.Lock()
        self.w = wave.open(os.path.join(klasor, ad), "wb")
        self.w.setnchannels(self.kanal); self.w.setsampwidth(2); self.w.setframerate(self.oran)
        self.cihaz = cihaz

    def doldur(self, gelecek=0):
        beklenen = int((time.time() - self.t0) * self.oran) - gelecek
        eksik = beklenen - self.yazilan
        if eksik > self.oran // 5:  # 200 ms'den büyük boşluk
            self.w.writeframes(b"\x00" * (eksik * self.kanal * 2)); self.yazilan += eksik

    def cb(self, veri, n, zaman, durum):
        with self.kilit:
            self.doldur(n)
            self.w.writeframes(veri); self.yazilan += n
        return (None, pa.paContinue)

    def ac(self, a):
        self.s = a.open(format=pa.paInt16, channels=self.kanal, rate=self.oran, input=True,
                        input_device_index=self.cihaz["index"], frames_per_buffer=2048,
                        stream_callback=self.cb)
        self.s.start_stream()

    def kapat(self):
        self.s.stop_stream(); self.s.close()
        with self.kilit:
            self.doldur(); self.w.close()


def ekran_dongusu(t0, dur_olay):
    onceki = None
    while not dur_olay.is_set():
        try:
            g = ImageGrab.grab()
            kucuk = np.asarray(g.convert("L").resize((160, 90)), dtype=np.int16)
            if onceki is None or np.abs(kucuk - onceki).mean() > 3.0:
                sn = int(time.time() - t0)
                if g.width > 1600:
                    g = g.resize((1600, int(g.height * 1600 / g.width)))
                g.convert("RGB").save(os.path.join(klasor, "kareler", f"kare-{sn:05d}.jpg"), quality=80)
                onceki = kucuk
        except Exception as e:  # kilit ekranı vb.
            yaz(f"ekran hatası: {e}")
        dur_olay.wait(aralik)


a = pa.PyAudio()
t0 = time.time()
izler = []
for ad, bul in (("diger.wav", a.get_default_wasapi_loopback),
                ("ben.wav", a.get_default_input_device_info)):
    try:
        c = bul(); iz = Iz(ad, c, t0); iz.ac(a); izler.append(iz)
        yaz(f"{ad}: {c['name']} {iz.oran} Hz {iz.kanal} kanal")
    except Exception as e:
        yaz(f"{ad} açılamadı: {e}")

json.dump({"baslangic": t0, "pid": os.getpid(), "aralik": aralik},
          open(os.path.join(klasor, "kayit.json"), "w"))
dur_olay = threading.Event()
th = threading.Thread(target=ekran_dongusu, args=(t0, dur_olay), daemon=True); th.start()
yaz("kayıt başladı")
while not os.path.exists(DUR):
    time.sleep(0.5)
dur_olay.set(); th.join(timeout=10)
for iz in izler:
    iz.kapat()
a.terminate()
os.remove(DUR)
yaz(f"kayıt bitti, süre {time.time() - t0:.0f} sn")
open(os.path.join(klasor, "BITTI"), "w").close()
