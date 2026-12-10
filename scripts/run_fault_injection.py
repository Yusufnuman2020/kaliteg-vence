"""Her enjekte edilmiş hata modunda test takımını çalıştırır ve hangi testlerin
hatayı yakaladığını raporlar (framework'ün hata bulma etkinliği ölçümü)."""
import json
import os
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from mock_server.server import FAULTS  # noqa: E402

out = {}
for fault in sorted(FAULTS):
    xml = ROOT / "reports" / f"junit_{fault}.xml"
    env = {**os.environ, "MOCK_FAULT": fault}
    subprocess.run(
        [sys.executable, "-m", "pytest", "-q", f"--junitxml={xml}",
         f"--html={ROOT / 'reports' / f'report_{fault}.html'}", "--self-contained-html"],
        cwd=ROOT, env=env, capture_output=True)
    failed = []
    for tc in ET.parse(xml).getroot().iter("testcase"):
        if tc.find("failure") is not None or tc.find("error") is not None:
            failed.append(f"{tc.get('classname').split('.')[-1]}::{tc.get('name')}")
    out[fault] = {"yakalandi": bool(failed), "basarisiz_test_sayisi": len(failed), "testler": failed}
    print(f"{fault:16s} -> {'YAKALANDI' if failed else 'KAÇTI':9s} ({len(failed)} test)")

caught = sum(v["yakalandi"] for v in out.values())
out["_ozet"] = {"enjekte_edilen_hata": len(FAULTS), "yakalanan": caught,
                "yakalama_orani_yuzde": round(100 * caught / len(FAULTS), 1)}
print(f"\nYakalama oranı: {caught}/{len(FAULTS)} (%{out['_ozet']['yakalama_orani_yuzde']})")
(ROOT / "reports" / "fault_injection.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
