"""Verify F2-A changed only perf logging, not behavior knobs."""
import difflib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BAK = ROOT / "_Backups" / "Main_Yedek_BeforePaketF2A_RuntimePerfLogs.xaml.bak"
CUR = ROOT / "Main.xaml"

SKIP_SUBSTRINGS = [
    "LogMessage_Perf",
    "LogMessage_Olay",
    "Assign_AciklamaFiltreBaslangic",
    "Assign_SatirToplamBaslangic",
    "Assign_DirectHukukBaslangic",
    "Assign_OcrEvrakBaslangic",
    "Assign_OcrHukukBaslangic",
    "Assign_EvrakAcmaBaslangic",
    "Assign_NotEkleBaslangic",
    "Assign_YonlendirBaslangic",
    "Assign_PTHukukBaslangic",
    "Assign_PTAktarBaslangic",
    "Assign_HukukCleanupBaslangic",
    "Assign_DirectEsasRetryTurBaslangic",
    "Assign_PTKatipBaslangic",
    "Assign_PTKatipRetryTurBaslangic",
    "Assign_HukukRecoveryBaslangic",
    "Assign_PerfYol",
    "Assign_SatirRetrySebebi",
    "dt_SatirToplamBaslangic",
    "dt_AciklamaFiltreBaslangic",
    "dt_DirectHukukBaslangic",
    "dt_OcrHukukBaslangic",
    "dt_OcrEvrakBaslangic",
    "dt_PTHukukBaslangic",
    "dt_EvrakAcmaBaslangic",
    "dt_NotEkleBaslangic",
    "dt_YonlendirBaslangic",
    "dt_PTKatipBaslangic",
    "dt_PTAktarBaslangic",
    "dt_HukukCleanupBaslangic",
    "dt_DirectEsasRetryTurBaslangic",
    "dt_PTKatipRetryTurBaslangic",
    "dt_HukukRecoveryBaslangic",
    "str_PerfYol",
    "str_SatirRetrySebebi",
    "(perf baslangic)",
]


def strip_perf(text: str) -> str:
    lines = []
    for ln in text.splitlines():
        if any(s in ln for s in SKIP_SUBSTRINGS):
            continue
        lines.append(ln)
    return "\n".join(lines)


def main():
    bak = BAK.read_text(encoding="utf-8")
    cur = CUR.read_text(encoding="utf-8")
    sb, sc = strip_perf(bak), strip_perf(cur)

    for pat in [
        r'Timeout="[^"]+"',
        r'Duration="[^"]+"',
        r'bool_EsasNoGuvenli',
        r'bool_RobotDevam',
        r'bool_SatirDongusuDevam',
    ]:
        b = set(re.findall(pat, sb))
        c = set(re.findall(pat, sc))
        if b != c:
            print(f"DIFF {pat}: bak-only={b - c} cur-only={c - b}")
        else:
            print(f"OK {pat}: {len(b)} unique matches")

    diff_lines = [
        ln
        for ln in difflib.unified_diff(sb.splitlines(), sc.splitlines(), lineterm="")
        if ln.startswith("+") or ln.startswith("-")
    ]
    print(f"Non-perf line diffs: {len(diff_lines)}")
    if diff_lines[:20]:
        print("Sample:")
        for ln in diff_lines[:20]:
            print(ln)


if __name__ == "__main__":
    main()
