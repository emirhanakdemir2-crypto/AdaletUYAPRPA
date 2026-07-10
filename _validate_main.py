import re
import xml.etree.ElementTree as ET
from collections import Counter

p = r"c:\Users\ab292500\Documents\UiPath\Sanal_Katip\Main.xaml"
ET.parse(p)
t = open(p, encoding="utf-8").read()
ids = re.findall(r'sap2010:WorkflowViewState\.IdRef="([^"]+)"', t)
dups = [k for k, v in Counter(ids).items() if v > 1]
print("XML well-formed: OK")
print("Duplicate IdRef:", "OK" if not dups else dups)
