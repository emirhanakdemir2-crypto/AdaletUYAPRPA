# Sanal Katip — Agent Rehberi

Son güncelleme: 2026-06-08

## Proje hedefi

UYAP iş listesinden dosyaları okuyup evrak yönlendirme işlemini otomatikleştiren **stabil, güvenli ve öngörülebilir** bir UiPath RPA.

**Hedef değildir:** kendi kendine öğrenme, AI öneri, otomatik paket seçimi veya davranış değiştiren “gözlem” sistemleri.

## Ana dosyalar

| Dosya | Rol |
|-------|-----|
| `Main.xaml` | Ana iş akışı (~2800 satır) |
| `DosyaNo_Ayikla.xaml` | Dosya no ayrıştırma |
| `Business_HakimdenKisiye.xaml` | Hakim → hedef kişi eşlemesi |
| `Logla.xaml` | Ana akışa bağlı değil; F2-A’da kullanılmadı |

## Düzenleme kuralları

- `Main.xaml` Studio’da açılıp kaydedilmemeli; metin olarak düzenlenmeli.
- Her paket öncesi `_Backups/` altına yedek alınmalı.
- Selector, timeout, delay, retry mantığı (Paket D/E) ve kill switch’ler (`bool_EsasNoGuvenli`, `bool_RobotDevam`, `bool_SatirDongusuDevam`) paket onayı olmadan değiştirilmemeli.
- `project.json` ve `entry-points.json` dokunulmaz (paket aksi belirtilmedikçe).
- Continue activity eklenmemeli; iş listesi yenileme eklenmemeli.

## Tamamlanan paketler

| Paket | Durum | Özet |
|-------|-------|------|
| B | Tamamlandı | Hukuk cleanup timeout hotfix (15s→10s) |
| D | Tamamlandı | Direct Hukuk stale esas no + `While_DirectEsasRetry` |
| E | Tamamlandı | PT katip kişi seçimi (dinamik label retry) |
| F | Tamamlandı | Durma/bekleme teşhis raporu (kod yok) |
| **F2-A** | **Tamamlandı** | Runtime süre logları (`PERF` / `OLAY`) — davranış değişmedi |
| **Stabilizasyon Faz 1–7** | **Tamamlandı** | Esas kapısı, satır doğrulama, Not bekleme, popup/is-listesi kapıları, PT Aktar log, Rükiye filtreleri |

Yedekler:
- `_Backups/Main_Yedek_BeforePaketF2A_RuntimePerfLogs.xaml.bak`
- `_Backups/Main_Yedek_BeforeStabilizasyonFaz2_7.xaml.bak`
- `_Backups/Business_HakimdenKisiye_Yedek_BeforeFaz7.xaml.bak`

## Stabilizasyon Faz 1–7 (Main + Business)

| Faz | Kapı / değişiklik |
|-----|-------------------|
| 1 | `bool_EsasNoGuvenli` — Hukuk arama sonrası esas no NGetText + kill switch (direct/OCR/evrak/PT) |
| 2 | `If_EvrakSatirEslesme` — `NClick_12` öncesi Dosya (col 7) + Açıklama (col 13) UI doğrulama |
| 3 | `If_OcrSatirEslesme` — `NClick_32` öncesi aynı satır modeli (OCR hedeflerine dokunulmadı) |
| 4 | `If_NotEkleHazir` — `NClick_10` sonrası checkbox `checked='true'` bekleme, `NClick_11` kapısı |
| 5 | Popup `UiElementExists` (Evet/Tamam) + `NClick_4` / `NClick_PTKapat` sonrası iş listesi dönüş |
| 6 | `LogMessage_PTAktarDeneme` — PT Aktar öncesi deneme logu |
| 7 | `Business_HakimdenKisiye` — `in_strAciklamaNorm` + `If_RukiyeUygun` (infaz/icra/tensip/müzekkere/tebligat filtre) |

Uygulama scripti: `_apply_stabilizasyon_v2.py`

## Sıradaki paketler

1. **F2-B** — Popup timeout hotfix **veya** **F2-C** — PT NGetText timeout iyileştirmesi  
   *(F2-A + stabilizasyon loglarından en az 200 satır veya ~1 hafta canlı kullanım sonrası.)*
2. **G** — OCR/PT stale esas no doğrulama (Faz 1 ile kısmen kapatıldı; canlı indicate doğrulaması gerekir)
3. **Non-hukuk recovery** — ayrı risk analizi + canlı UYAP test planı ile
4. Refactor

## F2-A log formatı

```
PERF | BlokAdi=... | SatirSirasi=... | SureMs=... | Yol=Direct/OCR/PT/Normal/Atlandi | DosyaNo=... | AciklamaKisa=... | RetryCount=... | Sonuc=...
OLAY | Olay=... | SatirSirasi=... | DosyaNo=... | AciklamaKisa=... | (ek alanlar)
```

## Doğrulama

- XML: `python _validate_main.py`
- Davranış diff (perf hariç): `python _verify_f2a_behavior.py`
- Studio: **Validate Project** (kurum PC, UYAP ortamında Run değil)

## Detaylı geçmiş

Eski faz notları ve UYAP test senaryoları: `PROJECT_AGENT_NOTES.md`
