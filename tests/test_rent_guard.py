import importlib.util
import sys
from pathlib import Path

mod_path = Path(__file__).resolve().parent.parent / "scripts" / "rent_guard.py"
spec = importlib.util.spec_from_file_location("rent_guard", mod_path)
mod = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = mod
spec.loader.exec_module(mod)

bad = """
第一条：提前退租押金不退并另付两个月租金违约金，电费按1.5元/度收取。
第二条：家电维修均由乙方自行承担，甲方有权随时调整租金，甲醛问题乙方自行承担。
第三条：甲方保留钥匙随时入户带看，逾期每日按1%收滞纳金并断水断电，未提前30天书面通知自动续约一年。
"""
r_bad = mod.audit_contract_text(bad)
assert r_bad["verdict"] == "DANGER_DO_NOT_SIGN" and r_bad["total"] >= 8, r_bad

good = """
第一条：甲方出示不动产权证与身份证原件，附房屋交接清单及水表读数、电表读数拍照留证。
第二条：水电燃气按民用标准据实结算，退房后3个工作日内无息全额退还押金。
"""
r_good = mod.audit_contract_text(good)
assert r_good["verdict"] == "SAFE_TO_SIGN" and r_good["total"] == 0, r_good
print("RENT_CONTRACT_GUARD_CI_PASS=1", r_bad["total"], r_good["total"])
