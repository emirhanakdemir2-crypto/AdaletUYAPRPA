# Sanal Katip — Agent Rehberi

## Amaç

UYAP (`jp2launcher.exe`) iş listesinden satırları okuyup evrak yönlendirme /
aktarımını otomatikleştiren **stabil, güvenli ve öngörülebilir** UiPath RPA.

Hedef değildir: kendi kendine öğrenme, otomatik davranış değiştiren gözlem
sistemleri veya onaysız yayın/deploy.

Entry point: `project.json` → `Main.xaml`.

## Aktif workflow’lar

| Dosya | Sorumluluk |
|-------|------------|
| `Main.xaml` | Orkestrasyon, tüm UI, Direct/OCR/PT, Not Ekle / yönlendirme, retry, recovery |
| `Business_EsasNoKarsilastir.xaml` | Saf business: beklenen ↔ Hukuk UI esas numarası karşılaştırma (UI yok) |
| `Business_SatirSiniflandirma.xaml` | Saf business: açıklama normalize + mazeret/para/bilirkişi sınıflandırma (UI yok) |
| `Business_HakimdenKisiye.xaml` | Hakim → hedef kişi + Rükiye filtre (UI yok) |
| `DosyaNo_Ayikla.xaml` | `YYYY/NNN` → yıl / sıra / geçerlilik |
| `Logla.xaml` | Orphan log sarmalayıcı; Main’den Invoke edilmez |

### Business_EsasNoKarsilastir sözleşmesi

- In (2): `in_strBeklenenEsasNo`, `in_strHukukUiEsasNo`
- Out bool (1): `out_boolEsasNoGuvenli`
- UI’sız pure-business; Main Direct/OCR/PT yollarından üç kez Invoke edilir.

### Business_SatirSiniflandirma sözleşmesi

- In (2): `in_strDosyaHam`, `in_strAciklamaHam`
- Out string (1): `out_strAciklamaNorm`
- Out bool (7): `out_boolMazeretSatiri`, `out_boolParaTahsilat`, `out_boolBilirkisi`,
  `out_boolAciklamaIstisna`, `out_boolAciklamaAtlanacak`, `out_boolSatirIslenebilir`,
  `out_boolSatirAtlanacak`

### Business_HakimdenKisiye notu

Child `out_boolKisiSecildi` tanımlıdır; Main Invoke şu an yalnızca
`out_strHedefKisi` bağlar. Bu mevcut durumdur; açık görev olmadan
argüman sözleşmesi değiştirilmez.

## UI scope

- Tek modern UI kartı: `NApplicationCard_1`
- ScopeGuid / ScopeIdentifier: `d025c0e3-4a8d-4394-b33a-86caed8a219b`
- UI aktiviteleri (Click, TypeInto, Exists, OCR, Extract vb.) **Main içinde** kalır.
- Parent scope güvenliği kanıtlanmadan UI child workflow’a taşınmaz.
- `ScopeIdentifier` gerekçesiz değiştirilmez.

## Güvenlik ve tamamlanma

Korunan değişkenler (anlam gevşetilmez, izinsiz kaldırılmaz):

- `bool_EsasNoGuvenli`
- `bool_RobotDevam`
- `bool_SatirDongusuDevam`
- `bool_IslemGerceklesti`
- `bool_SatirTamamlandi`
- `bool_NotEkleBekleniyor`
- `bool_YonlendirmeEkraniAcik`

Kurallar:

- Yanlış **hedef hukuk esas** dosyasına yönlendirme yapılmamalı.
- İş listesi “Gönderen Dosya No” ile hedef hukuk esas numarası aynı kimlik değildir.
- OCR / manuel seçilen hedef esas yalnızca Hukuk UI’da okunan hedef esas ile
  karşılaştırılır.
- `Continue` activity eklenmez.
- İş listesi refresh davranışı eklenmez.
- Selector tahmin edilmez; canlı UYAP doğrulaması olmadan selector kesin doğru
  kabul edilmez.
- `project.json` / `entry-points.json` açık görev olmadan değiştirilmez.
- Kullanıcı onayı olmadan publish / deploy / Orchestrator / UYAP’ta
  state-changing işlem yapılmaz.

## Yol semantiği (korunur)

- Direct / OCR / PT yol seçimi ve anlamı.
- Direct esas retry, PT katip retry ve satır retry semantiği.
- Not Ekle state loop (`While_YonlendirStateRetry` ve ilgili ekran kapıları).
- Opsiyonel Evet popup + ortak sonuç doğrulama (`bool_IslemGerceklesti`).
- Retry sayıları ve timeout/Delay değerleri — açık görev + onay olmadan değiştirilmez.

Açık görevin kapsamı dışındaki runtime sorunları kendiliğinden iş kapsamına
alınmaz; yalnızca raporlanır.

## Değişiklik disiplini

1. Önce salt okunur analiz / plan.
2. Kullanıcı onayı.
3. Tek amaçlı, küçük paket uygulama.
4. Commit yalnızca açık istek ile; push ayrı açık istek ile.

Yetki sınırları:

- Bir paketi uygulama onayı stage, commit veya push yetkisi vermez.
- Stage/commit yalnızca açık istekle yapılır.
- Push ayrıca ve ayrı açık onay gerektirir.
- `git reset --hard`, `git checkout --` veya eşdeğer geri alma / destructive
  Git işlemleri açık kullanıcı onayı olmadan çalıştırılmaz.

Ek:

- Minimum metin diff; toplu XAML reformat / serialize yok.
- Küçük bug fix ile büyük refactor birleştirilmez.
- Untracked `_apply_*` / `_diagnose_*` / `_verify_*` helper’lara dokunulmaz
  (silme, düzenleme, stage yok) — açık görev olmadıkça.
- Ad-hoc `.bak` veya `_Backups/` oluşturulmaz; açık istek yoksa Git esas alınır.
- Mevcut `.bak` dosyalarına dokunulmaz.

## Doğrulama kapıları

Statik SSOT: `python _validate_xaml.py`

- XML parse, duplicate IdRef ve proje scriptinin tanımladığı zincir kontrolleri.
- `_validate_main.py` legacy’dir; normal doğrulamada kullanılmaz.

XAML değişikliğinde ayrıca kontrol et / raporla:

- ErrorActivity = 0
- Duplicate IdRef yok
- Duplicate / dengesiz `If.Then` / `If.Else` yok

Ayrı kapılar (agent “geçti” diyemez):

- UiPath Studio **Validate Project** — manuel, kurum PC
- Canlı UYAP — davranış veya UI etkileyen değişikliklerde kullanıcı çalıştırır

Agent Studio Validate veya canlı testi çalıştırmadıysa raporda açıkça
“yapılmadı” yazar; yapılmış gibi göstermez.

## Dokümantasyon

Yalnız gerçekten mevcut dosyalara referans ver:

- `project.json`, aktif XAML’ler, `_validate_xaml.py`
- `docs/CHANGELOG_AGENT.md`, `docs/INCIDENTS.md`, `docs/SAFETY_INVARIANTS.md`, `docs/TEST_PLAN.md`
- Ayrıntılı geçmiş için `PROJECT_AGENT_NOTES.md` (varsa)

Eksik varsayılan docs yollarına (`ARCHITECTURE` vb.)
referans verme. Geçici branch/commit/log sayıları `AGENTS.md`’ye yazılmaz;
changelog / plan / sohbet devrine aittir.

## Yerel Cursor altyapısı

`.cursor/rules` ve `.cursor/skills` proje ile version-control altında taşınır.
`AGENTS.md` temel sözleşmedir; rules/skills bunu tamamlar. Aynı metinler
birbirine kopyalanmaz. `.cursor/hooks` version-control altında taşınabilir;
`afterFileEdit` sonrası yalnız `.xaml` için `python _validate_xaml.py`
çalıştırır (advisory, fail-open; config/validator hataları Hooks’ta exit 1
olarak görünür, edit geri alınmaz). Bu kapı Studio Validate veya canlı UYAP
yerine geçmez.
