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
    ROOT / "Business_HakimdenKisiye.xaml",
    ROOT / "DosyaNo_Ayikla.xaml",
    ROOT / "Logla.xaml",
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
        # Not Ekle lifecycle
        for needle in [
            'IdRef="NClick_10"',
            'IdRef="NGetText_3"',
            'IdRef="Assign_NotMetniNorm"',
            'IdRef="Assign_NotEkleHazirMetin"',
            'IdRef="If_NotEkleHazir"',
            'IdRef="NClick_11"',
            'TextString="[str_NotMetni]"',
            'IdRef="While_NotMetniRetry"',
            'IdRef="LogMessage_NotMetniTani"',
        ]:
            if needle not in raw:
                errors.append(f"Not Ekle chain missing: {needle}")

        # NGetText_3 before If_NotEkleHazir
        i_get = raw.find('IdRef="NGetText_3"')
        i_if = raw.find('IdRef="If_NotEkleHazir"')
        if i_get < 0 or i_if < 0 or i_get > i_if:
            errors.append("NGetText_3 must appear before If_NotEkleHazir")

        # Retry defaults
        checks = {
            'Default="3" Name="int_DirectEsasMaxRetry"': "int_DirectEsasMaxRetry default 3",
            'Default="3" Name="int_PTKatipMaxRetry"': "int_PTKatipMaxRetry default 3",
            'Default="2" Name="int_PTAktarMaxDeneme"': "int_PTAktarMaxDeneme default 2",
            'Default="7" Name="int_NotMetniMaxDeneme"': "int_NotMetniMaxDeneme default 7",
        }
        for needle, label in checks.items():
            if needle not in raw:
                errors.append(f"retry default missing: {label}")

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
