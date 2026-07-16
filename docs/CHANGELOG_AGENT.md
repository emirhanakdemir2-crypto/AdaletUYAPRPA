# Agent Changelog — Sanal Katip

Agent ve altyapı değişiklikleri. Runtime XAML mantığı değişiklikleri ayrıca kullanıcı onayı ile kaydedilir.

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
