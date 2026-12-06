import json
import socket
import struct
import threading
import time
import tkinter as tk
from tkinter import messagebox, ttk

try:
    import winsound
    HAS_WINSOUND = True
except ImportError:
    HAS_WINSOUND = False


# Sürüm listesi (26.3 dahil; protokol numarası arama sonuçlarında doğrulanamayan 26.x / ara sürümlerde None bırakıldı)
SURUMLER = {
    "26.3 (Wilderness Bound)": None,
    "26.2 (Chaos Cubed)": None,
    "26.1.2": None,
    "26.1.1": None,
    "26.1 (Tiny Takeover)": None,
    "1.21.11": 774,
    "1.21.10": 773,
    "1.21.9": 773,
    "1.21.8": None,
    "1.21.7": None,
    "1.21.6": 771,
    "1.21.5": None,
    "1.21.4": 769,
    "1.21.3": 768,
    "1.21.1": 767,
    "1.21": 767,
    "1.20.6": 766,
    "1.20.5": 766,
    "1.20.4": 765,
    "1.20.2": 764,
    "1.20.1": 763,
    "1.20": 763,
    "1.19.4": 762,
    "1.19.3": 761,
    "1.19.2": 760,
    "1.19.1": 760,
    "1.19": 759,
    "1.18.2": 758,
    "1.18.1": 757,
    "1.18": 757,
    "1.17.1": 756,
    "1.16.5": 754,
    "1.13.1": 401,
    "1.12.2": 340,
    "1.12.1": 338,
    "1.9.3": 109,
    "1.9.2": 108,
    "1.9.1": 108,
    "1.9": 107,
}


def varint_yaz(deger):
    cikti = bytearray()
    while True:
        temp = deger & 0x7F
        deger >>= 7
        if deger != 0:
            cikti.append(temp | 0x80)
        else:
            cikti.append(temp)
            break
    return bytes(cikti)


def varint_oku(sock):
    sayi = 0
    kaydirma = 0
    while True:
        veri = sock.recv(1)
        if not veri:
            raise ConnectionError("Bağlantı erken kapandı.")
        byte = veri[0]
        sayi |= (byte & 0x7F) << kaydirma
        if not (byte & 0x80):
            return sayi
        kaydirma += 7


def mc_sunucu_kontrol(ip, port, protokol_no=774, timeout=3.0):
    try:
        with socket.create_connection((ip, int(port)), timeout=timeout) as sock:
            sock.settimeout(timeout)

            host_bytes = ip.encode("utf-8")
            handshake_icerik = (
                varint_yaz(0x00)
                + varint_yaz(int(protokol_no))
                + varint_yaz(len(host_bytes))
                + host_bytes
                + struct.pack(">H", int(port))
                + varint_yaz(1)
            )
            handshake_paketi = varint_yaz(len(handshake_icerik)) + handshake_icerik
            sock.sendall(handshake_paketi)

            status_istegi = varint_yaz(1) + varint_yaz(0x00)
            sock.sendall(status_istegi)

            _paket_uzunlugu = varint_oku(sock)
            paket_id = varint_oku(sock)
            if paket_id != 0x00:
                return False, None

            json_uzunluk = varint_oku(sock)
            json_veri = bytearray()
            while len(json_veri) < json_uzunluk:
                parca = sock.recv(json_uzunluk - len(json_veri))
                if not parca:
                    break
                json_veri.extend(parca)

            bilgi = json.loads(json_veri.decode("utf-8", errors="replace"))
            surum_adi = bilgi.get("version", {}).get("name", "Bilinmiyor")
            surum_protokol = bilgi.get("version", {}).get("protocol", "?")
            oyuncu_aktif = bilgi.get("players", {}).get("online", 0)
            oyuncu_max = bilgi.get("players", {}).get("max", 0)

            motd_raw = bilgi.get("description", "")
            if isinstance(motd_raw, dict):
                motd = motd_raw.get("text", "")
            else:
                motd = str(motd_raw)

            return True, {
                "version": surum_adi,
                "protocol": surum_protokol,
                "players": f"{oyuncu_aktif}/{oyuncu_max}",
                "motd": motd.strip(),
            }
    except Exception:
        return False, None


class MinecraftTakipApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Minecraft Sunucu Takipçisi (26.3 Dahil)")
        self.root.geometry("560x520")
        self.root.resizable(False, False)
        self.root.configure(bg="#1e1e2e")

        self.izleme_aktif = False
        self.olustur_arayuz()

    def olustur_arayuz(self):
        stil = ttk.Style()
        stil.theme_use("clam")

        baslik = tk.Label(
            self.root,
            text="MINECRAFT SUNUCU TAKİPÇİSİ",
            font=("Segoe UI", 14, "bold"),
            bg="#1e1e2e",
            fg="#cdd6f4",
        )
        baslik.pack(pady=(14, 10))

        form_frame = tk.Frame(self.root, bg="#2a2a3c", padx=15, pady=14)
        form_frame.pack(padx=20, fill="x")

        # IP / Domain
        tk.Label(form_frame, text="Sunucu IP / Domain:", bg="#2a2a3c", fg="#cdd6f4", font=("Segoe UI", 10)).grid(
            row=0, column=0, sticky="w", pady=5
        )
        self.ip_entry = tk.Entry(
            form_frame, font=("Segoe UI", 10), width=34, bg="#181825", fg="#ffffff", insertbackground="white"
        )
        self.ip_entry.insert(0, "127.0.0.1")
        self.ip_entry.grid(row=0, column=1, pady=5, padx=(10, 0), sticky="w")

        # Port
        tk.Label(form_frame, text="Sunucu Portu:", bg="#2a2a3c", fg="#cdd6f4", font=("Segoe UI", 10)).grid(
            row=1, column=0, sticky="w", pady=5
        )
        self.port_entry = tk.Entry(
            form_frame, font=("Segoe UI", 10), width=12, bg="#181825", fg="#ffffff", insertbackground="white"
        )
        self.port_entry.insert(0, "25565")
        self.port_entry.grid(row=1, column=1, pady=5, padx=(10, 0), sticky="w")

        # Sürüm Seçimi
        tk.Label(form_frame, text="Hedef Sürüm:", bg="#2a2a3c", fg="#cdd6f4", font=("Segoe UI", 10)).grid(
            row=2, column=0, sticky="w", pady=5
        )
        self.surum_combo = ttk.Combobox(
            form_frame, values=list(SURUMLER.keys()), state="readonly", width=31, font=("Segoe UI", 10)
        )
        self.surum_combo.set("26.3 (Wilderness Bound)")
        self.surum_combo.grid(row=2, column=1, pady=5, padx=(10, 0), sticky="w")

        # Özel Protokol No (İsteğe bağlı elle girme)
        tk.Label(form_frame, text="Özel Protokol No:", bg="#2a2a3c", fg="#cdd6f4", font=("Segoe UI", 10)).grid(
            row=3, column=0, sticky="w", pady=5
        )
        self.proto_entry = tk.Entry(
            form_frame, font=("Segoe UI", 10), width=12, bg="#181825", fg="#ffffff", insertbackground="white"
        )
        self.proto_entry.insert(0, "774")
        self.proto_entry.grid(row=3, column=1, pady=5, padx=(10, 0), sticky="w")

        # Kontrol Aralığı
        tk.Label(form_frame, text="Kontrol Aralığı (sn):", bg="#2a2a3c", fg="#cdd6f4", font=("Segoe UI", 10)).grid(
            row=4, column=0, sticky="w", pady=5
        )
        self.aralik_entry = tk.Entry(
            form_frame, font=("Segoe UI", 10), width=12, bg="#181825", fg="#ffffff", insertbackground="white"
        )
        self.aralik_entry.insert(0, "5")
        self.aralik_entry.grid(row=4, column=1, pady=5, padx=(10, 0), sticky="w")

        # Sesli Uyarı
        self.ses_var = tk.BooleanVar(value=True)
        self.ses_check = tk.Checkbutton(
            form_frame,
            text="Sunucu açıldığında sesli uyarı çal",
            variable=self.ses_var,
            bg="#2a2a3c",
            fg="#cdd6f4",
            selectcolor="#181825",
            activebackground="#2a2a3c",
            activeforeground="#cdd6f4",
            font=("Segoe UI", 9),
        )
        self.ses_check.grid(row=5, column=0, columnspan=2, sticky="w", pady=(8, 0))

        # Butonlar
        btn_frame = tk.Frame(self.root, bg="#1e1e2e")
        btn_frame.pack(pady=12)

        self.baslat_btn = tk.Button(
            btn_frame,
            text="Takibi Başlat",
            command=self.takibi_baslat,
            bg="#a6e3a1",
            fg="#11111b",
            font=("Segoe UI", 10, "bold"),
            width=16,
            relief="flat",
            cursor="hand2",
        )
        self.baslat_btn.pack(side="left", padx=8)

        self.durdur_btn = tk.Button(
            btn_frame,
            text="Durdur",
            command=self.takibi_durdur,
            bg="#f38ba8",
            fg="#11111b",
            font=("Segoe UI", 10, "bold"),
            width=16,
            relief="flat",
            state="disabled",
            cursor="hand2",
        )
        self.durdur_btn.pack(side="left", padx=8)

        # Durum Çubuğu
        self.durum_label = tk.Label(
            self.root,
            text="Durum: Beklemede",
            font=("Segoe UI", 10, "bold"),
            bg="#313244",
            fg="#f9e2af",
            pady=6,
        )
        self.durum_label.pack(padx=20, fill="x")

        # Log Alanı
        self.log_text = tk.Text(
            self.root,
            height=9,
            bg="#181825",
            fg="#cdd6f4",
            font=("Consolas", 9),
            state="disabled",
            relief="flat",
            padx=8,
            pady=8,
        )
        self.log_text.pack(padx=20, pady=(10, 15), fill="both", expand=True)

    def log_ekle(self, mesaj):
        saat = time.strftime("%H:%M:%S")
        self.log_text.configure(state="normal")
        self.log_text.insert("end", f"[{saat}] {mesaj}\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    def uyari_cal(self):
        if not self.ses_var.get():
            return
        if HAS_WINSOUND:
            for _ in range(5):
                winsound.Beep(1046, 300)
                time.sleep(0.1)
        else:
            self.root.bell()

    def takibi_baslat(self):
        ip = self.ip_entry.get().strip()
        if not ip:
            messagebox.showerror("Hata", "Lütfen bir IP veya domain girin.")
            return

        try:
            port = int(self.port_entry.get().strip())
            if not (1 <= port <= 65535):
                raise ValueError
        except ValueError:
            messagebox.showerror("Hata", "Port 1 ile 65535 arasında bir sayı olmalı.")
            return

        try:
            aralik = float(self.aralik_entry.get().strip())
            if aralik < 0.5:
                raise ValueError
        except ValueError:
            messagebox.showerror("Hata", "Kontrol aralığı en az 0.5 saniye olmalı.")
            return

        secili_surum = self.surum_combo.get()
        liste_proto = SURUMLER.get(secili_surum)
        ozel_proto_metin = self.proto_entry.get().strip()

        if ozel_proto_metin:
            try:
                proto = int(ozel_proto_metin)
            except ValueError:
                messagebox.showerror("Hata", "Özel Protokol No tam sayı olmalı.")
                return
        elif liste_proto is not None:
            proto = liste_proto
        else:
            messagebox.showinfo(
                "Protokol Numarası Gerekli",
                f"{secili_surum} için kayıtlı protokol numarası yok. Lütfen 'Özel Protokol No' kutusuna bir tam sayı girin.",
            )
            return

        self.izleme_aktif = True
        self.baslat_btn.configure(state="disabled")
        self.durdur_btn.configure(state="normal")
        self.durum_label.configure(text=f"Durum: {ip}:{port} izleniyor...", bg="#313244", fg="#89b4fa")
        self.log_ekle(f"İzleme başlatıldı -> {ip}:{port} | Sürüm: {secili_surum} | Protokol: {proto}")

        t = threading.Thread(
            target=self.izleme_dongusu,
            args=(ip, port, proto, secili_surum, aralik),
            daemon=True,
        )
        t.start()

    def takibi_durdur(self):
        self.izleme_aktif = False
        self.baslat_btn.configure(state="normal")
        self.durdur_btn.configure(state="disabled")
        self.durum_label.configure(text="Durum: Durduruldu", bg="#313244", fg="#f38ba8")
        self.log_ekle("İzleme durduruldu.")

    def izleme_dongusu(self, ip, port, proto, secili_surum, aralik):
        while self.izleme_aktif:
            acik, detay = mc_sunucu_kontrol(ip, port, protokol_no=proto)
            if not self.izleme_aktif:
                break

            if acik and detay:
                self.root.after(0, self.sunucu_acildi_aksiyonu, ip, port, proto, secili_surum, detay)
                break
            else:
                self.root.after(0, self.log_ekle, f"Kapalı ({ip}:{port}) - {aralik} sn sonra tekrar denenecek.")
                adim = 0.2
                gecen = 0.0
                while gecen < aralik and self.izleme_aktif:
                    time.sleep(adim)
                    gecen += adim

    def sunucu_acildi_aksiyonu(self, ip, port, proto, secili_surum, detay):
        self.izleme_aktif = False
        self.baslat_btn.configure(state="normal")
        self.durdur_btn.configure(state="disabled")
        self.durum_label.configure(
            text=f"SUNUCU AÇILDI! ({detay['version']} - {detay['players']})",
            bg="#a6e3a1",
            fg="#11111b",
        )

        self.log_ekle("========================================")
        self.log_ekle(f"SUNUCU AKTİF! Adres: {ip}:{port}")
        self.log_ekle(f"Sunucu Sürümü: {detay['version']} (Protokol: {detay['protocol']})")
        self.log_ekle(f"Oyuncular: {detay['players']}")
        if detay["motd"]:
            self.log_ekle(f"MOTD: {detay['motd']}")

        uyari_mesaji = (
            f"{ip}:{port} sunucusu açıldı!\n"
            f"Sürüm: {detay['version']} (Protokol: {detay['protocol']})\n"
            f"Oyuncular: {detay['players']}"
        )
        if str(detay["protocol"]) != str(proto):
            self.log_ekle(f"DİKKAT: Gönderilen protokol ({proto}) ile sunucu protokolü ({detay['protocol']}) farklı!")
            uyari_mesaji += (
                f"\n\nUYARI: Gönderilen protokol ({proto}) ile sunucu protokolü ({detay['protocol']}) uyuşmuyor!"
            )

        self.log_ekle("========================================")

        threading.Thread(target=self.uyari_cal, daemon=True).start()
        self.root.lift()
        self.root.attributes("-topmost", True)
        self.root.after(500, lambda: self.root.attributes("-topmost", False))
        messagebox.showinfo("Sunucu Açıldı!", uyari_mesaji)


if __name__ == "__main__":
    root = tk.Tk()
    app = MinecraftTakipApp(root)
    root.mainloop()