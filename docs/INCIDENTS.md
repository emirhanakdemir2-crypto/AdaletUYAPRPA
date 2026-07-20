# Olay Kayıtları — Sanal Katip

Standart format: tarih, ortam, belirti, kök neden, düzeltme, doğrulama, etkilenen dosyalar.

---

## INC-2026-07-20-002 — Evet popup yok → IslemGerceklesti=False (Vekaletname)

| Alan | Değer |
|------|-------|
| Tarih | 2026-07-20 |
| Ortam | Canlı UYAP |
| Belirti | 2025/861 Vekaletname UYAP’ta yönlendi; log `Evrak Evet popup yok; tik atlandi` → IslemGerceklesti=False → Tamamlandi=False → SatirRetry |
| Kök neden | Başarı kapısı yalnız Evet Click; popup opsiyonel ara adım iken zorunlu başarı sayılıyordu |
| Düzeltme | Opsiyonel Evet + ortak ekran geçişi (İş Listesi açık, İş Akışı Durumu kapalı, hata popup yok) → IslemGerceklesti |
| Dosyalar | `Main.xaml`, `_validate_xaml.py` |
| Doğrulama | `_validate_xaml.py` 4/4; canlı UYAP bekleniyor |

---

## INC-2026-07-20-001 — SatirMaxDeneme=0 regresyonu (14:44)

| Alan | Değer |
|------|-------|
| Tarih | 2026-07-20 |
| Ortam | Canlı UYAP — 14:44 Execution.log |
| Belirti | `SatirBitti \| Deneme=0/0`; `KRITIK: Satir toparlanamadi`; SatirRetry/OCR-Direct/Not Ekle hiç çalışmadı |
| Kök neden | `int_SatirMaxDeneme` Default=0 regresyonu (INC-2026-07-16-002 tekrarı). HEAD/eski backup=2; state snapshot’larda 0. Validator diğer retry’ları kontrol ediyordu, SatirMax’ı değil → 4/4 geçti |
| Düzeltme | Default=2; validator Default>0 kontrolü |
| Dosyalar | `Main.xaml`, `_validate_xaml.py` |
| Doğrulama | `_validate_xaml.py` 4/4; canlı UYAP bekleniyor |

---

## INC-2026-07-16-003 — Direct Hukuk retry deneme=0/0

| Alan | Değer |
|------|-------|
| Tarih | 2026-07-16 |
| Ortam | Canlı UYAP — Execution.log |
| Belirti | `Hukuk arama sonrasi sonuc satiri gorunmedi (Direct); deneme=0/0` → güvenli atlama; gerçek 1/3–3/3 yok |
| Kök neden | `int_DirectEsasMaxRetry` Default=0; While atlanır; post-While sonuc-yok yolu `0/0` loglar. Premature `EsasNoGuvenliFalse` Warn doğrulama öncesi |
| Düzeltme | Default=3; Max<=0 KRITIK guard; log semantiği Basladi/False |
| Dosyalar | `Main.xaml` |
| Doğrulama | `_validate_xaml.py` 4/4 OK; canlı UYAP bekleniyor |

---

## INC-2026-07-16-002 — Deneme=0/0 → robot hemen durdu

| Alan | Değer |
|------|-------|
| Tarih | 2026-07-16 |
| Ortam | Canlı UYAP — Execution.log |
| Belirti | İlk satır işlem yok; `KRITIK: Satir toparlanamadi … Deneme=0/0` → `bool_RobotDevam=False`; sonraki satırlar “robot durduruldu” |
| Kök neden | `int_SatirMaxDeneme` Variable `Default="0"` (çalışan backup/Faz3: `Default="2"`). Assign ile init yok. Satır başı `int_SatirDenemeSayisi=0` → While `0 < 0` False → body hiç çalışmadan kritik dur |
| Düzeltme | `Default="2"` geri yüklendi |
| Dosyalar | `Main.xaml` |
| Doğrulama | `_validate_xaml.py` 4/4 OK; canlı UYAP bekleniyor |

---

## INC-2026-07-16-001 — Not Ekle False → satır yanlış tamamlandı

| Alan | Değer |
|------|-------|
| Tarih | 2026-07-16 |
| Ortam | Canlı UYAP — Execution.log |
| Belirti | CheckboxTiklandi → ~18ms sonra hazir degil; İşi Yönlendir yok; SatirSonu EkranTemiz → SatirTamamlandi |
| Kök neden | PERF state ölçmüyor; Classic Exists `checked='true'` TimeoutMS beklemiyor (attribute mismatch hızlı False); Else completion engellemiyor; EVR/Notlar kirli modelde yok |
| Düzeltme | Precheck + tek tık + bounded poll; gerçek PERF; `bool_NotEkleBekleniyor` completion gate |
| Dosyalar | `Main.xaml` |
| Doğrulama | `_validate_xaml.py` OK; canlı test bekleniyor |

---

## INC-2026-07-14-002 — Mazeret yavaş skip + TIF Evrak gate false

| Alan | Değer |
|------|-------|
| Tarih | 2026-07-14 |
| Ortam | Canlı UYAP — Execution.log (~09:08–09:09) |
| Belirti 1 | Mazeret sonrası `SatirRetryIterasyonBasladi` + ~2.3s `SatirSonuKontrolu` (×N satır) |
| Belirti 2 | Satır 10 TIF: Hukuk OK; `IsListesiDosyaOrijinal=(bos)` `beklenen Dosya=2023/867` vs UI garbage → Evrak false |
| Kök neden 1 | Filtre atlama `bool_SatirTamamlandi` set etmiyor; While+SatirSonu her satırda |
| Kök neden 2 | DataRow Dosya boş / TIF Açıklama'da; Evrak gate boş snapshot → OCR esas fallback; OCR gate ise Dosya'yı atlıyor |
| Düzeltme | Filtre fast-skip; Evrak Dosya=OCR-align; `EvrakGate` log |
| Dosyalar | `Main.xaml` |

---

## INC-2026-07-14-001 — OCR sonrası Evrak satır eşleşmesi false (kimlik ezilmesi)

| Alan | Değer |
|------|-------|
| Tarih | 2026-07-14 |
| Ortam | Canlı UYAP — Execution.log |
| Belirti | Satır 9/10 OCR: Hukuk OK; `beklenen Dosya=2026/422` vs `UI Dosya=...pdf` → `Evrak eslesme=False`, yönlendirme atlandı. Direct satır 12 OK. |
| Kök neden | OCR `str_DosyaNo` = esas; Evrak gate `str_DosyaNo` tercih ediyor; orijinal iş listesi Dosya `str_SatirAnahtarDosya`'da kalıyor |
| Düzeltme | `Assign_EvrakSatirEslesme` + teshis log: `str_SatirAnahtarDosya` öncelikli; log ayrımı `IsListesiDosyaOrijinal` / `HukukEsasNo` |
| Davranış etkisi | OCR: doğru PDF kimliği ile eşleşme; Direct: snapshot=esas, aynı; kapı gevşetilmedi |
| Doğrulama | `_validate_xaml.py Main.xaml` OK; canlı test bekleniyor |
| Dosyalar | `Main.xaml` |
| Referans | `2026-07-14_Execution.log`, `docs/CHANGELOG_AGENT.md` |

---

## INC-2026-07-13-003 — Sequence.Activities duplicate (PTAktarimUI)

| Alan | Değer |
|------|-------|
| Tarih | 2026-07-13 |
| Ortam | Geliştirme — UiPath Studio |
| Belirti | `Main.xaml` açılıyor/yüklenirken hata |
| Hata | `XamlDuplicateMemberException: 'Sequence' öğesinde 'Activities' özelliği zaten ayarlandı.` |
| Kök neden | `If_PTAktarim` Then düzeltmesinde `Assign_PTAktarBaslangic`, `Sequence_PTAktarimUI` içinde ViewState'ten önce yerleştirildi; content property kesildi |
| Düzeltme | ViewState ilk çocuk; Assign hemen sonra (çalışma sırası aynı) |
| Davranış etkisi | Yok |
| Doğrulama | `_validate_xaml.py Main.xaml` OK |
| Dosyalar | `Main.xaml` |
| Introduced by | 2026-07-13 If.Then/Else Sequence wrapper düzeltmesi |

---

## INC-2026-07-13-001 — Main.xaml XML unexpected end tag

| Alan | Değer |
|------|-------|
| Tarih | 2026-07-13 |
| Ortam | Geliştirme — UiPath Studio |
| Belirti | `Main.xaml` açılamıyor |
| Hata | `Unexpected end tag. Line 3209, position 3.` |
| Kök neden | Dosya sonunda fazladan `</Activity>` |
| Düzeltme | Fazla kapanış etiketi silindi |
| Davranış etkisi | Yok (yapısal only) |
| Doğrulama | `python _validate_main.py` — XML OK, IdRef OK |
| Dosyalar | `Main.xaml` |
| Referans | `docs/CHANGELOG_AGENT.md` |

---

## INC-2026-07-13-002 — While_SatirRetry duplicate Body

| Alan | Değer |
|------|-------|
| Tarih | 2026-07-13 |
| Ortam | Geliştirme — UiPath Studio |
| Belirti | Studio XAML yükleme hatası |
| Hata | `'While' öğesinde 'Body' özelliği zaten ayarlandı` |
| Kök neden | `While_SatirRetry` → `While.Body` altında 3 kardeş aktivite |
| Düzeltme | İki aktivite `Sequence_SatirRetryBody` içine alındı |
| Davranış etkisi | Yok — sıra korundu |
| Doğrulama | XML OK; While.Body tek child |
| Dosyalar | `Main.xaml` |
| Referans | `docs/CHANGELOG_AGENT.md`, INV-018 |

---

## Şablon (yeni olaylar için)

```markdown
## INC-YYYY-MM-DD-NNN — Kısa başlık

| Alan | Değer |
|------|-------|
| Tarih | |
| Ortam | Geliştirme / Üretim |
| Belirti | |
| Hata | |
| Kök neden | |
| Düzeltme | |
| Davranış etkisi | |
| Doğrulama | |
| Dosyalar | |
```
