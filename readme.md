# Altın & Gümüş Anlık Fiyat Takip ve Masaüstü Bildirim Sistemi

Gram Altın ve Gram Gümüş fiyatlarını anlık olarak takip eden, belirlediğiniz **alış (düşüş)** veya **satış/kâr (yükseliş)** hedeflerine ulaşıldığında bilgisayarınıza **sesli masaüstü bildirimi** gönderen hafif bir Python aracıdır.

## Özellikler

- **Kurulum gerektirmez:** Ekstra paket (`pip install`) kurmadan yalnızca Python'un standart kütüphaneleriyle çalışır.
- **Altın ve Gümüş desteği:** Gram Altın ve Gram Gümüş için aynı anda birden fazla alarm tanımlayabilirsiniz.
- **Alış ve Satış hedefleri:**
  - **Alış Fırsatı:** Fiyat belirlediğiniz seviyenin altına düştüğünde bildirim alırsınız.
  - **Satış / Kâr Hedefi:** Fiyat belirlediğiniz seviyenin üzerine çıktığında bildirim alırsınız.
- **Makas ve Net Kâr Hesabı:** Banka veya finans uygulamalarındaki alım–satım kur farkını (makas) ve elinizdeki gram miktarını girerek tahmini net kârınızı anlık görebilirsiniz.
- **Kayıtlı Alarmlar:** Eklediğiniz alarmlar `alarmlar.json` dosyasında saklanır, programı yeniden açtığınızda tekrar girmenize gerek kalmaz.
- **Çapraz Platform:** Windows, macOS ve Linux üzerinde yerel masaüstü bildirimi gönderir.

## Kurulum ve Kullanım

1. Bilgisayarınızda [Python 3](https://www.google.com/search?q=https%3A%2F%2Fwww.python.org%2Fdownloads%2F) kurulu olduğundan emin olun *(Windows kurulumunda **"Add Python to PATH"** seçeneğini işaretleyin)*.
2. `altin_gumus_takip.py` dosyasını bilgisayarınıza indirin.
3. Dosyanın bulunduğu klasörde terminal (CMD) açıp aşağıdaki komutu çalıştırın:

```bash
python altin_gumus_takip.py
```

4. Açılan menüden **1) Yeni alarm ekle** diyerek altın veya gümüş için hedef fiyatınızı girin, ardından **3) Takibi başlat** seçeneğini seçin.

## Veri Kaynağı ve Uyarı

Fiyat verileri birincil olarak Yahoo Finance (`GC=F`, `SI=F`, `TRY=X`), yedek olarak Truncgil Finans üzerinden alınır. Bu araç yalnızca bilgilendirme amaçlıdır, **yatırım tavsiyesi değildir**; işlem yapmadan önce kullandığınız banka veya uygulamadaki anlık alış/satış fiyatını kontrol ediniz.

## Lisans

MIT Lisansı ile sunulmaktadır.
