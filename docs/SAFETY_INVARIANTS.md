# Güvenlik Değişmezleri (Safety Invariants)

Bu belge, Sanal Katip’te **bilinçli olarak bozulmaması gereken** güvenlik
değişmezlerini tanımlar. Davranış değişikliği yalnız açık onay + doğrulama ile.

**Kanıt kaynakları:** güncel XAML, `AGENTS.md`, `_validate_xaml.py`
**Değil:** agent “başarılı” iddiası, tahmin, canlı UYAP olmadan selector kesinliği.

**Sınıflar**
| Sınıf | Anlam |
|-------|--------|
| Runtime / davranış | Akış çalışırken korunması gereken kapılar ve semantik |
| Yapısal / değişiklik politikası | Kod yapısı veya değişiklik disiplini; tek başına runtime sonucu değildir |

---

## INV-001 — İş listesi kimliği ile hedef hukuk esasının rolleri ayrıdır
**Sınıf:** Runtime / davranış

İş listesi satır kimliği ile hedef hukuk esas kimliği **farklı görev ve
kaynaklara** sahiptir.

- String değerleri bazı senaryolarda aynı görünebilir.
- Eşit görünmeleri, bu iki kaynağın birbirinin yerine kullanılabileceği
  anlamına **gelmez**.
- İş listesi kimliği (`str_SatirAnahtarDosya` vb.) satırı tekrar bulmak /
  satır bağlamı için kullanılır.
- Hukuk UI esas değeri (`str_HukukUiEsasNo` / `str_BeklenenEsasNo` karşılaştırması)
  hedef dosya güvenliği için kullanılır.

**Kanıt IdRef:** `Assign_SatirAnahtarDosya`, `Assign_BeklenenEsasNoDirect`,
`InvokeWorkflowFile_EsasKarsilastirDirect|Ocr|PT`

**İhlal:** İş listesi kimliğini hukuk kapısı yerine kullanmak; hukuk UI esasını
satır anahtarı gibi yeniden yazmak.

---

## INV-002 — `bool_EsasNoGuvenli` kaldırılamaz / gevşetilemez
**Sınıf:** Runtime / davranış · **Güvenlik doğrulaması**

`bool_EsasNoGuvenli`, beklenen esas ile Hukuk UI esasının **güvenli eşitliği**dir.

Üretim (üç yol, aynı karşılaştırma mantığı):

- Child: `Business_EsasNoKarsilastir.xaml`
  (`in_strBeklenenEsasNo` ↔ `in_strHukukUiEsasNo` → `out_boolEsasNoGuvenli`)
- Main Invoke’lar:
  - `InvokeWorkflowFile_EsasKarsilastirDirect`
  - `InvokeWorkflowFile_EsasKarsilastirOcr`
  - `InvokeWorkflowFile_EsasKarsilastirPT`
- Main güvenlik kapıları (kullanım): `If_DirectEsasEslestiRetry`,
  `If_EsasNoEslestiDirect`, `If_EsasNoEslestiOcr`, `If_EsasNoEslestiPT`,
  `If_EvrakYonlendir`, `If_PTEsasNoGuvenli`

Karşılaştırma: `\d{4}/\d+` extract + `StringComparison.Ordinal` eşitlik;
boş/uyumsuz → False. Direct stale mantığı Main’de kalır (child’a taşınmaz).

**İhlal:** Karşılaştırmayı kaldırmak; “yaklaşık eşit”e çevirmek; False’u True’ya
zorlamak; beklenen/UI kaynaklarını karıştırmak; Invoke argüman yönünü ters bağlamak.

> İşlem kapılarında bu boolean’ın **zorunlu kullanımı** → INV-004.

---

## INV-003 — `bool_RobotDevam` / `bool_SatirDongusuDevam` izinsiz değiştirilmez
**Sınıf:** Runtime / davranış · **Kill switch**

### `bool_RobotDevam`
- `False` → kalan satırlar işlenmez (`If_RobotDevamSatir`).
- Güvenle tamamlanamayan satırda retry tükenince:
  `If_SatirTamamlanamadiKritik` → `Assign_RobotDevamFalse`.

**Kanıt IdRef:** `If_RobotDevamSatir`, `Assign_RobotDevamFalse`,
`If_SatirTamamlanamadiKritik`, `LogMessage_RobotDurduSatirAtla`,
`LogMessage_SatirKritikDur`

### `bool_SatirDongusuDevam` (satır-içi Hukuk kesici)

Gerçek semantik:

1. Her `While_SatirRetry` iterasyonunda `Assign_SatirDongusuDevamResetIter`
   flag’i **True** yapar.
2. Cleanup fail / sonuc-yok cleanup dallarında `Assign_SatirDongusuDur*`
   flag’i **False** yapar.
3. Aynı retry turunda sonraki Hukuk işlemleri
   `If_SatirDongusuDevamDirectHukuk` / `…OcrHukuk` / `…PTHukuk` ile **kesilir**.
4. Ardından satır sonu ekran kontrolü, recovery ve satır retry semantiği
   çalışır.
5. Satır güvenle tamamlanırsa (`bool_SatirTamamlandi`) sonraki satıra
   geçilebilir.
6. Güvenle tamamlanamaz ve retry tükenirse → `Assign_RobotDevamFalse`.

**Doğru garanti:** Cleanup fail, **mevcut retry iterasyonunda** sonraki Hukuk
işlemlerini keser. Satır sonu recovery/retry sonucu güvenli tamamlanma
sağlanmadan satır başarıyla tamamlanmış sayılamaz; retry tükenirse robot durur.

**Yanlış garanti (kullanma):** “Cleanup fail olur olmaz sonraki satıra hiçbir
durumda geçilmez.”

**Kanıt IdRef:** `Assign_SatirDongusuDevamResetIter`,
`Assign_SatirDongusuDurDirect|Ocr|PT` (+ SonucYok eşleri),
`If_SatirDongusuDevamDirectHukuk|OcrHukuk|PTHukuk`,
`Sequence_SatirSonuEkranState`, `LogMessage_OlayHukukRecoveryBasladi|Bitti`

**Teknik not / gözlem:** Cleanup Error logları L2 ile gerçek semantiği açıklar:
mevcut retry turunda sonraki Hukuk adımları kesilir; satır sonu kontrolü
recovery/retry sonucunu belirler.

**İhlal:** Fail yolunda False atamasını kaldırmak; ResetIter’i kaldırmak;
False sonrası aynı turda Hukuk’a devam etmek; retry tükenmeden RobotDevam’ı
sessizce True bırakmak.

---

## INV-004 — Yönlendirme / PT aktarımı yalnız esas kapısından
**Sınıf:** Runtime / davranış

`bool_EsasNoGuvenli` (INV-002’de üretilir) gerçek işlem öncesi **zorunlu kapıdır**:

- Evrak: `If_EvrakYonlendir` —
  `bool_SatirIslenebilir AndAlso bool_EsasNoGuvenli`
- PT: `If_PTEsasNoGuvenli` — `bool_EsasNoGuvenli`

**İhlal:** Kapı dışı NClick / yönlendir / aktar; False iken işlem yolu.

---

## INV-005 — Satır tamamlandı ≠ işlem gerçekleşti
**Sınıf:** Runtime / davranış

`bool_SatirTamamlandi` ve `bool_IslemGerceklesti` **aynı kavram değildir**.

`bool_SatirTamamlandi=True` için üç meşru durum:

1. **Gerçek işlem:** Sonuç doğrulanmış; `Assign_SatirTamamlandiOk`
   (`bool_IslemGerceklesti` True olabilir).
2. **Business fast-skip:** `Assign_SatirTamamlandiFiltreFastSkip` +
   operatör logu `Filtre fast skip: … (UI dokunulmadi)`.
   **İşlem gerçekleşti anlamına gelmez** (`bool_IslemGerceklesti` bu yolda
   True set edilmez).
3. **Güvenli hatalı satır atlama (R2B1):** Direct gerçek esas uyuşmazlığı +
   Hukuk cleanup OK adayı (`bool_SatirGuvenliAtlamaAdayi`) + satır sonu final
   kapı. Operatör: `OLAY | Olay=SatirGuvenliAtlandi` ve
   `SatirBitti | Sonuc=GUVENLI_ATLANDI`.
   **Gerçek sonuç birleşimi:** `bool_SatirTamamlandi AndAlso
   bool_SatirGuvenliAtlamaAdayi AndAlso Not bool_IslemGerceklesti`.
   Aday tek başına “atlandı” demek değildir.

**OCR/PT esas kanıt sınıfları (R2B3; skip allowlist genişlemez):**

| Sınıf | Koşul | Davranış |
|-------|--------|----------|
| MATCH | `bool_EsasNoGuvenli=True` (iki taraf geçerli `YYYY/NNN` ve eşit) | Mevcut başarı yolu |
| CONFIRMED_MISMATCH | GetText OK (`bool_HukukUiEsasOkumaBasarili*`) ∧ iki extract dolu ∧ farklı | Mevcut uyuşmazlık cleanup/retry; **Aday=True yok**; R2B1 skip yok |
| READ_FAILED_OR_EMPTY | Catch, boş/geçersiz UI, regex yok, Exists False | Mismatch **sayılmaz**; Aday yok; cleanup + mevcut retry/max STOP |

Boş veya geçersiz Hukuk UI metni **ne CONFIRMED mismatch ne güvenli atlama**dır.

**Kanıt IdRef:** `Assign_IslemGerceklestiYonlendir(+Fail)`,
`Assign_IslemGerceklestiPT`, `Assign_SatirTamamlandiOk`,
`Assign_SatirTamamlandiFiltreFastSkip`, `If_FiltreFastSkip`,
`Assign_SatirGuvenliAtlamaAdayiDirectUyusmaz`, `If_SatirSonuGuvenliAtlama`,
`Assign_SatirTamamlandiGuvenliAtlandi`, `LogMessage_OlaySatirGuvenliAtlandi`,
`LogMessage_OlaySatirBitti`, `If_SatirSonuNotEkleTamam`, `While_SatirRetry`,
`If_OcrSonucVarAmaYanlis`, `If_PTSonucVarAmaYanlis`,
`Sequence_EsasNoOkumaBasarisizOcr|PT`

**İhlal:** Fast-skip veya güvenli atlamayı başarı işlemi saymak; iki bool’u
eşitlemek; yalnız adayı `GUVENLI_ATLANDI` saymak; boş/Catch UI’yi OCR/PT
uyuşmazlık veya R2B1 skip saymak.

---

## INV-006 — Cleanup fail → aynı turda Hukuk kesilir; satır güvenliği dolaylı
**Sınıf:** Runtime / davranış

Cleanup başarısızsa `Assign_SatirDongusuDur*` → `bool_SatirDongusuDevam=False`.
Aynı retry turunda sonraki Hukuk dalları çalışmaz (INV-003).

Satır başarısı ancak satır sonu / recovery / retry ile
`bool_SatirTamamlandi` üzerinden; tükenmede robot durur.
Cleanup fail **tek başına** “sonraki satır kesin yok” garantisi değildir.

R2B1: Cleanup fail veya kirli ekranda güvenli atlama **yapılmaz**.
`bool_SatirGuvenliAtlamaAdayi` her `Sequence_SatirRetryBody` başında False.
Aday=True iken final kapı geçmez ve deneme tükenirse:
`Tamamlandi=False` → `Sonuc=TAMAMLANAMADI` → `Assign_RobotDevamFalse`;
`GUVENLI_ATLANDI` yazılmaz.

**Kanıt IdRef:** INV-003 ile aynı Dur*/If_SatirDongusu* seti;
`LogMessage_HukukCleanupFailDirect|Ocr|PT` (+ SonucYok);
`Assign_SatirGuvenliAtlamaAdayiRetryReset`, `If_SatirSonuGuvenliAtlama`,
`LogMessage_OlaySatirBitti`, `If_SatirTamamlanamadiKritik` —
Error log metinleri INV-003/INV-006 semantiğiyle uyumludur.

---

## INV-007 — Retry üst sınırları (statik varsayılanlar)
**Sınıf:** Runtime / davranış (üst sınır) · **Statik kanıt:** `_validate_xaml.py`

| Değişken | Kontrol |
|----------|---------|
| `int_DirectEsasMaxRetry` | Default = 3 |
| `int_PTKatipMaxRetry` | Default = 3 |
| `int_PTAktarMaxDeneme` | Default = 2 |
| `int_YonlendirMaxDeneme` | Default = 3 |
| `int_SatirMaxDeneme` | Default > 0 |

Statik kontrol ≠ gerçek ekran / retry tükenmesi kanıtı.
Runtime: `While_DirectEsasRetry`, `While_YonlendirStateRetry`,
`While_PTKatipLabelRetry`, `While_SatirRetry`.

---

## INV-008 — Not Ekle / popup state kapısı
**Sınıf:** Runtime / davranış

Yönlendir state retry: Not Ekle açık mı, hata popup, yeniden deneme.
`_validate_xaml.py` belirli Not zincirini statik doğrular; canlı popup’ı kanıtlamaz.

**Kanıt IdRef:** `While_YonlendirStateRetry`,
`UiElementExists_NotEkleYonlendirAcik(+Final)`, `LogMessage_NotEkleHataPopup`

---

## INV-009 — Tek ana UI scope
**Sınıf:** Runtime / davranış (mimari)

Ana UI: `NApplicationCard_1` / ScopeGuid
`d025c0e3-4a8d-4394-b33a-86caed8a219b`. Child’a UI için ScopeIdentifier kanıtı
zorunlu (AGENTS.md).

---

## INV-010 — Continue yok; iş listesi refresh yok
**Sınıf:** Yapısal / değişiklik politikası

- Continue activity yok (`_validate_xaml.py`).
- İş listesi refresh eklenmez (AGENTS.md; script refresh aramaz).

Runtime “hiç refresh olmadı” kanıtı değildir.

---

## INV-011 — Selector tahmini yasak
**Sınıf:** Yapısal / değişiklik politikası

Canlı UYAP / eşdeğer kanıt olmadan selector “kesin doğru” kabul edilmez
(AGENTS.md). Otomatik runtime selector kanıtı değildir.

---

## Doğrulama kapıları

1. `python _validate_xaml.py` — XML, duplicate IdRef, Not zinciri, retry
   defaults, kill switch **isimleri**, Continue yokluğu, SatirSiniflandirma
   Invoke/binding + child UI’sızlık
2. UiPath Studio **Validate Project** (manuel)
3. Canlı UYAP (yalnız kullanıcı; state-changing için ayrıca onay)

Agent “başarılı” demesi doğrulama sayılmaz.
