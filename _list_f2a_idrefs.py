import re
from pathlib import Path

t = Path(__file__).resolve().parent / "Main.xaml"
text = t.read_text(encoding="utf-8")
pat = r'IdRef="(LogMessage_Perf[^"]+|LogMessage_Olay[^"]+|Assign_[^"]*Baslangic[^"]*|Assign_PerfYol[^"]*|Assign_SatirRetrySebebi)"'
ids = sorted(set(re.findall(pat, text)))
for i in ids:
    print(i)
print("COUNT", len(ids))
