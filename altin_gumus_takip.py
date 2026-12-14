#!/usr/bin/env python3
"""
Altın & Gümüş Anlık Fiyat Takip ve Masaüstü Bildirim Sistemi
- Ek kütüphane kurulumu gerektirmez (yalnızca Python standart kütüphaneleri).
- Kullanıcı etkileşimli menü üzerinden alış veya satış/kâr hedefi belirleyebilir.
- Belirlenen alarmlar 'alarmlar.json' dosyasına kaydedilir.
- Windows, macOS ve Linux'ta yerel masaüstü bildirimi gönderir.
"""

import json
import os
import platform
import subprocess
import time
import urllib.request
from datetime import datetime

ALARMLAR_DOSYASI = "alarmlar.json"
ONS_GRAM = 31.1034768
HEADERS = {"User-Agent": "Mozilla/5.0"}
VARSAYILAN_ARALIK_SN = 60
BILDIRIM_BEKLEME_SN = 1800  # Aynı alarm için 30 dk tekrar bildirim beklemesi


def json_getir(url: str, timeout: int = 10) -> dict:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fiyatlari_getir() -> dict[str, tuple[float, str]]:
    """Gram Altın ve Gram Gümüş anlık TL fiyatlarını döndürür."""
    sonuclar: dict[str, tuple[float, str]] = {}

    # 1. Kaynak: Yahoo Finance (Ons USD + USD/TRY)
    try:
        usd_try_data = json_getir(
            "https://query1.finance.yahoo.com/v8/finance/chart/TRY=X?interval=1m&range=1d"
        )
        usd_try = float(usd_try_data["chart"]["result"][0]["meta"]["regularMarketPrice"])

        for varlik, sembol in [("altin", "GC=F"), ("gumus", "SI=F")]:
            try:
                data = json_getir(
                    f"https://query1.finance.yahoo.com/v8/finance/chart/{sembol}?interval=1m&range=1d"
                )
                ons_usd = float(data["chart"]["result"][0]["meta"]["regularMarketPrice"])
                gram_tl = round((ons_usd * usd_try) / ONS_GRAM, 2)
                sonuclar[varlik] = (gram_tl, "Yahoo Finance")
            except Exception:
                pass
    except Exception:
        pass

    # 2. Yedek Kaynak: Truncgil Finans (eksik kalan varlıklar için)
    if "altin" not in sonuclar or "gumus" not in sonuclar:
        try:
            data = json_getir("https://finans.truncgil.com/today.json")
            eslesme = {
                "altin": ["gram-altin", "Gram Altın"],
                "gumus": ["gumus", "Gümüş"],
            }
            for varlik, anahtarlar in eslesme.items():
                if varlik in sonuclar:
                    continue
                for anahtar in anahtarlar:
                    if anahtar in data and isinstance(data[anahtar], dict):
                        fiyat_str = str(
                            data[anahtar].get("Satış")
                            or data[anahtar].get("Alış", "0")
                        )
                        fiyat_tl = float(
                            fiyat_str.replace(".", "").replace(",", ".")
                        )
                        sonuclar[varlik] = (round(fiyat_tl, 2), "Truncgil Finans")
                        break
        except Exception:
            pass

    if not sonuclar:
        raise RuntimeError("Fiyat verisi alınamadı. İnternet bağlantınızı kontrol edin.")

    return sonuclar


def masaustu_bildirimi_gonder(baslik: str, mesaj: str, sesli: bool = True) -> None:
    """İşletim sistemine uygun yerel masaüstü bildirimi gönderir."""
    sistem = platform.system()
    try:
        if sistem == "Windows":
            ses_komutu = (
                "[System.Media.SystemSounds]::Exclamation.Play(); "
                if sesli
                else ""
            )
            ps_komut = (
                "Add-Type -AssemblyName System.Windows.Forms; "
                f"{ses_komutu}"
                "$n = New-Object System.Windows.Forms.NotifyIcon; "
                "$n.Icon = [System.Drawing.SystemIcons]::Information; "
                "$n.Visible = $true; "
                f'$n.ShowBalloonTip(8000, "{baslik}", "{mesaj}", '
                "[System.Windows.Forms.ToolTipIcon]::Info); "
                "Start-Sleep -Seconds 9; $n.Dispose()"
            )
            subprocess.Popen(
                ["powershell", "-WindowStyle", "Hidden", "-Command", ps_komut],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        elif sistem == "Darwin":  # macOS
            ses = ' sound name "Glass"' if sesli else ""
            script = f'display notification "{mesaj}" with title "{baslik}"{ses}'
            subprocess.run(["osascript", "-e", script], check=False)
        else:  # Linux
            subprocess.run(["notify-send", baslik, mesaj], check=False)
    except Exception as hata:
        print(f"[Bildirim hatası: {hata}]")


def sayi_al(soru: str, varsayilan: float | None = None) -> float:
    while True:
        giris = input(soru).strip().replace(",", ".")
        if not giris and varsayilan is not None:
            return varsayilan
        try:
            deger = float(giris)
            if deger < 0:
                print("Lütfen 0 veya pozitif bir sayı girin.")
                continue
            return deger
        except ValueError:
            print("Geçersiz sayı. Örnek: 72.38")


def alarmlari_yukle() -> list[dict]:
    if not os.path.exists(ALARMLAR_DOSYASI):
        return []
    try:
        with open(ALARMLAR_DOSYASI, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def alarmlari_kaydet(alarmlar: list[dict]) -> None:
    with open(ALARMLAR_DOSYASI, "w", encoding="utf-8") as f:
        json.dump(alarmlar, f, ensure_ascii=False, indent=2)


def yeni_alarm_olustur() -> dict:
    print("\n--- YENİ ALARM OLUŞTUR ---")
    while True:
        secim = input("1) Gram Altın\n2) Gram Gümüş\nSeçiminiz (1/2): ").strip()
        if secim == "1":
            varlik = "altin"
            varlik_ad = "Gram Altın"
            break
        if secim == "2":
            varlik = "gumus"
            varlik_ad = "Gram Gümüş"
            break
        print("Lütfen 1 veya 2 yazın.")

    while True:
        tip = input(
            "\nNe zaman bildirim almak istersiniz?\n"
            "1) Alış Fırsatı (Fiyat belirlediğim seviyenin ALTINA düşünce)\n"
            "2) Satış / Kâr Hedefi (Fiyat belirlediğim seviyenin ÜSTÜNE çıkınca)\n"
            "Seçiminiz (1/2): "
        ).strip()
        if tip in ("1", "2"):
            break
        print("Lütfen 1 veya 2 yazın.")

    if tip == "1":
        hedef = sayi_al(f"\n{varlik_ad} kaç TL'ye düşünce bildirim gelsin?: ")
        return {
            "varlik": varlik,
            "varlik_ad": varlik_ad,
            "yon": "alis",
            "hedef_fiyat": hedef,
            "makas_tl": 0.0,
            "miktar_gram": 0.0,
            "alis_fiyati": 0.0,
        }

    # Satış / Kâr hedefi
    hedef = sayi_al(f"\n{varlik_ad} kaç TL'ye çıkınca bildirim gelsin?: ")
    makas = sayi_al(
        "Banka/uygulama kur makası TL (yoksa 0 yazıp Enter'a basın): ",
        varsayilan=0.0,
    )
    miktar = sayi_al(
        "Elinizdeki miktar gram (isteğe bağlı, kâr hesabı için; yoksa 0): ",
        varsayilan=0.0,
    )
    alis = 0.0
    if miktar > 0:
        alis = sayi_al("Ortalama alış fiyatınız (TL/gram): ")

    return {
        "varlik": varlik,
        "varlik_ad": varlik_ad,
        "yon": "satis",
        "hedef_fiyat": hedef,
        "makas_tl": makas,
        "miktar_gram": miktar,
        "alis_fiyati": alis,
    }


def alarmlari_listele(alarmlar: list[dict]) -> None:
    if not alarmlar:
        print("\nHenüz kayıtlı alarm yok.")
        return
    print("\nKayıtlı Alarmlar:")
    for i, a in enumerate(alarmlar, 1):
        yon_yazi = "Düşünce (Alış)" if a["yon"] == "alis" else "Çıkınca (Satış)"
        ek = ""
        if a["yon"] == "satis" and a.get("makas_tl", 0) > 0:
            ek = f" | Makas: {a['makas_tl']:.2f} TL"
        if a.get("miktar_gram", 0) > 0:
            ek += f" | Miktar: {a['miktar_gram']:.2f} g (Alış: {a['alis_fiyati']:.2f} TL)"
        print(f"  {i}. {a['varlik_ad']} -> {a['hedef_fiyat']:.2f} TL [{yon_yazi}]{ek}")


def takibi_baslat(alarmlar: list[dict], aralik_sn: int) -> None:
    print("\n" + "=" * 62)
    print("ANLIK ALTIN & GÜMÜŞ TAKİBİ BAŞLATILDI")
    print(f"Aktif alarm sayısı: {len(alarmlar)} | Kontrol: Her {aralik_sn} saniyede bir")
    print("Durdurmak için Ctrl+C tuşlarına basın.")
    print("=" * 62)

    masaustu_bildirimi_gonder(
        "Altın & Gümüş Takip Aktif",
        f"{len(alarmlar)} alarm izleniyor. Hedef yakalandığında bildirim alacaksınız.",
        sesli=False,
    )

    son_bildirimler: dict[int, float] = {}

    while True:
        zaman = datetime.now().strftime("%H:%M:%S")
        try:
            fiyatlar = fiyatlari_getir()
            for idx, alarm in enumerate(alarmlar):
                varlik = alarm["varlik"]
                if varlik not in fiyatlar:
                    print(f"[{zaman}] {alarm['varlik_ad']} verisi alınamadı.")
                    continue

                guncel, kaynak = fiyatlar[varlik]
                hedef = alarm["hedef_fiyat"]
                makas = alarm.get("makas_tl", 0.0)
                efektif_fiyat = guncel - makas if alarm["yon"] == "satis" else guncel

                tetiklendi = (
                    efektif_fiyat <= hedef
                    if alarm["yon"] == "alis"
                    else efektif_fiyat >= hedef
                )

                kar_yazi = ""
                if alarm["yon"] == "satis" and alarm.get("miktar_gram", 0) > 0:
                    maliyet = alarm["miktar_gram"] * alarm["alis_fiyati"]
                    net_kar = (efektif_fiyat * alarm["miktar_gram"]) - maliyet
                    kar_yazi = f" | Net: {net_kar:+.2f} TL"

                durum = "HEDEF YAKALANDI!" if tetiklendi else "Bekliyor"
                makas_not = f" (Makas sonrası: {efektif_fiyat:.2f} TL)" if makas > 0 else ""
                print(
                    f"[{zaman}] {alarm['varlik_ad']}: {guncel:.2f} TL ({kaynak})"
                    f"{makas_not} | Hedef: {hedef:.2f} TL{kar_yazi} [{durum}]"
                )

                simdi = time.time()
                if tetiklendi and (simdi - son_bildirimler.get(idx, 0.0) >= BILDIRIM_BEKLEME_SN):
                    if alarm["yon"] == "alis":
                        baslik = f"{alarm['varlik_ad']} Alış Fırsatı!"
                        mesaj = f"Fiyat {guncel:.2f} TL'ye düştü (Hedef: {hedef:.2f} TL)."
                    else:
                        baslik = f"{alarm['varlik_ad']} Satış Hedefine Ulaştı!"
                        mesaj = f"Piyasa: {guncel:.2f} TL | Hedef: {hedef:.2f} TL{kar_yazi}"
                    masaustu_bildirimi_gonder(baslik, mesaj, sesli=True)
                    son_bildirimler[idx] = simdi

        except Exception as e:
            print(f"[{zaman}] Hata: {e}")

        time.sleep(aralik_sn)


def main() -> None:
    print("=" * 62)
    print("ALTIN & GÜMÜŞ ANLIK FİYAT TAKİP VE BİLDİRİM SİSTEMİ")
    print("=" * 62)

    alarmlar = alarmlari_yukle()

    while True:
        alarmlari_listele(alarmlar)
        print("\nMenü:")
        print("1) Yeni alarm ekle")
        print("2) Kayıtlı alarmları temizle")
        print("3) Takibi başlat")
        secim = input("Seçiminiz (1/2/3): ").strip()

        if secim == "1":
            alarmlar.append(yeni_alarm_olustur())
            alarmlari_kaydet(alarmlar)
            print("Alarm kaydedildi.")
        elif secim == "2":
            alarmlar.clear()
            alarmlari_kaydet(alarmlar)
            print("Tüm alarmlar silindi.")
        elif secim == "3":
            if not alarmlar:
                print("Önce en az 1 alarm eklemelisiniz.")
                continue
            aralik = int(
                sayi_al(
                    f"Kontrol sıklığı saniye (varsayılan {VARSAYILAN_ARALIK_SN}): ",
                    varsayilan=VARSAYILAN_ARALIK_SN,
                )
            )
            takibi_baslat(alarmlar, max(10, aralik))
            break
        else:
            print("Lütfen 1, 2 veya 3 seçin.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nProgram kullanıcı tarafından durduruldu.")