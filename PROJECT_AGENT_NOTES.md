# Sanal Katip — Proje Notları

Son güncelleme: 2026-06-08

> Güncel paket sırası ve agent kuralları için **`AGENTS.md`** dosyasına bakın.

## Proje amacı

UYAP iş listesinden dosyaları okuyup evrak yönlendirme işlemini otomatikleştirmek. Hedef: **stabil, güvenli ve öngörülebilir RPA** — kendi kendine öğrenme veya otomatik davranış değiştirme değil.

## Mevcut durum

* Ana giriş: `Main.xaml`
* Paket F2-A (runtime süre logları) uygulandı; davranış değiştirilmedi.
* **Stabilizasyon Faz 1–7** uygulandı (esas kapısı, satır doğrulama, Not/popup kapıları, Rükiye filtreleri). Kurum PC’de Studio **Validate Project** + 1–2 bilinen satırla canlı test önerilir.
* `Logla.xaml` ana akışa bağlı değil; F2-A’da inline `Log Message` kullanıldı.
* `project.json` / `entry-points.json` değiştirilmedi.

## Önemli yedekler

* `_Backups/Main_Yedek_BeforeStabilizasyonFaz2_7.xaml.bak` — Stabilizasyon Faz 2–7 öncesi (Faz 1 + F2-A dahil)
* `_Backups/Business_HakimdenKisiye_Yedek_BeforeFaz7.xaml.bak` — Faz 7 öncesi

## Yardımcı workflow’lar

* `DosyaNo_Ayikla.xaml`
* `Business_HakimdenKisiye.xaml`
* `Logla.xaml` (opsiyonel, bağlı değil)

## Canlı UYAP test öncelikleri

* DERDEST + tanınan hakim → doğru hedef kişi (`NTypeInto_30`)
* Doğrudan dosya no yolu + OCR yolu + PT yolu
* Geçersiz dosya no atlama logları
* F2-A sonrası: Orchestrator/Studio loglarında `PERF |` ve `OLAY |` satırları

## F2-A sonrası veri toplama

En az **200 satır** canlı kullanım veya **~1 hafta** normal kullanım — hangisi önce dolarsa loglar incelenecek; F2-B (popup timeout) mi F2-C (PT NGetText timeout) mi önce yapılacağına karar verilecek.
