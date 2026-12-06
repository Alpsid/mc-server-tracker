# ⛏️ MC Server Tracker

[🇬🇧 English](#english) | [🇹🇷 Türkçe](#türkçe)

---

<a name="english"></a>
## 🇬🇧 English

A lightweight desktop GUI application built with Python & Tkinter that monitors a Minecraft Java Edition server using the raw **Server List Ping (SLP)** protocol and alerts you with a sound and pop-up notification the moment the server goes online.

### ✨ Features
- **Zero External Dependencies:** Implements Minecraft TCP Handshake & Status Request packets from scratch using Python's standard library (`socket`, `struct`, `json`, `tkinter`, `threading`).
- **Live Monitoring Loop:** Polls the target `IP:Port` at a configurable interval (minimum `0.5` seconds) without freezing the UI.
- **Version & Protocol Support:** Includes presets from Minecraft `1.9` up to `1.21.11` and `26.x`, plus a **Custom Protocol Number** field for snapshots or newer releases.
- **Instant Alerts:**
  - Plays an audible beep alert (`winsound` on Windows, system bell fallback elsewhere).
  - Brings the app window to the front and displays a pop-up dialog.
- **Server Info & Mismatch Warning:** Displays detected server version, protocol ID, player count (`online/max`), and MOTD, and warns if the server's protocol differs from the expected one.
- **Ready-to-Run `.exe`:** Includes a pre-built Windows executable inside the `dist/` folder.

### 📁 Project Structure
```text
.
├── MC_Sunuc_Takip.py          # Main Python source file
└── dist/
    └── MC_Sunuc_Takip.exe     # Standalone Windows executable
```

### 🚀 Installation & Usage

#### Option 1: Run the Windows Executable (No Python Required)
1. Download `dist/MC_Sunuc_Takip.exe` from this repository.
2. Double-click `MC_Sunuc_Takip.exe` to launch the application.

#### Option 2: Run from Python Source
1. Download `MC_Sunuc_Takip.py` or clone the repository:
   ```bash
   git clone https://github.com/Alpsid/mc-server-tracker.git
   cd mc-server-tracker
   ```
2. Make sure **Python 3** (with `tkinter`, included by default on Windows/macOS) is installed. No `pip install` is required.
3. Run the script:
   ```bash
   python MC_Sunuc_Takip.py
   ```

### 🎮 How to Use
1. Enter the **Server IP / Domain** (default: `127.0.0.1`) and **Port** (default: `25565`).
2. Select a **Target Version** or type a **Custom Protocol No**.
3. Set the **Check Interval** in seconds (default: `5`).
4. Click **Takibi Başlat** (Start Tracking). As soon as the server responds, you will get an audio + pop-up alert with version, player count, and MOTD details.

---

<a name="türkçe"></a>
## 🇹🇷 Türkçe

Python ve Tkinter ile geliştirilmiş; hedef bir Minecraft Java Edition sunucusunu **Server List Ping (SLP)** protokolü üzerinden periyodik olarak kontrol eden ve sunucu açıldığı anda sesli ve görsel bildirim veren masaüstü takip uygulamasıdır.

### ✨ Özellikler
- **Ek Kütüphane Gerektirmez:** Minecraft TCP Handshake ve Status Request paketlerini harici paket kullanmadan yalnızca Python standart kütüphaneleriyle (`socket`, `struct`, `json`, `tkinter`, `threading`) işler.
- **Arka Planda Canlı Takip:** Arayüzü dondurmadan belirlediğiniz saniye aralığında (en az `0.5 sn`) sunucuyu kontrol eder.
- **Geniş Sürüm ve Protokol Desteği:** `1.9` – `1.21.11` ve `26.x` dahil hazır sürüm listesi ile birlikte, yeni veya ara sürümler için **Özel Protokol No** girişi sunar.
- **Anında Uyarı Sistemi:**
  - Sunucu açıldığında sesli uyarı çalar (Windows'ta `winsound`, diğer sistemlerde sistem zili).
  - Pencereyi öne getirip açılan pencere (pop-up) ile bildirim verir.
- **Detaylı Bilgi ve Uyuşmazlık Uyarısı:** Sunucunun aktif sürümünü, protokol numarasını, oyuncu sayısını (`aktif/maks`) ve MOTD bilgisini gösterir; beklenen protokol ile sunucu protokolü farklıysa uyarır.
- **Hazır `.exe` Dosyası:** Python kurulu olmayan bilgisayarlar için `dist/` klasörü içinde doğrudan çalıştırılabilir Windows uygulaması bulunur.

### 📁 Proje Yapısı
```text
.
├── MC_Sunuc_Takip.py          # Ana Python kaynak kodu
└── dist/
    └── MC_Sunuc_Takip.exe     # Derlenmiş Windows uygulaması (.exe)
```

### 🚀 Kurulum ve Kullanım

#### Yöntem 1: Hazır `.exe` ile Çalıştırma (Python Gerektirmez)
1. Repodan `dist/MC_Sunuc_Takip.exe` dosyasını indirin.
2. `MC_Sunuc_Takip.exe` dosyasına çift tıklayarak uygulamayı doğrudan açın.

#### Yöntem 2: Python Kaynak Kodundan Çalıştırma
1. Yalnızca `MC_Sunuc_Takip.py` dosyasını indirin veya repoyu klonlayın:
   ```bash
   git clone https://github.com/Alpsid/mc-server-tracker.git
   cd mc-server-tracker
   ```
2. Sisteminizde **Python 3** yüklü olması yeterlidir; herhangi bir `pip install` komutu gerekmez.
3. Dosyayı çalıştırın:
   ```bash
   python MC_Sunuc_Takip.py
   ```

### 🎮 Kullanım Adımları
1. **Sunucu IP / Domain** (varsayılan: `127.0.0.1`) ve **Sunucu Portu** (varsayılan: `25565`) bilgilerini girin.
2. **Hedef Sürüm** seçin veya gerekirse **Özel Protokol No** yazın.
3. **Kontrol Aralığı (sn)** değerini belirleyin (varsayılan: `5`).
4. **Takibi Başlat** butonuna basın. Sunucu açıldığı anda sesli uyarı ve bilgilendirme penceresi alırsınız.

---

## 📄 License / Lisans
MIT License
