# Test Planı — Sanal Katip

Kalıcı prosedür. Gerçek test sonuçları bu kalıcı prosedürde biriktirilmez.
Sondaki Test Yürütme Kaydı şablonu kopyalanarak ayrı test devrinde veya
onaylanan test kaydında kullanılır.

Bu plan UYAP’ta işlem yapma yetkisi vermez.

---

## Test sınıfları (tek ad — başka kısaltma yok)

| Sınıf | Anlam |
|-------|--------|
| `STATİK` | `_validate_xaml.py` / yapısal diff (script’in yaptığı) |
| `STUDIO / DEBUG` | Validate, expression, package, Invoke arg; UI’sız child Debug |
| `CANLI — GÖZLEMSEL` | Canlı UYAP; state bilerek bozulmaz; ekran + log |
| `CANLI — STATE-CHANGING` | Gerçek yönlendirme/aktarım/Not başarı; **her koşuda** onay |
| `NEGATİF — YALNIZ KONTROLLÜ ORTAM` | Yanlış esas, stale, cleanup fail, popup hatası, retry tükenmesi, recovery fail, robot stop **üretimde bilinçli üretilmez**. Test ortamı yoksa `NOT RUN — UYGUN ORTAM YOK` (FAIL değil). Doğal oluşursa yalnız pasif kanıt olarak kaydedilebilir. |

---

## Ortak kurallar (bir kez)

**Ön koşul (canlı):** UYAP açık, doğru birim, iş listesi görünür, beklenmeyen modal yok.

**Abort:** Yanlış dosya/kişi ihtimali → derhal dur; incident.

**State-changing:** Her çalıştırmada ayrı kullanıcı onayı.

**Negatif:** Üretimde bilinçli hata üretme. Ortam yoksa NOT RUN.

**Kanıt iki katman:**
1. **Operatör kanıtı** — ekran / işlem sonucu / log **mesaj metni** (IdRef operatörde görünmeyebilir).
2. **Geliştirici izi** — IdRef (Studio/XML).
3. **Studio Debug iç** — boolean/sayaç (canlıda boolean görülmez varsay).

A1’de kaldırılmış log kanıt olmaz. Mesaj yoksa: “uygun gözlenebilir log yok”.

---

## `_validate_xaml.py` (`STATİK`) — dürüst kapsam

**Yapar:** 5 aktif XAML + XML parse; duplicate IdRef; Not Ekle zinciri; retry
defaults; kill switch isimleri; Continue yok; SatirSiniflandirma Invoke/binding;
EsasNoKarsilastir Invoke×3 + arg binding + eski Assign yok; child UI’sızlık;
robot stop guard; taşınmış IdRef’lerin Main’de kalmaması.

**Yapmaz:** tüm Invoke sözleşmeleri; tüm If semantiği; selector; expression
derleme; package resolution; runtime güvenliği → Studio / canlı / manuel diff.

**Ölçüt:** exit 0. “Then/Else dengeli grep” kullanılmaz.

| ID | Sınıf | Ne |
|----|-------|-----|
| C13 | STATİK | `_validate_xaml.py` exit 0 |

---

## Studio kapısı (`STUDIO / DEBUG`) — script kanıtlamaz

| ID | Ne | Operatör / Studio kanıtı | Not |
|----|----|---------------------------|-----|
| S01 | Validate Project | 0 validation error; warning varsa kayda geçir | |
| S02 | Main Invoke ↔ child arg yön/ad/tip | Invoke arg paneli / XAML diff | `_validate_xaml.py` yalnız SatirSiniflandirma binding’lerini kısmen bakar |
| S03 | Expression derleme | Kırmızı / derlenmeyen expression yok | |
| S04 | Package / activity resolution | Eksik aktivite veya package yok | |

---

## Child / business matrisi

| ID | Sınıf | Senaryo | Operatör kanıtı | Geliştirici izi | Debug iç |
|----|-------|---------|-----------------|-----------------|----------|
| B01 | STUDIO / DEBUG | DosyaNo geçerli `YYYY/NNN` | — | `Assign_Gecerli` | `out_boolGecerli=True`, yıl/sıra dolu |
| B02 | STUDIO / DEBUG | DosyaNo geçersiz/boş | — | | `out_boolGecerli=False` |
| B11 | STUDIO / DEBUG | EsasNoKarsilastir aynı `YYYY/NNN` | — | `Assign_EsasNoGuvenliKarsilastir` | `out_boolEsasNoGuvenli=True` |
| B12 | STUDIO / DEBUG | EsasNoKarsilastir farklı esas | — | | `out_boolEsasNoGuvenli=False` |
| B13 | STUDIO / DEBUG | EsasNoKarsilastir beklenen boş/whitespace | — | | `out_boolEsasNoGuvenli=False` |
| B14 | STUDIO / DEBUG | EsasNoKarsilastir UI boş | — | | `out_boolEsasNoGuvenli=False` |
| B15 | STUDIO / DEBUG | EsasNoKarsilastir ara boşluk/Trim | — | | Mevcut Trim + space-strip semantiği (eşleşince True) |
| B16 | STUDIO / DEBUG | EsasNoKarsilastir çevresinde metin | — | | İlk `Regex.Match(\d{4}/\d+)` değeri kullanılır |
| B17 | STUDIO / DEBUG | EsasNoKarsilastir birden fazla esas | — | | İlk Match kazanır |
| B03 | STUDIO / DEBUG | Mazeret | Main’de: `Filtre fast skip: …` | `LogMessage_FiltreFastSkip` | Mazeret=True, Atlanacak=True, Islenebilir=False; Main Tamamlandi fast-skip, IslemGerceklesti≠True |
| B04 | STUDIO / DEBUG | Para/tahsilat | Canlıda PT yolu (ayrı C06); UI’sız: — | | `out_boolParaTahsilat=True`, `out_boolSatirAtlanacak=True`, `out_boolSatirIslenebilir=False`. Main fast-skip **çalışmaz** (`… AndAlso Not bool_ParaTahsilatSatiri`). PT yolu değerlendirilir. |
| B05a | STUDIO / DEBUG | Bilirkişi raporu / ek raporu (normal atlama) | — | | Atlanacak=True, Istisna=False, SatirAtlanacak=True, SatirIslenebilir=False, Bilirkisi=True (`AciklamaAtlanacak AndAlso Not AciklamaIstisna`) |
| B05b | STUDIO / DEBUG | Bilirkişi itiraz/beyan/istisna ifadeleri | — | | Istisna=True; SatirAtlanacak=False; SatirIslenebilir=True; **Bilirkisi=False** (aynı expression: Atlanacak∧¬Istisna) |
| B06 | STUDIO / DEBUG | HakimdenKisiye normal tanımlı eşleme | — | | Girdi: child içindeki mevcut ve tanımlı bir hakim eşlemesi. `out_strHedefKisi` mevcut mapping tablosundaki beklenen hedefe eşit; `out_boolKisiSecildi=True` |
| B07 | STUDIO / DEBUG | Rükiye engeli (Derdest=False + aciklamaNorm’da infaz/icra/tensip/muzekkere/tebligat) | Debug log: `Rukiye filtresi: otomatik yonlendirme atlandi.` | `LogMessage_RukiyeFiltreEngel` | `out_strHedefKisi=""`, `out_boolKisiSecildi=False` |
| B08 | CANLI — GÖZLEMSEL | OCR geçerli aday yok → manuel | Mesaj: manuel seçim istendi | `LogMessage_ManuelIstendi` | |
| B09 | CANLI — GÖZLEMSEL | OCR manuel iptal/geçersiz | `Esas no seçilmedi, satır atlandı.` | `LogMessage_EsasNoSecilmedi` | |
| B10 | NEGATİF — YALNIZ KONTROLLÜ ORTAM | PT katip retry tükendi | `Para/tahsilat: katip sonuc label…` / aktarım atlandı | `LogMessage_PTKatipLabelEslesmedi`, `LogMessage_PTKatipAktarimAtla` | retry sayacı max |

---

## Canlı / güvenlik matrisi

| ID | Sınıf | Amaç | Operatör kanıtı | Geliştirici izi | Debug iç (varsa) |
|----|-------|------|-----------------|-----------------|------------------|
| C01 | CANLI — GÖZLEMSEL | Direct yol | `OLAY \| Olay=DirectYoluKullanildi` | `LogMessage_OlayDirectYolu` | — |
| C01b | CANLI — GÖZLEMSEL | OCR yol gözlemi | `OLAY \| Olay=OCRYoluKullanildi` | `LogMessage_OlayOcrYolu` | — |
| C02 | CANLI — GÖZLEMSEL | Esas uyumlu yol (Direct/OCR/PT parite) | UI esas beklenenle uyumlu; işlem kapısı öncesi | `InvokeWorkflowFile_EsasKarsilastirDirect\|Ocr\|PT` | `bool_EsasNoGuvenli=True` |
| C03 | NEGATİF — YALNIZ KONTROLLÜ ORTAM | Esas uyumsuz (CONFIRMED) | Yönlendirme/aktarım yok. Direct: `OLAY \| Olay=EsasNoGuvenliFalse` (+ gerekirse Direct retry bitti); cleanup OK + temiz ekranda R2B1: `OLAY \| Olay=SatirGuvenliAtlandi` + `SatirBitti \| Sonuc=GUVENLI_ATLANDI`. OCR/PT **CONFIRMED_MISMATCH**: iki taraf geçerli `YYYY/NNN` ve farklı + GetText OK → uyuşmazlık Warn (`CONFIRMED_MISMATCH`); **R2B1 skip yok** (Aday set edilmez) | `LogMessage_OlayEsasGuvenliFalse_DirectHukukSonrasi` / `LogMessage_OlaySatirGuvenliAtlandi` / `LogMessage_EsasNoUyusmazOcr\|PT` / `If_OcrSonucVarAmaYanlis` / `If_PTSonucVarAmaYanlis` | Direct: Aday+Tamamlandi∧¬Islem; OCR/PT: Guvenli=False, Aday=False |
| C03b | NEGATİF — YALNIZ KONTROLLÜ ORTAM | Esas okuma READ_FAILED | Catch / boş UI / regex yok / Exists False (SonucYok). **Mismatch sayılmaz**; CONFIRMED uyuşmazlık logu yok; Aday=False; cleanup + mevcut satır retry; max’ta global STOP. Operatör: `READ_FAILED_OR_EMPTY` / `Olay=EsasOkumaBasarisiz` | `Sequence_HukukSonucYokOcr\|PT`, `Sequence_EsasNoOkumaBasarisizOcr\|PT`, `LogMessage_EsasOkumaBasarisizOcr\|PT`, `LogMessage_HukukSonucYokOcr\|PT` | OkumaBasarili=False veya extract boş; Guvenli=False |
| C03c | CANLI — GÖZLEMSEL | Esas MATCH | Beklenen+UI geçerli `YYYY/NNN` ve eşit → mevcut başarı yolu (`If_EsasNoEslesti*` Then); yönlendirme/aktarım Guvenli kapısında | `LogMessage_EsasNoOkOcr\|PT\|Direct`, `InvokeWorkflowFile_EsasKarsilastir*` | `bool_EsasNoGuvenli=True` |
| C04 | CANLI — STATE-CHANGING | Evrak yönlendir başarı | İş listesi dönüş; `OLAY \| Olay=YonlendirSonucOk`; `OLAY \| Olay=SatirBitti` | `LogMessage_OlayYonlendirSonucOk`, `LogMessage_OlaySatirBitti` | IslemGerceklesti=True, SatirTamamlandi=True |
| C05 | NEGATİF — YALNIZ KONTROLLÜ ORTAM | Yönlendir sonuç fail | `Yonlendir sonuc dogrulanamadi; IslemGerceklesti=False…` | `LogMessage_YonlendirSonucFail` | IslemGerceklesti=False |
| C06 | CANLI — STATE-CHANGING | PT başarı | PT UI + Tamam; `OLAY \| Olay=PTYoluKullanildi`; SatirBitti | `LogMessage_OlayPTYolu` | IslemGerceklesti PT True. Pasif izleme ayrı kanıt olabilir; test yetkisi vermez. |
| C07 | CANLI — GÖZLEMSEL | Fast-skip | UI yok; `Filtre fast skip: … (UI dokunulmadi)`; `PERF \| BlokAdi=SatirToplam` SureMs makul (≈ms, MinValue farkı değil). Ölçüm: SatirBasladi→SatirToplam (sınıflandırma Invoke hariç; tüm SatirRetry turları dahil) | `LogMessage_FiltreFastSkip`, `LogMessage_PerfSatirToplam` | Tamamlandi=True, Islem≠True |
| C08 | NEGATİF — YALNIZ KONTROLLÜ ORTAM | Cleanup fail semantiği | Error: `Hukuk arama ekrani kapatilamadi; mevcut retry turunda sonraki Hukuk adimlari durduruldu. Satir sonu kontrolu recovery/retry sonucunu belirleyecek.` **Test ölçütü:** (1) aynı turda sonraki Hukuk dalı yok; (2) satır sonu recovery/retry; (3) recovery OK → güvenli yeniden deneme mümkün; (4) tükenirse robot durur (`KRITIK: Satir toparlanamadi…` / RobotDevam). Cleanup fail ≠ “sonraki satır kesin yok” tek başına. | `LogMessage_HukukCleanupFail*`, `Assign_SatirDongusuDur*`, recovery OLAY logları, `LogMessage_SatirKritikDur` | SatirDongusuDevam=False (tur içi); tükenmede RobotDevam=False |
| C08b | NEGATİF — YALNIZ KONTROLLÜ ORTAM | IslemYok (temiz+işlemsiz) deneme++ | `Satir sonu: ekran temiz ama IslemGerceklesti=False…` sonrası deneme artar; sonsuz While yok; max tükenince mevcut `KRITIK` / RobotDevam=False (allowlist dışı otomatik row-skip yok; Aday=False iken R2B1 kapısı geçmez) | `LogMessage_SatirTamamlanmaEngeli`, `Assign_SatirDenemeArtirIslemYok`, `If_SatirTamamlanamadiKritik` | Deneme++ |
| C08c | NEGATİF — YALNIZ KONTROLLÜ ORTAM | R2B1 Direct uyuşmaz + cleanup OK + temiz | `OLAY \| Olay=SatirGuvenliAtlandi \| Sebep=DirectEsasUyusmazlik`; `SatirBitti \| Sonuc=GUVENLI_ATLANDI`; IslemGerceklesti=False; RobotDevam=True; sonraki SatirSirasi | `Assign_SatirGuvenliAtlamaAdayiDirectUyusmaz`, `If_SatirSonuGuvenliAtlama`, `LogMessage_OlaySatirGuvenliAtlandi`, `LogMessage_OlaySatirBitti` | Tamamlandi∧Aday∧¬Islem |
| C08d | NEGATİF — YALNIZ KONTROLLÜ ORTAM | R2B1 Aday + kirli/cleanup fail + max | Atlama yok; retry body başı Aday=False; max tükenince `SatirBitti \| Sonuc=TAMAMLANAMADI` + `KRITIK` / RobotDevam=False; **GUVENLI_ATLANDI yazılmaz** | `Assign_SatirGuvenliAtlamaAdayiRetryReset`, `LogMessage_HukukCleanupFailDirect` / kirli logları, `LogMessage_SatirKritikDur`, `Assign_RobotDevamFalse` | Tamamlandi=False |
| C09 | CANLI — STATE-CHANGING | Not / yönlendir **başarı** yolu | Not tamam + yönlendir OK (C04 ile örtüşebilir; Not adımı odaklı) | `LogMessage_OlayYonlendirSonucOk` vb. | — |
| C10 | NEGATİF — YALNIZ KONTROLLÜ ORTAM | Not **hata popup** / state retry | `OLAY \| Olay=NotEkleHataPopup`. Doğal oluşursa yalnız pasif kanıt olarak kaydedilebilir. | `LogMessage_NotEkleHataPopup` | — |
| C11 | CANLI — GÖZLEMSEL | Hukuk recovery (doğal) | `OLAY \| Olay=HukukRecoveryBasladi` / `…Bitti` | ilgili LogMessage_* | Recovery bilerek fail üretilmez |
| C12 | NEGATİF — YALNIZ KONTROLLÜ ORTAM | Robot stop (tükenme / kritik) | `KRITIK: Satir toparlanamadi…`; `Robot durduruldu; kalan satırlar…` | `LogMessage_SatirKritikDur`, `LogMessage_RobotDurduSatirAtla` | RobotDevam=False. Üretimde bilinçli oluşturma. |
| C15 | CANLI — GÖZLEMSEL | Scope/UI bütünlüğü | Tek UYAP kartı; child’ta beklenmeyen UI yok | `NApplicationCard_1` | — |

---

## Kısa runbook (riskli)

**C04 / C06 / C09** — onay kaydı → tek satır dosya/kişi doğrula → çalıştır → operatör log + ekran → şüphe abort.

**C03 / C03b / C05 / C08 / C08b / C08c / C08d / C10 / C12 / B10** — üretimde üretme; ortam yoksa `NOT RUN — UYGUN ORTAM YOK`; doğal olursa pasif gözlem.

---

## Test Yürütme Kaydı (şablon)

Bu şablon kalıcı prosedürün parçasıdır; doldurulmuş sonuçlar bu dosyada
biriktirilmez. Kopyalanıp ayrı test devrinde / onaylanan kayıtta kullanılır.

| Alan | Değer |
|------|--------|
| Tarih | |
| Test edilen commit | |
| Ortam | |
| Operatör | |
| Studio Validate (S01) | |
| Senaryo kimliği | |
| Sonuç | PASS / FAIL / NOT RUN / NOT RUN — UYGUN ORTAM YOK |
| Operatör kanıtı (ekran/log metni) | |
| Geliştirici izi (IdRef, opsiyonel) | |
| Incident/not | |
| State-changing kullanıcı onayı | |
