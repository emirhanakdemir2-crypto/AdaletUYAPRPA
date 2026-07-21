---
name: sanal-katip-xaml-doctor
description: >-
  Sanal Katip XAML structural repair for XML parse errors, duplicate IdRef,
  Studio load failures, and malformed While/If structure. Use when Main.xaml
  or helper XAML fails to load, fails _validate_xaml.py XML/IdRef checks, or
  shows XamlDuplicateMemberException. Do not use for normal log text edits,
  docs-only changes, or approved business refactors.
---

# Sanal Katip XAML Doctor

Proje-özel yapısal XAML onarımı.

## Tetik

- XML parse / well-formed hatası
- Duplicate `sap2010:WorkflowViewState.IdRef`
- Studio load / yapısal kırık (`While.Body` çoklu kardeş vb.)
- Malformed XAML kapanış etiketleri

## Tetik değil

- Normal log `Message` metni
- Docs-only değişiklik
- Onaylı küçük business / pure-logic refactor

## Prosedür

1. Hata ve etkilenen dosyayı kaydet
2. Minimum textual repair; serialize/reformat yok
3. `python _validate_xaml.py`
4. Diff ile kapsamı göster
5. Studio Validate Project — manuel; agent çalıştırmaz

## Yasak

- Selector / timeout / retry / kill switch değiştirme
- `Continue` ekleme
- UI child extract (scope kanıtsız)
- Olmayan docs yollarına referans

## Referans

- `AGENTS.md`
- `docs/SAFETY_INVARIANTS.md`
- `.cursor/rules/10-uipath-xaml.mdc`
