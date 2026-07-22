# Sanal Katip — Mimari (ARCHITECTURE)

Bu belge mevcut, doğrulanmış proje mimarisinin SSOT’udur.
Davranış değişikliği yetkisi vermez. Güvenlik değişmezleri ve test sınıfları
için:

- [SAFETY_INVARIANTS.md](SAFETY_INVARIANTS.md)
- [TEST_PLAN.md](TEST_PLAN.md)
- Sözleşme: [`AGENTS.md`](../AGENTS.md)

Statik doğrulama SSOT: [`_validate_xaml.py`](../_validate_xaml.py)

---

## 1. Sistem amacı ve sınırı

**Amaç:** UYAP masaüstü istemcisi (`jp2launcher.exe`) iş listesinden satırları
okuyup, uygun satırlarda evrak yönlendirme veya para/tahsilat aktarımını
otomatikleştirmek.

**Sınır:** Kurum masaüstünde çalışan stabil ve öngörülebilir RPA. Kendi kendine
öğrenen / otomatik davranış değiştiren sistem değildir. Publish / Orchestrator /
canlı UYAP state-changing işlem yalnız açık kullanıcı onayı ile.

**Entry:** `project.json` → `main` / `entryPoints` → `Main.xaml`
(`entry-points.json` aynı entry’yi doğrular).

---

## 2. Entry point ve aktif XAML

| Dosya | Rol |
|-------|-----|
| `Main.xaml` | Orkestrasyon, tüm UI, Direct/OCR/PT, Not Ekle / yönlendirme, retry, recovery, robot stop |
| `Business_SatirSiniflandirma.xaml` | Açıklama normalize + satır sınıflandırma (UI yok) |
| `DosyaNo_Ayikla.xaml` | `YYYY/NNN` → yıl / sıra / geçerlilik (UI yok) |
| `Business_EsasNoKarsilastir.xaml` | Beklenen ↔ Hukuk UI esas karşılaştırması (UI yok) |
| `Business_HakimdenKisiye.xaml` | Hakim → hedef kişi + Rükiye filtre (UI yok) |

Aktif set: tam bu beş dosya. Başka `.xaml` workflow aktif değildir.

---

## 3. Main’in sorumlulukları

`Main.xaml` tek UI kartı altında:

1. İş listesi Extract Data → satır döngüsü (`ForEachRow`)
2. Satır sınıflandırma Invoke + filtre / fast-skip
3. Direct veya OCR yolu (işlenebilir satırlar) ya da PT yolu (para/tahsilat)
4. Esas güvenlik kapısı sonrası evrak yönlendirme / PT aktarım UI
5. Not Ekle / yönlendirme state loop
6. Satır sonu ekran kontrolü, recovery, satır retry
7. Kritik tamamlanamama → robot stop (`bool_RobotDevam=False`)
8. OLAY / PERF / KRITIK ve operasyonel Log Message’lar

Child’lar saf business’dir; UI aktivitesi Main’de kalır.

---

## 4. Child workflow sözleşmeleri

### `Business_EsasNoKarsilastir.xaml`

| Yön | Argüman | Tip |
|-----|---------|-----|
| In | `in_strBeklenenEsasNo` | String |
| In | `in_strHukukUiEsasNo` | String |
| Out | `out_boolEsasNoGuvenli` | Boolean |

Mantık: her iki metinden `\d{4}/\d+` extract; Ordinal eşitlik ve boş değil → True.

### `Business_SatirSiniflandirma.xaml`

| Yön | Argüman | Tip |
|-----|---------|-----|
| In | `in_strDosyaHam` | String |
| In | `in_strAciklamaHam` | String |
| Out | `out_strAciklamaNorm` | String |
| Out | `out_boolMazeretSatiri` | Boolean |
| Out | `out_boolParaTahsilat` | Boolean |
| Out | `out_boolBilirkisi` | Boolean |
| Out | `out_boolAciklamaIstisna` | Boolean |
| Out | `out_boolAciklamaAtlanacak` | Boolean |
| Out | `out_boolSatirIslenebilir` | Boolean |
| Out | `out_boolSatirAtlanacak` | Boolean |

Not: `in_strDosyaHam` sözleşmede vardır; child gövdesinde şu an referans edilmez.
Tüm Out’lar child içinde atanır.

### `Business_HakimdenKisiye.xaml`

| Yön | Argüman | Tip |
|-----|---------|-----|
| In | `in_strHakim` | String |
| In | `in_boolDerdest` | Boolean |
| In | `in_strAciklamaNorm` | String |
| Out | `out_strHedefKisi` | String |
| Out | `out_boolKisiSecildi` | Boolean |

Main Invoke yalnız `out_strHedefKisi` bağlar; `out_boolKisiSecildi` bağlı değildir
(mevcut durum; açık görev olmadan değiştirilmez).

### `DosyaNo_Ayikla.xaml`

| Yön | Argüman | Tip |
|-----|---------|-----|
| In | `in_strDosyaNo` | String |
| Out | `out_strDosyaYil` | String |
| Out | `out_strDosyaSira` | String |
| Out | `out_boolGecerli` | Boolean |

---

## 5. Main Invoke ve argument haritası

Dokuz InvokeWorkflowFile:

| IdRef | Workflow | Bağlanan argümanlar |
|-------|----------|---------------------|
| `InvokeWorkflowFile_SatirSiniflandirma` | `Business_SatirSiniflandirma.xaml` | In: `str_DosyaNo`→`in_strDosyaHam`, `str_Aciklama`→`in_strAciklamaHam`; Out: `out_strAciklamaNorm`, `out_boolMazeretSatiri`, `out_boolParaTahsilat`, `out_boolSatirIslenebilir`, `out_boolSatirAtlanacak` |
| `InvokeWorkflowFile_DosyaNoDirect` | `DosyaNo_Ayikla.xaml` | In `str_DosyaNo`; Out yıl/sıra/`bool_DosyaNoGecerli` |
| `InvokeWorkflowFile_DosyaNoOcr` | aynı | aynı |
| `InvokeWorkflowFile_DosyaNoPT` | aynı | aynı |
| `InvokeWorkflowFile_EsasKarsilastirDirect` | `Business_EsasNoKarsilastir.xaml` | In `str_BeklenenEsasNo`, `str_HukukUiEsasNo`; Out `bool_EsasNoGuvenli` |
| `InvokeWorkflowFile_EsasKarsilastirOcr` | aynı | aynı |
| `InvokeWorkflowFile_EsasKarsilastirPT` | aynı | aynı |
| `InvokeWorkflowFile_HakimdenKisiye` | `Business_HakimdenKisiye.xaml` | In hakim / derdest / `str_AciklamaNorm`; Out yalnız `str_HedefKisi` |
| `InvokeWorkflowFile_HakimdenKisiyePT` | aynı | aynı |

**Main bağlamadığı SatirSiniflandirma Out’ları:**
`out_boolBilirkisi`, `out_boolAciklamaIstisna`, `out_boolAciklamaAtlanacak`
(statik validator bu anahtarların Main Invoke’da olmamasını bekler).

---

## 6. Direct / OCR / PT akış özeti

```mermaid
flowchart TD
  A[Extract + ForEach satır] --> B[SatirSiniflandirma]
  B --> C{Filtre fast-skip?}
  C -->|Evet| Z[Satır tamam / UI yok]
  C -->|Hayır| D{RobotDevam?}
  D -->|Hayır| Y[No-op]
  D -->|Evet| E[While_SatirRetry]
  E --> F{SatirIslenebilir?}
  F -->|Evet| G{YYYY/NNN?}
  G -->|Evet| H[Direct + Esas]
  G -->|Hayır| I[OCR + Esas]
  H --> J{EvrakYonlendir: Islenebilir AND EsasGuvenli?}
  I --> J
  J -->|Evet| K[Not Ekle / yönlendir]
  F -->|Hayır| L{ParaTahsilat?}
  L -->|Evet| M[PT + Esas + Aktar]
  L -->|Hayır| N[Atlandı log]
  K --> O[Satır sonu / retry / recovery]
  M --> O
  N --> O
```

**Yapısal seçim:**

- `If_SatirIslenecek` (`bool_SatirIslenebilir`)
  - Then → `If_1` Direct mi (`^\d{4}/\d+$`) → Direct veya OCR
  - Else → `If_ParaTahsilatAktar` → PT veya atlandı
- PERF yol etiketleri: `Direct` / `OCR` / `PT` (`str_PerfYol`)

PT, Direct/OCR ile aynı `If` kolunun üçüncü dalı değildir; semantik olarak üçüncü yoldur.

---

## 7. Satır sınıflandırma ve fast-skip

Sınıflandırma: `Business_SatirSiniflandirma` (veya açıklama kolonu yoksa
Main güvenlik atlama: `bool_SatirAtlanacak=True`, `bool_SatirIslenebilir=False`).

**Fast-skip** — `If_FiltreFastSkip`:

`bool_MazeretSatiri OrElse (bool_SatirAtlanacak AndAlso Not bool_ParaTahsilatSatiri)`

- Then: `bool_SatirTamamlandi=True`, UI’ya dokunulmaz; `While_SatirRetry` atlanır
- Para/tahsilat satırları fast-skip dışındadır (PT yolu açık kalır)

Child `out_boolBilirkisi` üretir. Main bu output’u bağlamaz ve kararlarında
kullanmaz. Main’in aktif kararları bağlı olan `Mazeret`, `ParaTahsilat`,
`SatirIslenebilir` ve `SatirAtlanacak` sonuçlarıyla verilir.

---

## 8. Esas numarası güvenlik kapısı

Üretim: yalnız `Business_EsasNoKarsilastir` → `bool_EsasNoGuvenli`
(Direct / OCR / PT Invoke’ları). Karşılaştırma öncesi Main False’a reset eder.

Kullanım kapıları (örnek IdRef’ler): `If_EsasNoEslestiDirect|Ocr|PT`,
`If_EvrakYonlendir`, `If_PTEsasNoGuvenli`, Direct retry eşleşme kolları.

İş listesi satır kimliği ile hedef hukuk esas kimliği aynı rol değildir.
Ayrıntı: [SAFETY_INVARIANTS.md](SAFETY_INVARIANTS.md) (INV-001, INV-002, INV-004).

---

## 9. Not Ekle / yönlendirme state akışı

Evrak yolu (esas güvenli + işlenebilir) sonrası:

1. Not Ekle checkbox (`NClick_10`) → `bool_NotEkleBekleniyor`
2. `While_YonlendirStateRetry` — koşul:
   `bool_YonlendirRetryDevam AndAlso int_YonlendirDeneme < int_YonlendirMaxDeneme`
3. State gövdesi (özet):
   - A: kişi/yönlendirme ekranı açık → retry dur
   - B: Not Ekle hata popup → Tamam + checkbox yeniden
   - C: İşi Yönlendir tık (`NClick_11`)
   - D: bilinmeyen ekran → stop + retry sebebi
4. Final Exists → HakimdenKisiye → kişi seçimi kapısı
5. Opsiyonel Evet popup + ortak sonuç doğrulama → `bool_IslemGerceklesti`

Korunan bayraklar: `bool_NotEkleBekleniyor`, `bool_YonlendirmeEkraniAcik`,
`bool_IslemGerceklesti`, `bool_SatirTamamlandi`. Ayrıntı: SAFETY INV-005 / INV-008.

---

## 10. Satır retry, recovery ve robot stop

| Mekanizma | Özet |
|-----------|------|
| `While_SatirRetry` | `Not bool_SatirTamamlandi AndAlso int_SatirDenemeSayisi < int_SatirMaxDeneme` |
| İç retry’ler | Direct esas, PT kâtip label, Not/yönlendir state |
| Satır sonu | Ekran temiz + `Not bool_NotEkleBekleniyor` + `bool_IslemGerceklesti` → tamam |
| Recovery | Kirli + Hukuk açık → `Sequence_RecoveryHukukFaz3` |
| `bool_SatirDongusuDevam` | Aynı satırda Hukuk devam kesici |
| `bool_RobotDevam` | Kritik tamamlanamama sonrası False; sonraki satırlar no-op |

`Continue` activity yoktur. İş listesi refresh eklenmez.
Ayrıntı: SAFETY INV-003, INV-006, INV-007, INV-010.

---

## 11. Tek NApplicationCard UI scope

- IdRef: `NApplicationCard_1`
- ScopeGuid / ScopeIdentifier: `d025c0e3-4a8d-4394-b33a-86caed8a219b`
- Hedef süreç: UYAP / `jp2launcher.exe` (SunAwtFrame)

Gerekçesiz ScopeIdentifier değişikliği yapılmaz. SAFETY INV-009.

---

## 12. Neden UI Main’de kalıyor?

Mevcut karar (hedef mimari değil, mevcut durum):

- Tek modern Application Card scope güvenilir şekilde Main’de tutuluyor
- Parent scope kanıtı olmadan UI child’a taşınmaz
- Pure-business child’lar UI’sız kalır; validator child UI aktivitelerini reddeder
- Bu belge UI extract’i “mevcut mimari” olarak sunmaz

---

## 13. Log kategorileri

Mesaj boru önekleri (Main `LogMessage`):

| Önek | Anlam | Tipik Level |
|------|--------|-------------|
| `OLAY \| Olay=…` | İş akışı olayları | Info; bazıları Warn |
| `PERF \| BlokAdi=… \| SureMs=… \| Yol=…` | Blok süresi / yol | Info; satır retry başlangıcı Warn |
| `KRITIK \| …` | Yapılandırma / tamamlanamama kritikleri | Error |

Ayrıca serbest metinli `Log - …` operasyonel mesajlar (Info / Warn / Error) vardır.
UiPath `Level` alanındaki Warn / Error, mesaj önekinden ayrıdır.

---

## 14. Validation katmanları

| Katman | Ne | Kim |
|--------|----|-----|
| Statik SSOT | `python _validate_xaml.py` — XML, IdRef, script zincirleri | Agent / hook / yerel |
| Studio | Validate Project, expression, package | Kullanıcı / kurum PC |
| Canlı UYAP | Davranış / UI / güvenlik gözlem veya state-changing | Yalnız kullanıcı onayı |

Statik geçiş Studio veya canlı geçiş demek değildir.
Prosedür sınıfları: [TEST_PLAN.md](TEST_PLAN.md).

---

## 15. Değişiklik sınırları ve extension kuralları

**Korunur (açık onay + doğrulama olmadan değişmez):**

- Esas kapısı, kill switch anlamları, Continue yasağı, refresh yasağı
- Direct / OCR / PT semantiği, Not Ekle state loop, retry defaults / timeout’lar
- Tek UI scope; UI’nın Main’de kalması
- `project.json` / `entry-points.json` (açık görev olmadan)

**Extension kuralları:**

1. Önce salt okunur plan; sonra onay; küçük tek amaçlı paket
2. Yeni UI child extract varsayılan hedef değildir; parent scope kanıtı şart
3. Yeni business child UI’sız kalır; Invoke argümanları validator + AGENTS ile hizalanır
4. Mimari / sözleşme değişince bu belge + `AGENTS.md` senkronlanır
5. Büyük yeniden yazım / REFramework migrasyonu bu mimarinin parçası değildir
6. Stage / commit / push ayrı açık istek ister

İlgili kurallar: `.cursor/rules/00-core-safety.mdc`, `10-uipath-xaml.mdc`,
`20-validation.mdc`, `30-documentation-sync.mdc`.
