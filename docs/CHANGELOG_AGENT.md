# Agent Changelog — Sanal Katip

Agent ve altyapı değişiklikleri. Runtime XAML mantığı değişiklikleri ayrıca kullanıcı onayı ile kaydedilir.

---

## 2026-07-23 — R2B3 Package A: OCR/PT esas kanıt ayrımı

**Amaç:** OCR/PT’de MATCH / CONFIRMED_MISMATCH / READ_FAILED_OR_EMPTY ayrımı.
Catch/boş/regex-yok artık uyuşmazlık kovasına düşmez.

**Semantik:** `bool_HukukUiEsasOkumaBasariliOcr|PT` (Default False; oku/retry başı
reset; True yalnız GetText OK; Catch False). `If_Ocr|PTSonucVarAmaYanlis`:
flag ∧ iki `YYYY/NNN` ∧ farklı → mevcut uyuşmazlık Sequence. Else → SonucYok
klon cleanup (`Sequence_EsasNoOkumaBasarisiz*`). R2B1 Aday/allowlist/final kapı
dokunulmadı; OCR/PT skip yok.

**Doğrulama:** `_validate_xaml.py` R2B3 kontrolleri. Studio/canlı yapılmadı.
Commit/push yok.

---

## 2026-07-23 — R2B1: Direct esas uyuşmazlığında güvenli satır atlama

**Amaç:** Yalnız Direct gerçek esas uyuşmazlığı + Hukuk cleanup OK + satır sonu temiz kapıda satırı güvenli atla; işlem başarısı gibi gösterme.

**Semantik:** `bool_SatirGuvenliAtlamaAdayi` (aday; satır/retry başı False). Sonuç `GUVENLI_ATLANDI` yalnız `Tamamlandi ∧ Aday ∧ ¬Islem`. Aday+kirli+max → `TAMAMLANAMADI` + RobotDevam=False. OCR/PT/sonuç-yok / IslemYok allowlist dışı dokunulmadı.

**Doğrulama:** `_validate_xaml.py` R2B1 kontrolleri. Studio/canlı yapılmadı. Commit/push yok.

---

## 2026-07-20 — Extraction: Business_SatirSiniflandirma

**Amaç:** `Sequence_AciklamaFiltre` saf normalize + mazeret/para/bilirkişi sınıflandırmasını child’a taşımak.

**Sınır:** CurrentRow okuma, kolon yok, `If_FiltreFastSkip`, Direct/OCR/PT, Not Ekle Main’de kaldı. Child UI/selector yok.

**Doğrulama:** `_validate_xaml.py` 5/5. Commit/push yok.

---

## 2026-07-20 — IslemGerceklesti: opsiyonel Evet + ortak ekran geçişi

**Sorun:** UYAP bazen kişi seçiminden sonra Evet popup göstermeden yönlendirmeyi bitiriyor (ör. Vekaletname). `bool_IslemGerceklesti` yalnız Evet Then’de True → popup yokken False → SatirRetry aynı evrakı tekrarlıyor.

**Düzeltme:** `Sequence_KisiSecimi` içinde Evet Exists kısa (2500ms) + varsa `NClick_21`; IslemGerceklesti Evet’e bağlı değil. Tek `Sequence_YonlendirSonucDogrula`: İş Listesi açık + İş Akışı Durumu kapalı + EVR_GNL_10200 yok + Dikkat! yok → `IslemGerceklesti=True`. Yeni boolean yok (kişi aksiyonu = TypeInto+NClick_20 sonrası kontrol akışı).

**Doğrulama:** `_validate_xaml.py` 4/4. Commit/push yok.

---

## 2026-07-20 — Hotfix (regresyon): int_SatirMaxDeneme Default=0 → 2

**Sorun:** Canlı 14:44 `SatirBitti | Deneme=0/0` + `KRITIK: Satir toparlanamadi`; `SatirRetryIterasyonBasladi` / OCR-Direct / Not Ekle hiç yok.

**Kök neden:** `int_SatirMaxDeneme` yine `Default="0"` (Assign yok). HEAD ve `Main_relocation_bloated_*` / Faz3 backup’larda `Default="2"`. State Not Ekle öncesi snapshot’larda zaten 0; While `0 < 0` False.

**Düzeltme:** `Default="2"` (yalnız declaration). `_validate_xaml.py`: `int_SatirMaxDeneme` Default >0 kontrolü eklendi (önceki gap: diğer retry’lar vardı, SatirMax yoktu).

**Doğrulama:** `_validate_xaml.py`; git diff --check. Commit/push yok.

---

## 2026-07-20 — Not Ekle state loop sadeleştirme (tek ağaç + İşi Yönlendir Exists)

**Sorun:** Pre/post çift state ağacı (+28KB); kişi/popup yokken kör `NClick_11` bilinmeyen ekranda da denenebiliyordu.

**Düzeltme:** Tek `While_YonlendirStateRetry` (max 3 tur): A kişi → B popup recovery → C yalnız `UiElementExists_IsiYonlendirButon` (NClick_11 FullSelector birebir + wnd) → D bilinmiyor (tık yok). Final tek kişi Exists. Post/TamamPost/CheckboxPost kaldırıldı.

**Doğrulama:** `_validate_xaml.py` 4/4; activity count Tamam/Checkbox/NClick_11 = 1. Commit/push yok.

---

## 2026-07-20 — Not Ekle state: pre-check before NClick_11 + checkbox SatirRetry toggle koruması

**Sorun:** (1) Her yonlendir iterasyonu körlemesine `NClick_11` ile başlıyordu; geciken İş Akışı Durumu ikinci turda butonu kaybettirebilirdi. (2) `bool_NotEkleClickYapildi` Not bloğu girişinde False → SatirRetry’de checkbox tekrar toggle.

**Düzeltme:** Iterasyon başında pre Exists (kişi → popup); `NClick_11` yalnız ikisi yokken. Post Exists aynı. Popup recovery: Tamam → kapandı mı → `ClickYapildi=False` → checkbox → True. `ClickYapildi` yalnız ForEach satır başında False; Not girişinde `If Not ClickYapildi` ile ilk tık.

**Doğrulama:** `_validate_xaml.py` 4/4; ErrorActivity=0; GetText yok. Commit/push yok.

---

## 2026-07-20 — Not Ekle: GetText → state-based (İş Akışı Durumu / EVR_GNL_10200)

**Sorun:** `NGetText_3` (`FormattedTextArea idx='2'`) kırılgan; metin görünürken bile 7×~30s “UI öğesi bulunamadı”. Checkbox UYAP kabulünün doğal kanıtı bir sonraki ekran (kişi seçme / hata popup).

**Değişiklik:** Ortak Not akışında GetText ailesi kaldırıldı. `NClick_10` (checkbox bir kez) → max 2× `NClick_11` → `UiElementExists_NotEkleYonlendirAcik` (`İş Akışı Durumu`, SatırSonu selector’ı) → başarıda `bool_YonlendirmeEkraniAcik=True`, `bool_NotEkleBekleniyor=False`, Business/TypeInto. Hata: indicated `NClick_NotEkleHataTamam` (`EVR_GNL_10200`/`Tamam  `) + checkbox yeniden; popup yoksa yalnız İşi Yönlendir tekrar. `If_KisiSecimi` kişi ekranı şartı.

**Korunan:** `bool_EsasNoGuvenli`, `bool_IslemGerceklesti` (yalnız Evet), kill switch’ler, ortak Direct/OCR Not yolu. Yan etki: çalışma kopyasında `Default=0` kalan Direct/PT retry default’ları HEAD değerlerine (3/3/2) geri alındı.

**Doğrulama:** `_validate_xaml.py` 4/4; ErrorActivity=0; GetText/idx='2' yok. Commit/push yok.

---

## 2026-07-16 — Hotfix: int_DirectEsasMaxRetry Default=0 → 3

**Sorun:** Canlı `Hukuk arama sonrasi sonuc satiri gorunmedi (Direct); deneme=0/0` — gerçek retry hakkı yok.

**Kök neden:** `int_DirectEsasMaxRetry` Variable Default yanlışlıkla `0` (backup/`_apply_paket_d.py`: `Default="3"`). `Assign_DirectEsasRetryReset` sayacı 0’a çeker; While `0 < 0` False; post-While `Sequence_HukukSonucYokDirect` `0/0` yazar.

**Düzeltme:** `Default="3"`; girişte `Max<=0` → `KRITIK | DirectRetryKonfigurasyonuGecersiz`; başlangıç log `EsasNoDogrulamaBasladi` (Info); gerçek başarısızlıkta `EsasNoGuvenliFalse` (Warn). `bool_EsasNoGuvenli`/selector/timeout dokunulmadı. Not Ekle `NGetText_3` korundu.

**Not:** `int_PTKatipMaxRetry` ve `int_PTAktarMaxDeneme` da Default=0 (backup’ta 3/2); bu görevde değiştirilmedi.

**Doğrulama:** `python _validate_xaml.py` — 4/4 OK.

---

## 2026-07-16 — Hotfix: int_SatirMaxDeneme Default=0 → 2

**Sorun:** Canlı log `KRITIK: Satir toparlanamadi … Deneme=0/0` → `bool_RobotDevam=False`; ilk satırda While hiç girmiyor.

**Kök neden:** `int_SatirMaxDeneme` Variable Default yanlışlıkla `0` olmuş (Assign yok; Faz 3 ve tüm son çalışan backup’larda `Default="2"`). `int_SatirDenemeSayisi` satır başında 0’a resetleniyor → `0 < 0` False → retry body atlanıyor → kritik dur.

**Düzeltme:** Declaration `Default="2"` geri yüklendi (`_Backups/Main_Yedek_BeforeStabilizasyonFaz2_7.xaml.bak` / `_apply_faz3_retry.py` kanıtı). Not Ekle `NGetText_3` / Target dokunulmadı.

**Doğrulama:** `python _validate_xaml.py` — 4/4 OK. Git repo yok; push yok.

---

## 2026-07-16 — Not Ekle: Classic GetText (Indicate bekliyor)

**Değişiklik:** `checked='true'` precheck/poll kaldırıldı. Unresolved Modern `NGetText_NotMetni` → Classic `ui:GetText` (`GetText_NotMetni`, hedef boş) → `str_NotMetni` → Trim/CRLF → beklenen metin → `If_NotEkleHazir`. Completion gate korunur.

**Manuel:** Studio’da `Get Text_NotMetni` / `Get Text - Not metni (INDICATE TARGET)` → Indicate Target. Selector yazılmadı.

---

## 2026-07-16 — Not Ekle checkbox doğrulama + completion gate

**Sorun:** `NClick_10` sonrası PERF koşulsuz `CheckboxTiklandi`; `UiElementExists_NotEkleHazir` (TimeoutMS=15000) canlıda ~18ms False; Else yalnızca Warn; SatirSonu iş listesi görünür → `EkranTemiz` → `SatirTamamlandi` (İşi Yönlendir olmadan).

**Düzeltme:** Aynı `checked='true'` selector ile precheck → zaten işaretliyse tıklama yok; değilse tek tık + 500ms×6 poll; PERF gerçek `Sonuc`/`ClickYapildi`/`CheckedDogrulandi`. `bool_NotEkleBekleniyor` ile tamamlanma engeli + `While_SatirRetry` deneme artışı. Selector tahmin yok; EVR açık=kirli yok; OCR gate dokunulmadı.

**Doğrulama:** `python _validate_xaml.py` — 4/4 OK; canlı UYAP bekleniyor.

---

## 2026-07-14 — PT PERF log: Secilmedi vs LabelEslesti semantik hatası

**Sorun:** `PTKatipLabelRetryTur | LabelEslesti` ve final `eslesme=True` iken `PTKatipKisiSecimi | Secilmedi` yazıyordu.

**Kök neden:** PERF log `bool_PTKatipSonucSecildi` okuyordu ve çift tık/`Assign_PTKatipSonucOk` **öncesinde** çalışıyordu. `Secildi` = tık başarısı; gerçek hedef doğrulama = `bool_PTKatipLabelEslesme`. Aktar zaten label+sonuç sonrası çalışıyordu (runtime OK).

**Düzeltme:** Aynı IdRef log → `PTKatipHedefDogrulama | Sonuc=LabelEslesti|... | HedefKisiDogrulandi=` + `bool_PTKatipLabelEslesme`. Yeni gate/tık yok.

**Extract Data:** yalnızca analiz; değişiklik yok.

---

## 2026-07-14 — Mazeret fast-skip + OCR/TIF Evrak gate (boş Dosya)

**Sorun 1:** Mazeret satırları ~2.3s `SatirSonuKontrolu` + retry pipeline'ına giriyordu (UI hiç açılmadan).

**Düzeltme 1:** `If_FiltreFastSkip` — mazeret veya (atlanacak ∧ ¬para/tahsilat) ise `bool_SatirTamamlandi=True`; While/SatirSonu çalışmaz. `Continue` yok. PT yolu korunur.

**Sorun 2:** TIF satırında DataRow `Dosya` boş, dosya adı Açıklama'da; Evrak gate snapshot boşken `str_DosyaNo` (OCR esas) ile UI karşılaştırması → false. Önceki PDF snapshot fix doğru çalışıyordu (`IsListesiDosyaOrijinal=(bos)`).

**Düzeltme 2:** Evrak Dosya eşleşmesi OCR gate ile hizalandı (snapshot boşsa Dosya şartı atlanır). `EvrakGate |` tanı logu eklendi.

**Doğrulama:** `python _validate_xaml.py` — kullanıcı canlı UYAP.

---

## 2026-07-14 — OCR yolu: Evrak satır eşleşmesinde yanlış Dosya kimliği

**Sorun:** Canlı UYAP — OCR satırlarında Hukuk esas doğrulaması başarılı; iş listesine dönüşte `Evrak eslesme=False` ve yönlendirme atlanıyor.

**Kök neden:** OCR `str_DosyaNo`'yu esas no ile eziyor; `Assign_EvrakSatirEslesme` beklenen Dosya için `str_DosyaNo`'yu `str_SatirAnahtarDosya`'ya tercih ediyordu → PDF adı ↔ esas no karşılaştırması.

**Düzeltme:** Evrak satır eşleşmesi ve teshis logu `str_SatirAnahtarDosya` öncelikli (boşsa `str_DosyaNo`). Loga `IsListesiDosyaOrijinal` / `HukukEsasNo` eklendi. Kapı (`If_EvrakSatirEslesme`) kaldırılmadı. Direct/PT/selector/timeout/kill switch dokunulmadı.

**Doğrulama:** `python _validate_xaml.py Main.xaml` OK. Canlı UYAP — kullanıcı.

**Dosyalar:** `Main.xaml`, `docs/SAFETY_INVARIANTS.md`, `docs/INCIDENTS.md`

---

## 2026-07-13 — TryCatch.Catches invalid LogMessage (F2-A)

**Sorun:** Studio Validate — `LogMessage` türü `Catch` koleksiyonuna atanamaz (satır ~2919).

**Kök neden:** `_apply_paket_f2a.py` `insert_before_idref(..., "Catch_PTAktarTamam", PERF log)` ile `LogMessage_PerfPTAktarTamam` doğrudan `<TryCatch.Catches>` altına eklendi. Stabilizasyon öncesi yedekte de vardı; son semantic repair değil.

**Düzeltme:** PERF log `TryCatch_PTAktarTamam` kapanışından hemen sonraya taşındı (If.Then içinde, TryCatch kardeşi). Catch yalnızca exception path için kaldı.

**Doğrulama:** `_validate_xaml.py` 4/4 OK (+ Catches child-type kontrolü).

---

## 2026-07-13 — Sequence.Activities (PTAktarimUI) semantic fix

**Sorun:** Studio `XamlDuplicateMemberException: 'Sequence' öğesinde 'Activities' özelliği zaten ayarlandı.`

**Kök neden:** Önceki `If.Then` düzeltmesinde `Assign_PTAktarBaslangic`, `Sequence_PTAktarimUI` içine ViewState property elementinden *önce* taşındı. XAML content property (`Activities`) kesildi → tekrar atanma hatası. Backup'ta yoktu; son If düzeltmesi tanıttı.

**Düzeltme:** ViewState yeniden Sequence'in ilk çocuğu; Assign hemen ardından (çalışma sırası aynı).

**Doğrulama:** `_validate_xaml.py Main.xaml` OK (Sequence interruption + If/While/TryCatch kontrolleri).

**Değişen:** `Main.xaml`, `_validate_xaml.py`

---

## 2026-07-13 — Agent-ready altyapı

**Kapsam:** Dokümantasyon, Cursor rules/skills/hooks, taşınabilir validator. Runtime workflow mantığı değiştirilmedi.

**Oluşturulan:**
- `README.md`, `docs/*` (ARCHITECTURE, WORKFLOW_MAP, SAFETY_INVARIANTS, KNOWN_RISKS, TEST_PLAN, CHANGELOG_AGENT, INCIDENTS)
- `.cursor/rules/` (00-core-safety, 10-uipath-xaml, 20-validation, 30-documentation-sync)
- `.cursor/skills/sanal-katip-xaml-doctor`, `sanal-katip-safety-reviewer`
- `.cursor/hooks.json` + `validate-xaml.ps1` (yerel XAML doğrulama)
- `.cursorindexingignore`
- `_validate_xaml.py` (taşınabilir, tüm XAML)

**Güncellenen:**
- `AGENTS.md` — güvenlik kuralları, yedek politikası, validator, Studio prensibi
- `_validate_main.py` — `_validate_xaml.py` delegasyonu (geriye dönük)

**Doğrulama:**
- `python _validate_xaml.py` — 4/4 OK
- `project.json`, `entry-points.json`, runtime XAML — dokunulmadı

---

## 2026-07-13 — Main.xaml While.Body düzeltmesi

**Sorun:** UiPath Studio — `'While' öğesinde 'Body' özelliği zaten ayarlandı` (`XamlDuplicateMemberException`).

**Kök neden:** `While_SatirRetry` altında `While.Body` içinde üç kardeş aktivite vardı; WF XAML tek child gerektirir.

**Yapılan değişiklik:** `Assign_SatirToplamBaslangic` ve `LogMessage_OlaySatirRetryIterasyon`, `Sequence_SatirRetryBody` içine taşındı. Çalışma sırası korundu.

**Doğrulama:**
- XML well-formed: OK
- Duplicate IdRef: OK

**Değişen dosya:** `Main.xaml`

---

## 2026-07-13 — Main.xaml XML parse düzeltmesi

**Sorun:** `Main.xaml` UiPath Studio'da açılamadı.

**Hata:** `Unexpected end tag. Line 3209, position 3.`

**Kök neden:** Dosya sonunda fazladan `</Activity>` kapanış etiketi.

**Yapılan değişiklik:** Yalnızca fazla `</Activity>` silindi.

**Doğrulama:**
- XML well-formed: OK
- Duplicate IdRef: OK

**Değişen dosya:** `Main.xaml`

**Başka davranış değişikliği yapılmadı.**
