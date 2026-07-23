# -*- coding: utf-8 -*-
"""Portable XAML validation for active project workflows."""
from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ACTIVE = [
    ROOT / "Main.xaml",
    ROOT / "Business_EsasNoKarsilastir.xaml",
    ROOT / "Business_HakimdenKisiye.xaml",
    ROOT / "Business_SatirSiniflandirma.xaml",
    ROOT / "DosyaNo_Ayikla.xaml",
]


def validate_file(path: Path) -> list[str]:
    errors: list[str] = []
    if not path.exists():
        return [f"missing file: {path.name}"]

    raw = path.read_text(encoding="utf-8")
    try:
        ET.parse(path)
    except ET.ParseError as exc:
        errors.append(f"XML parse error: {exc}")

    ids = re.findall(r'sap2010:WorkflowViewState\.IdRef="([^"]+)"', raw)
    dups = sorted(k for k, v in Counter(ids).items() if v > 1)
    if dups:
        errors.append(f"duplicate IdRef: {', '.join(dups[:20])}")

    # While must have a single body child activity (Sequence/If/...)
    for m in re.finditer(r"<While\b[^>]*>(.*?)</While>", raw, flags=re.S):
        body = m.group(1).strip()
        # tolerate While.Body wrapper or direct single child
        if body.startswith("<While.Body>"):
            inner = re.search(r"<While\.Body>(.*?)</While\.Body>", body, flags=re.S)
            if not inner:
                errors.append("While.Body malformed")
                continue
            kids = re.findall(r"<([A-Za-z0-9:_]+)\b", inner.group(1))
            kids = [k for k in kids if not k.endswith(".Body") and k not in {"sap:WorkflowViewStateService.ViewState", "scg:Dictionary", "x:Boolean", "x:String"}]
            # rough: count top-level activity-like tags is hard; skip deep parse
        # Sequence interruption: multiple siblings under While without wrapper historically broken
        # Detect classic anti-pattern: While > Assign + Sequence siblings
        open_tags = re.findall(
            r"<(Assign|Sequence|If|Delay|ui:LogMessage|uix:NClick|uix:NGetText|While|TryCatch)\b",
            body,
        )
        # only flag if first-level looks like multiple Assign/Sequence before nested close — lightweight check elsewhere

    if path.name == "Main.xaml":
        # Not Ekle lifecycle (single state loop; GetText yok)
        for needle in [
            'IdRef="NClick_10"',
            'IdRef="NClick_11"',
            'IdRef="While_YonlendirStateRetry"',
            'IdRef="UiElementExists_NotEkleYonlendirAcik"',
            'IdRef="UiElementExists_NotEkleHataPopup"',
            'IdRef="UiElementExists_IsiYonlendirButon"',
            'IdRef="UiElementExists_NotEkleYonlendirAcikFinal"',
            'IdRef="NClick_NotEkleHataTamam"',
            'IdRef="NClick_NotEkleCheckboxYeniden"',
            'IdRef="If_YonlendirmeEkraniDevam"',
            'IdRef="If_NotEkleCheckboxIlkTik"',
            'IdRef="Sequence_YonlendirStateD"',
            "bool_YonlendirmeEkraniAcik",
            "bool_NotEkleBekleniyor",
            "bool_IsiYonlendirMevcut",
        ]:
            if needle not in raw:
                errors.append(f"Not Ekle chain missing: {needle}")

        # GetText Not metni ailesi kalmamali
        for forbidden in [
            'IdRef="NGetText_3"',
            'IdRef="While_NotMetniRetry"',
            'IdRef="TryCatch_NotMetniGetText"',
            "str_NotMetni",
            "bool_NotEkleHazir",
            "cls='FormattedTextArea' idx='2'",
            "NClick_NotEkleHataTamamPost",
            "NClick_NotEkleCheckboxYenidenPost",
            "UiElementExists_NotEkleYonlendirAcikPre",
        ]:
            if forbidden in raw:
                errors.append(f"legacy/duplicate Not block must be removed: {forbidden}")

        # Single-copy activity counts
        if raw.count('IdRef="NClick_NotEkleHataTamam"') != 1:
            errors.append("NClick_NotEkleHataTamam count must be 1")
        if raw.count('IdRef="NClick_NotEkleCheckboxYeniden"') != 1:
            errors.append("NClick_NotEkleCheckboxYeniden count must be 1")
        if raw.count('IdRef="NClick_11"') != 1:
            errors.append("NClick_11 count must be 1")

        # NClick_11 gated by button exists (state C) before Business gate
        i_btn = raw.find('IdRef="UiElementExists_IsiYonlendirButon"')
        i_click = raw.find('IdRef="NClick_11"')
        i_gate = raw.find('IdRef="If_YonlendirmeEkraniDevam"')
        if i_btn < 0 or i_click < 0 or i_btn > i_click:
            errors.append("UiElementExists_IsiYonlendirButon must appear before NClick_11")
        if i_click < 0 or i_gate < 0 or i_click > i_gate:
            errors.append("NClick_11 must appear before If_YonlendirmeEkraniDevam")

        # KisiSecimi must require person screen
        if "bool_YonlendirmeEkraniAcik AndAlso Not String.IsNullOrWhiteSpace(str_HedefKisi)" not in raw:
            errors.append("If_KisiSecimi must require bool_YonlendirmeEkraniAcik")

        # IslemGerceklesti after optional Evet: common screen-transition gate (not Evet-only)
        if 'IdRef="Sequence_YonlendirSonucDogrula"' not in raw:
            errors.append("Sequence_YonlendirSonucDogrula (common transition gate) missing")
        if (
            "bool_IsListesiDonusOk AndAlso Not bool_YonlendirAcikSatirSonu "
            "AndAlso Not bool_NotEkleHataPopupAcik AndAlso Not bool_PopupAcikSatirSonu"
        ) not in raw:
            errors.append("If_YonlendirSonucOk combined transition condition missing")
        if 'IdRef="NClick_21"' in raw:
            i_evet = raw.find('IdRef="NClick_21"')
            i_gate = raw.find('IdRef="Sequence_YonlendirSonucDogrula"')
            i_ok = raw.find('IdRef="Assign_IslemGerceklestiYonlendir"')
            if i_gate < 0 or i_evet > i_gate:
                errors.append("Sequence_YonlendirSonucDogrula must follow NClick_21 / optional Evet")
            if i_ok < 0 or i_gate > i_ok:
                errors.append("Assign_IslemGerceklestiYonlendir must be inside common gate after Exists checks")

        # Retry defaults
        checks = {
            'Default="3" Name="int_DirectEsasMaxRetry"': "int_DirectEsasMaxRetry default 3",
            'Default="3" Name="int_PTKatipMaxRetry"': "int_PTKatipMaxRetry default 3",
            'Default="2" Name="int_PTAktarMaxDeneme"': "int_PTAktarMaxDeneme default 2",
            'Default="3" Name="int_YonlendirMaxDeneme"': "int_YonlendirMaxDeneme default 3",
        }
        for needle, label in checks.items():
            if needle not in raw:
                errors.append(f"retry default missing: {label}")

        # SatirRetry must enter at least once; R2B1 parity Default == 2
        m_satir_max = re.search(
            r'<Variable[^>]*Name="int_SatirMaxDeneme"[^/]*/>|<Variable[^>]*Name="int_SatirMaxDeneme"[^>]*>',
            raw,
        )
        if not m_satir_max:
            errors.append("int_SatirMaxDeneme declaration missing")
        else:
            m_def = re.search(r'Default="([^"]*)"', m_satir_max.group(0))
            try:
                satir_max_val = int(m_def.group(1)) if m_def else 0
            except ValueError:
                satir_max_val = 0
            if satir_max_val != 2:
                errors.append(
                    f"int_SatirMaxDeneme Default must be 2 (got {m_def.group(1) if m_def else 'missing'})"
                )

        # While_SatirRetry + global STOP parity (R2B1)
        m_while = re.search(
            r'<While\b[^>]*IdRef="While_SatirRetry"[^>]*Condition="([^"]*)"',
            raw,
        )
        if not m_while:
            m_while = re.search(
                r'<While\b[^>]*Condition="([^"]*)"[^>]*IdRef="While_SatirRetry"',
                raw,
            )
        if not m_while:
            errors.append("While_SatirRetry missing")
        else:
            cond = m_while.group(1).replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")
            expected = "Not bool_SatirTamamlandi AndAlso int_SatirDenemeSayisi < int_SatirMaxDeneme"
            if expected not in cond:
                errors.append(f"While_SatirRetry Condition parity failed (got {cond})")
        if 'IdRef="If_SatirTamamlanamadiKritik"' not in raw:
            errors.append("If_SatirTamamlanamadiKritik missing")
        if 'IdRef="Assign_RobotDevamFalse"' not in raw:
            errors.append("Assign_RobotDevamFalse missing")

        # R2B1 — guvenli atlama adayi (aday != sonuc)
        if 'Name="bool_SatirGuvenliAtlamaAdayi"' not in raw:
            errors.append("bool_SatirGuvenliAtlamaAdayi declaration missing")
        if re.search(r'\bbool_SatirGuvenliAtlandi\b', raw):
            errors.append("legacy bool_SatirGuvenliAtlandi must not be present")
        if raw.count('IdRef="Assign_SatirGuvenliAtlamaAdayiReset"') != 1:
            errors.append("Assign_SatirGuvenliAtlamaAdayiReset count must be 1")
        if raw.count('IdRef="Assign_SatirGuvenliAtlamaAdayiRetryReset"') != 1:
            errors.append("Assign_SatirGuvenliAtlamaAdayiRetryReset count must be 1")
        m_retry_body = re.search(
            r'IdRef="Sequence_SatirRetryBody"(.*?IdRef="Assign_SatirGuvenliAtlamaAdayiRetryReset")',
            raw,
            flags=re.S,
        )
        if not m_retry_body:
            errors.append("Assign_SatirGuvenliAtlamaAdayiRetryReset must be inside Sequence_SatirRetryBody")
        if raw.count('IdRef="Assign_SatirGuvenliAtlamaAdayiDirectUyusmaz"') != 1:
            errors.append("Assign_SatirGuvenliAtlamaAdayiDirectUyusmaz (Aday=True) count must be 1")
        m_cleanup_ok = re.search(
            r'IdRef="Sequence_HukukCleanupOkDirectThen"(.*?)IdRef="LogMessage_HukukCleanupOkDirect"',
            raw,
            flags=re.S,
        )
        if not m_cleanup_ok or 'IdRef="Assign_SatirGuvenliAtlamaAdayiDirectUyusmaz"' not in m_cleanup_ok.group(0):
            errors.append("Aday=True Assign must be inside Sequence_HukukCleanupOkDirectThen")
        for forbidden_parent in [
            "Sequence_HukukSonucYokDirect",
            "Sequence_EsasNoUyusmazOcr",
            "Sequence_HukukSonucYokOcr",
            "Sequence_EsasNoUyusmazPT",
            "Sequence_HukukSonucYokPT",
            "Sequence_HukukCleanupOkDirectSonucYok",
            "Sequence_HukukCleanupOkOcrThen",
            "Sequence_HukukCleanupOkPTThen",
        ]:
            # True Assign IdRef must not appear between this parent's IdRef and the next 2k chars if parent hosts it
            idx = raw.find(f'IdRef="{forbidden_parent}"')
            if idx >= 0:
                window = raw[idx : idx + 2500]
                if 'IdRef="Assign_SatirGuvenliAtlamaAdayiDirectUyusmaz"' in window:
                    errors.append(f"Aday=True must not appear under {forbidden_parent}")
        m_gate = re.search(
            r'<If\b[^>]*IdRef="If_SatirSonuGuvenliAtlama"[^>]*Condition="([^"]*)"',
            raw,
        )
        if not m_gate:
            m_gate = re.search(
                r'<If\b[^>]*Condition="([^"]*)"[^>]*IdRef="If_SatirSonuGuvenliAtlama"',
                raw,
            )
        if not m_gate:
            errors.append("If_SatirSonuGuvenliAtlama missing")
        else:
            gcond = m_gate.group(1).replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")
            for token in [
                "bool_SatirGuvenliAtlamaAdayi",
                "Not bool_IslemGerceklesti",
                "bool_IsListesiGorunurSatirSonu",
                "bool_EkranTemizSatirSonu",
                "Not bool_NotEkleBekleniyor",
                "Not bool_HukukAcikSatirSonu",
                "Not bool_YonlendirAcikSatirSonu",
                "Not bool_IsAktarimiAcikSatirSonu",
                "Not bool_PopupAcikSatirSonu",
            ]:
                if token not in gcond:
                    errors.append(f"If_SatirSonuGuvenliAtlama missing token: {token}")
        if 'IdRef="LogMessage_OlaySatirGuvenliAtlandi"' not in raw:
            errors.append("LogMessage_OlaySatirGuvenliAtlandi missing")
        if "Olay=SatirGuvenliAtlandi" not in raw or "DirectEsasUyusmazlik" not in raw:
            errors.append("SatirGuvenliAtlandi event/sebep literals missing")
        if 'IdRef="Sequence_SatirSonuIslemYok"' not in raw:
            errors.append("Sequence_SatirSonuIslemYok must remain present")
        m_bitti = re.search(
            r'IdRef="LogMessage_OlaySatirBitti"[^>]*Message="([^"]*)"',
            raw,
        )
        if not m_bitti:
            errors.append("LogMessage_OlaySatirBitti missing")
        else:
            msg = m_bitti.group(1).replace("&quot;", '"').replace("&amp;", "&")
            combo = (
                "bool_SatirTamamlandi AndAlso bool_SatirGuvenliAtlamaAdayi "
                "AndAlso Not bool_IslemGerceklesti"
            )
            if combo not in msg:
                errors.append("LogMessage_OlaySatirBitti missing GUVENLI_ATLANDI combination")
            for lit in ["GUVENLI_ATLANDI", "ISLEM_OK", "FILTRE_SKIP", "TAMAMLANAMADI"]:
                if lit not in msg:
                    errors.append(f"LogMessage_OlaySatirBitti missing Sonuc literal: {lit}")

        # Kill switches present
        for ks in ["bool_EsasNoGuvenli", "bool_RobotDevam", "bool_SatirDongusuDevam"]:
            if ks not in raw:
                errors.append(f"kill switch missing: {ks}")

        # No Continue activity
        if re.search(r"<ui:Continue\b|<Continue\b", raw):
            errors.append("Continue activity must not be present")

        # Robot stop spam guard
        if 'IdRef="Assign_RobotDurduOzetYazildi"' not in raw:
            errors.append("robot stop summary guard missing")

        # Business_SatirSiniflandirma extraction
        if raw.count('WorkflowFileName="Business_SatirSiniflandirma.xaml"') != 1:
            errors.append("Business_SatirSiniflandirma Invoke count must be 1")
        if 'IdRef="InvokeWorkflowFile_SatirSiniflandirma"' not in raw:
            errors.append("InvokeWorkflowFile_SatirSiniflandirma missing")
        for moved in [
            'IdRef="Assign_AciklamaNorm"',
            'IdRef="Assign_MazeretSatiri"',
            'IdRef="Assign_ParaTahsilatSatiri"',
            'IdRef="Assign_AciklamaIstisna"',
            'IdRef="Sequence_MazeretAtla"',
            'IdRef="Sequence_BilirkisiFiltre"',
        ]:
            if moved in raw:
                errors.append(f"moved classification body still in Main: {moved}")
        m_sinif = re.search(
            r'<ui:InvokeWorkflowFile\b[^>]*IdRef="InvokeWorkflowFile_SatirSiniflandirma"[^>]*>'
            r"(.*?)</ui:InvokeWorkflowFile>",
            raw,
            flags=re.S,
        )
        if not m_sinif:
            errors.append("InvokeWorkflowFile_SatirSiniflandirma block missing")
        else:
            sinif_block = m_sinif.group(0)
            for key in [
                'x:Key="in_strDosyaHam"',
                'x:Key="in_strAciklamaHam"',
                'x:Key="out_strAciklamaNorm"',
                'x:Key="out_boolMazeretSatiri"',
                'x:Key="out_boolParaTahsilat"',
                'x:Key="out_boolSatirIslenebilir"',
                'x:Key="out_boolSatirAtlanacak"',
            ]:
                if key not in sinif_block:
                    errors.append(f"SatirSiniflandirma consumer binding missing: {key}")
            for key in [
                'x:Key="out_boolBilirkisi"',
                'x:Key="out_boolAciklamaIstisna"',
                'x:Key="out_boolAciklamaAtlanacak"',
            ]:
                if key in sinif_block:
                    errors.append(f"SatirSiniflandirma unused binding must be absent: {key}")

        # Business_EsasNoKarsilastir extraction (exact 3 Invokes; old Assigns gone)
        if raw.count('WorkflowFileName="Business_EsasNoKarsilastir.xaml"') != 3:
            errors.append("Business_EsasNoKarsilastir Invoke count must be 3")
        for inv_id in [
            "InvokeWorkflowFile_EsasKarsilastirDirect",
            "InvokeWorkflowFile_EsasKarsilastirOcr",
            "InvokeWorkflowFile_EsasKarsilastirPT",
        ]:
            if raw.count(f'IdRef="{inv_id}"') != 1:
                errors.append(f"{inv_id} count must be 1")
        for old_assign in [
            "Assign_EsasNoGuvenliKarsilastirDirect",
            "Assign_EsasNoGuvenliKarsilastirOcr",
            "Assign_EsasNoGuvenliKarsilastirPT",
        ]:
            if f'IdRef="{old_assign}"' in raw:
                errors.append(f"moved EsasNoKarsilastir Assign still in Main: {old_assign}")

        for inv_id in [
            "InvokeWorkflowFile_EsasKarsilastirDirect",
            "InvokeWorkflowFile_EsasKarsilastirOcr",
            "InvokeWorkflowFile_EsasKarsilastirPT",
        ]:
            m_inv = re.search(
                rf'<ui:InvokeWorkflowFile\b[^>]*IdRef="{inv_id}"[^>]*>'
                r"(.*?)</ui:InvokeWorkflowFile>",
                raw,
                flags=re.S,
            )
            if not m_inv:
                errors.append(f"{inv_id} block missing")
                continue
            block = m_inv.group(0)
            required_bindings = [
                (
                    'InArgument x:TypeArguments="x:String" x:Key="in_strBeklenenEsasNo"',
                    "[str_BeklenenEsasNo]",
                ),
                (
                    'InArgument x:TypeArguments="x:String" x:Key="in_strHukukUiEsasNo"',
                    "[str_HukukUiEsasNo]",
                ),
                (
                    'OutArgument x:TypeArguments="x:Boolean" x:Key="out_boolEsasNoGuvenli"',
                    "[bool_EsasNoGuvenli]",
                ),
            ]
            for attr, binding in required_bindings:
                if attr not in block or binding not in block:
                    errors.append(f"{inv_id} arg binding missing/wrong: {attr} -> {binding}")

    if path.name == "Business_EsasNoKarsilastir.xaml":
        for forbidden in [
            "Selector=",
            "FullSelectorArgument=",
            "ScopeIdentifier=",
            "NApplicationCard",
            "uix:NClick",
            "uix:NTypeInto",
            "uix:NGetText",
            "uix:NExtractData",
            "ui:UiElementExists",
            "CurrentRow",
            "ui:LogMessage",
            "<Delay ",
            "TimeoutMS",
            "TryCatch",
            "RetryScope",
        ]:
            if forbidden in raw:
                errors.append(f"Business_EsasNoKarsilastir must not contain: {forbidden}")
        for req in [
            'Name="in_strBeklenenEsasNo"',
            'Name="in_strHukukUiEsasNo"',
            'Name="out_boolEsasNoGuvenli"',
            'IdRef="Assign_EsasNoGuvenliKarsilastir"',
            "[out_boolEsasNoGuvenli]",
            r"\d{4}/\d+",
            "StringComparison.Ordinal",
            "in_strBeklenenEsasNo",
            "in_strHukukUiEsasNo",
        ]:
            if req not in raw:
                errors.append(f"Business_EsasNoKarsilastir missing required: {req}")
        if raw.count('IdRef="Assign_EsasNoGuvenliKarsilastir"') != 1:
            errors.append("Business_EsasNoKarsilastir must contain exactly one output Assign")
        if len(re.findall(r"<Assign[\s>]", raw)) != 1:
            errors.append("Business_EsasNoKarsilastir must contain exactly one Assign activity")

    if path.name == "Business_SatirSiniflandirma.xaml":
        # Pure business: no UI selectors / modern UI activities
        for forbidden in [
            "Selector=",
            "FullSelectorArgument=",
            "ScopeIdentifier=",
            "NApplicationCard",
            "uix:NClick",
            "uix:NTypeInto",
            "uix:NGetText",
            "uix:NExtractData",
            "ui:UiElementExists",
            "CurrentRow",
        ]:
            if forbidden in raw:
                errors.append(f"Business_SatirSiniflandirma must not contain UI/DataRow: {forbidden}")
        for req in [
            'Name="in_strDosyaHam"',
            'Name="in_strAciklamaHam"',
            'Name="out_strAciklamaNorm"',
            'Name="out_boolMazeretSatiri"',
            'Name="out_boolParaTahsilat"',
            'Name="out_boolBilirkisi"',
            'Name="out_boolAciklamaIstisna"',
            'Name="out_boolAciklamaAtlanacak"',
            'Name="out_boolSatirIslenebilir"',
            'Name="out_boolSatirAtlanacak"',
            'Contains("mazeret")',
            'Contains("bilirkisi raporu")',
            'GetCultureInfo("tr-TR")',
        ]:
            if req not in raw:
                errors.append(f"Business_SatirSiniflandirma missing required: {req}")

    return errors


def main() -> int:
    ok = 0
    total = 0
    for path in ACTIVE:
        total += 1
        errs = validate_file(path)
        if errs:
            print(f"FAIL {path.name}")
            for e in errs:
                print(f"  - {e}")
        else:
            ok += 1
            print(f"OK   {path.name}")
    print(f"\nResult: {ok}/{total}")
    return 0 if ok == total else 1


if __name__ == "__main__":
    sys.exit(main())
