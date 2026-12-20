import json
import os
import io
import math
import struct
import wave
import threading
import winsound
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, date

KLASOR = os.path.dirname(os.path.abspath(__file__))
DOSYA = os.path.join(KLASOR, "ilaclar.json")
SES_DOSYASI = os.path.join(KLASOR, "siren.wav")

VARSAYILAN = [
    {"ad": "Ayra", "adet": 15, "gunluk": 1, "zaman": "uyaninca", "hatirlatma": "11:00", "siren": "13:00", "gunler": None},
    {"ad": "Panocer", "adet": 63, "gunluk": 1, "zaman": "uyaninca", "hatirlatma": "11:00", "siren": "13:00", "gunler": None},
    {"ad": "Rabober", "adet": 28, "gunluk": 0, "zaman": "yedek", "hatirlatma": None, "siren": None, "gunler": None},
    {"ad": "Rantudil sabah", "adet": 1, "gunluk": 1, "zaman": "sabah", "hatirlatma": "11:00", "siren": "13:00", "gunler": None},
    {"ad": "Rantudil aksam", "adet": 1, "gunluk": 1, "zaman": "aksam", "hatirlatma": "16:00", "siren": "18:00", "gunler": None},
    {"ad": "Parafon", "adet": 1, "gunluk": 1, "zaman": "sabah", "hatirlatma": "11:00", "siren": "13:00", "gunler": None},
    {"ad": "Calcimax", "adet": 23, "gunluk": 1, "zaman": "yemek", "hatirlatma": None, "siren": "13:00", "gunler": None},
    {"ad": "Coledan-D3", "adet": 5, "gunluk": 1, "zaman": "yemek", "hatirlatma": None, "siren": "13:00", "gunler": [1, 4]},
]


def yukle():
    if os.path.exists(DOSYA):
        with open(DOSYA, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"ilaclar": VARSAYILAN, "alinan": {}}


def kaydet(veri):
    with open(DOSYA, "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, indent=2)


def siren_dosyasi_uret():
    # 1.2 saniyelik bir dongu: yukselir, alcalir. Basi ve sonu ayni, aralik kalmaz.
    sr = 22050
    n = int(sr * 1.2)
    veri = bytearray()
    faz = 0.0
    for i in range(n):
        d = i / n
        ucgen = 1 - abs(2 * d - 1)
        f = 650 + 750 * ucgen
        faz += 2 * math.pi * f / sr
        s = math.sin(faz) + 0.35 * math.sin(2 * faz)
        v = int(max(-1, min(1, s / 1.35)) * 30000)
        veri += struct.pack("<h", v)
    with wave.open(SES_DOSYASI, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(bytes(veri))


class Siren:
    def __init__(self):
        self.calisiyor = False
        if not os.path.exists(SES_DOSYASI):
            siren_dosyasi_uret()

    def baslat(self):
        if self.calisiyor:
            return
        self.calisiyor = True
        winsound.PlaySound(SES_DOSYASI, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_LOOP)

    def durdur(self):
        self.calisiyor = False
        winsound.PlaySound(None, winsound.SND_PURGE)


class Uygulama:
    def __init__(self):
        self.veri = yukle()
        self.siren = Siren()
        self.acik_pencere = None
        self.son_bip = None
        self.kok = tk.Tk()
        self.kok.title("Ilac Takip")
        self.kok.geometry("560x440")
        self.kok.protocol("WM_DELETE_WINDOW", self.gizle)
        self.arayuz_kur()
        self.kontrol()

    def bugun(self):
        return date.today().isoformat()

    def alindi_mi(self, ilac):
        return self.veri["alinan"].get(self.bugun(), {}).get(ilac["ad"], False)

    def gun_uygun_mu(self, ilac):
        gunler = ilac.get("gunler")
        return gunler is None or datetime.now().weekday() in gunler

    def kontrol(self):
        simdi = datetime.now().strftime("%H:%M")
        for ilac in self.veri["ilaclar"]:
            if ilac["gunluk"] == 0 or ilac["adet"] <= 0:
                continue
            if not self.gun_uygun_mu(ilac) or self.alindi_mi(ilac):
                continue
            hat = ilac.get("hatirlatma")
            if hat and simdi >= hat and simdi < (ilac.get("siren") or "23:59") and self.son_bip != (ilac["ad"], self.bugun()):
                self.son_bip = (ilac["ad"], self.bugun())
                winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
            siren_saati = ilac.get("siren")
            if siren_saati and simdi >= siren_saati:
                self.uyari_ac(ilac)
                break
        self.kok.after(5000, self.kontrol)

    def uyari_ac(self, ilac):
        if self.acik_pencere is not None:
            return
        self.siren.baslat()
        p = tk.Toplevel(self.kok)
        self.acik_pencere = p
        p.title("ILAC ZAMANI")
        p.configure(bg="#b00020")
        p.attributes("-topmost", True)
        p.attributes("-fullscreen", True)
        p.protocol("WM_DELETE_WINDOW", lambda: None)
        tk.Label(p, text="ILAC ZAMANI", font=("Arial", 48, "bold"), bg="#b00020", fg="white").pack(pady=(120, 20))
        tk.Label(p, text=ilac["ad"], font=("Arial", 40, "bold"), bg="#b00020", fg="white").pack(pady=10)
        tk.Label(p, text="Icmeden bu ekran kapanmaz", font=("Arial", 20), bg="#b00020", fg="white").pack(pady=10)
        tk.Button(p, text="ALDIM, KAPAT", font=("Arial", 32, "bold"), bg="white", fg="#b00020",
                  command=lambda: self.aldim(ilac, p)).pack(pady=60)
        p.focus_force()
        self.one_al(p)

    def one_al(self, p):
        # Pencere acik kaldigi surece surekli en one getir, baska pencere ustune cikamasin
        if self.acik_pencere is p:
            try:
                p.lift()
                p.attributes("-topmost", True)
                p.after(2000, lambda: self.one_al(p))
            except tk.TclError:
                pass

    def aldim(self, ilac, pencere):
        self.siren.durdur()
        ilac["adet"] = max(0, ilac["adet"] - ilac["gunluk"])
        self.veri["alinan"].setdefault(self.bugun(), {})[ilac["ad"]] = True
        kaydet(self.veri)
        self.acik_pencere = None
        pencere.destroy()
        self.liste_yenile()

    def arayuz_kur(self):
        self.agac = ttk.Treeview(self.kok, columns=("ad", "adet", "gunluk", "zaman"), show="headings", height=12)
        self.agac.heading("ad", text="Ilac")
        self.agac.heading("adet", text="Kalan adet")
        self.agac.heading("gunluk", text="Gunluk")
        self.agac.heading("zaman", text="Zaman")
        self.agac.pack(fill="both", expand=True, padx=10, pady=10)
        alt = tk.Frame(self.kok)
        alt.pack(pady=5)
        tk.Button(alt, text="Simdi aldim", command=self.elle_aldim).pack(side="left", padx=5)
        tk.Button(alt, text="Ilac ekle", command=self.ilac_ekle).pack(side="left", padx=5)
        tk.Button(alt, text="Sil", command=self.ilac_sil).pack(side="left", padx=5)
        tk.Button(alt, text="Gizle", command=self.gizle).pack(side="left", padx=5)
        self.liste_yenile()

    def liste_yenile(self):
        for satir in self.agac.get_children():
            self.agac.delete(satir)
        for i in self.veri["ilaclar"]:
            self.agac.insert("", "end", iid=i["ad"], values=(i["ad"], i["adet"], i["gunluk"], i["zaman"]))

    def elle_aldim(self):
        secili = self.agac.selection()
        if not secili:
            messagebox.showinfo("Ilac", "Once listeden bir ilac sec")
            return
        for ilac in self.veri["ilaclar"]:
            if ilac["ad"] == secili[0]:
                ilac["adet"] = max(0, ilac["adet"] - ilac["gunluk"])
                self.veri["alinan"].setdefault(self.bugun(), {})[ilac["ad"]] = True
        kaydet(self.veri)
        self.liste_yenile()

    def ilac_ekle(self):
        p = tk.Toplevel(self.kok)
        p.title("Ilac ekle")
        p.geometry("320x360")
        alanlar = {}
        for etiket in ("Ad", "Adet", "Gunluk adet", "Hatirlatma saati", "Siren saati"):
            tk.Label(p, text=etiket).pack()
            e = tk.Entry(p)
            e.pack()
            alanlar[etiket] = e

        def kaydet_tikla():
            try:
                yeni = {
                    "ad": alanlar["Ad"].get().strip(),
                    "adet": int(alanlar["Adet"].get()),
                    "gunluk": int(alanlar["Gunluk adet"].get() or 1),
                    "zaman": "saat",
                    "hatirlatma": alanlar["Hatirlatma saati"].get().strip() or None,
                    "siren": alanlar["Siren saati"].get().strip() or None,
                    "gunler": None,
                }
            except ValueError:
                messagebox.showerror("Hata", "Adet sayi olmali")
                return
            if not yeni["ad"]:
                messagebox.showerror("Hata", "Ilac adi bos olamaz")
                return
            self.veri["ilaclar"].append(yeni)
            kaydet(self.veri)
            self.liste_yenile()
            p.destroy()

        tk.Button(p, text="Kaydet", command=kaydet_tikla).pack(pady=10)

    def ilac_sil(self):
        secili = self.agac.selection()
        if not secili:
            messagebox.showinfo("Ilac", "Once listeden bir ilac sec")
            return
        if messagebox.askyesno("Sil", f"{secili[0]} silinsin mi?"):
            self.veri["ilaclar"] = [i for i in self.veri["ilaclar"] if i["ad"] != secili[0]]
            kaydet(self.veri)
            self.liste_yenile()

    def gizle(self):
        self.kok.withdraw()

    def goster(self, *_):
        self.kok.deiconify()
        self.kok.lift()

    def kapat(self, *_):
        self.siren.durdur()
        self.kok.destroy()

    def tepsi_kur(self):
        try:
            import pystray
            from PIL import Image, ImageDraw
        except ImportError:
            return
        resim = Image.new("RGB", (64, 64), "white")
        ImageDraw.Draw(resim).ellipse((8, 8, 56, 56), fill="red")
        menu = pystray.Menu(
            pystray.MenuItem("Ac", lambda *_: self.kok.after(0, self.goster), default=True),
            pystray.MenuItem("Kapat", lambda *_: self.kok.after(0, self.kapat)),
        )
        self.simge = pystray.Icon("ilac", resim, "Ilac Takip", menu)
        threading.Thread(target=self.simge.run, daemon=True).start()

    def calistir(self):
        self.tepsi_kur()
        self.kok.mainloop()


if __name__ == "__main__":
    Uygulama().calistir()
