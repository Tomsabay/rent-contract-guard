#!/usr/bin/env python3
"""租房合同避坑体检引擎（零依赖纯 Python stdlib，20ms 静态排查 15 类高频霸王条款，附《民法典》依据与改条款话术）。"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Tuple


@dataclass
class ClauseFinding:
    code: str
    severity: str  # CRITICAL / HIGH / MEDIUM
    title: str
    line: int
    excerpt: str
    law_ref: str
    negotiation_script: str


# (code, severity, title, regex, law_ref, negotiation_script)
LINE_RULES: List[Tuple[str, str, str, str, str, str]] = [
    (
        "RENT_DEPOSIT_FORFEIT",
        "CRITICAL",
        "押金不退或模糊扣款霸王条款",
        r"(押金.{0,18}(概不退还|一律不退|不予退还|归甲方所有)|扣.{0,8}全部押金|退房.{0,12}扣除.{0,10}折旧费|无条件没收押金)",
        "《民法典》第585条、第708条：押金仅用于担保履行债务及赔偿实际损失，房东不得无合理依据全额没收或收取无标准的“折旧费”。",
        "建议修改为：「租赁期满且结清水电燃气物业费、房屋及设施无非正常人为损坏的，甲方应在退房验收后 3 个工作日内无息全额退还押金；逾期退还的每日按应退金额 0.5% 支付违约金。」",
    ),
    (
        "RENT_EARLY_TERMINATION_PENALTY",
        "CRITICAL",
        "提前退租超高违约金（押金全扣+额外赔付）",
        r"(提前(退租|解约|搬离).{0,28}(押金不退.{0,12}(并|且|另)|双倍|200%|两个月|三个月|剩余全部租金))",
        "《民法典》第585条：约定的违约金过分高于造成损失（通常超过实际损失30%）的，承租人可请求法院/仲裁适当减少。",
        "建议修改为：「乙方提前 30 日书面通知解除合同的，可协助寻找转租人（新租客接续后甲方不得重复扣押金）；若未找到转租人，违约金上限不超过 1 个月租金，且不重复扣除押金。」",
    ),
    (
        "RENT_UTILITY_MARKUP",
        "CRITICAL",
        "水电燃气违规加价（高价商水商电/二房东加收）",
        r"(电费.{0,14}(1\.[0-9]|1\.5|2\.0|一元|一块[二三四五六七八九]|每度[1-9])|水费.{0,14}([6-9]|1[0-9])元|按(商业|公寓|甲方|物业)标准收取.{0,10}水电)",
        "《电力法》第44条及多地住建/市监规定：禁止任何单位或个人在电费中加收其他费用；住宅出租原则上按供电供水部门民用计费标准据实结算。",
        "建议修改为：「水、电、燃气费均按国家电网/供水燃气公司官方账单及民用阶梯标准据实分摊，甲方每月提供官方缴费截屏，不得额外加价或加收公摊服务费。」",
    ),
    (
        "RENT_REPAIR_SHIFT_TO_TENANT",
        "HIGH",
        "自然老化与家电维修责任全部转嫁租客",
        r"((家电|设施|家具|水管|电路|空调|热水器|房屋).{0,20}(维修|损坏|故障).{0,18}(均由乙方|全部由乙方|乙方自行承担|甲方概不负责)|概不负责维修)",
        "《民法典》第712条、第713条：出租人应当履行租赁物的维修义务（非因承租人过错的自然老化损坏均由房东维修；房东不修的租客可自行维修并从租金抵扣）。",
        "建议修改为：「房屋主体结构、水电管路及随房家电因自然老化或非人为原因损坏的，由甲方在接通知后 48 小时内负责免费维修；仅因乙方故意或重大过失损坏的由乙方赔偿。」",
    ),
    (
        "RENT_UNILATERAL_RAISE_OR_EVICT",
        "CRITICAL",
        "房东可随时单方涨租或随时收房赶人",
        r"(甲方(有权|可)随时(调整|上涨|提高)租金|甲方(随时|提前[1-9]天|提前7天|提前15天)收回房屋.{0,18}(不承担|无需赔偿|无责))",
        "《民法典》第543条、第708条：租赁期内未经双方协商一致，出租人无权单方涨租或提前解约；单方提前收房属于根本违约。",
        "建议修改为：「租赁期内租金固定不变；如甲方确需提前收回房屋，须提前 30 日书面通知乙方，退还全部押金及未居住天数租金，并向乙方支付 1 个月租金作为违约赔偿与搬家补偿。」",
    ),
    (
        "RENT_NO_SUBLEASE_AUTH",
        "CRITICAL",
        "二房东/托管方未出示原房东书面转租授权",
        r"(二房东|托管公司|代管方|包租方|甲方非产权人).{0,25}(无需出示|不提供房产证|转租)",
        "《民法典》第716条、第718条：承租人未经出租人同意转租的，原房东可解除合同并要求腾退，次承租人面临被赶走且押金难追的风险。",
        "签约前务必核验并写入附件：「甲方须提供产权人身份证复印件、不动产权证复印件及原房东亲笔签署的《书面同意转租/委托代理授权书》，且转租期不得超过原租期。」",
    ),
    (
        "RENT_FORMALDEHYDE_WAIVER",
        "HIGH",
        "甲醛/空气质量/漏水等居住安全免责条款",
        r"((甲醛|空气质量|环保|异味|漏水|隔音).{0,22}(自行承担|概不负责|免责|不得以此(为由|退租)|已现场确认合格))",
        "《民法典》第731条：租赁物危及承租人的安全或者健康的，即使承租人订立合同时明知该租赁物质量不合格，承租人仍然可以随时解除合同。",
        "建议修改为：「甲方保证交付房屋符合国家室内空气质量标准（GB/T 18883，甲醛≤0.08mg/m³）；若经 CMA 机构检测超标或存在严重漏水/安全隐患，乙方有权无责退租，甲方须全额退还押金、剩余租金并承担检测费。」",
    ),
    (
        "RENT_AUTO_RENEWAL_TRAP",
        "HIGH",
        "未提前通知即强制自动续约或没收押金",
        r"(未提前.{0,12}书面通知.{0,18}(自动续约|视为续租|扣除押金|按违约处理))",
        "《民法典》第734条：租赁期限届满后继续使用才构成不定期租赁，双方随时可解约；不得设置“忘通知就强制绑死一年或扣押金”的隐蔽陷阱。",
        "建议修改为：「租赁期满前 30 日双方协商是否续签；未达成新书面续签协议的，期满自然终止，不自动续约亦不构成违约。」",
    ),
    (
        "RENT_RENT_LOAN_RISK",
        "CRITICAL",
        "疑似“租金贷”/第三方金融分期诱导条款",
        r"(租金贷|分期付款协议|第三方金融|消费贷|授信|绑定.{0,10}分期|金融服务机构代付)",
        "住建部等六部门整顿住房租赁秩序明确要求严控“租金贷”风险；一旦长租公寓爆雷，租客仍须向金融机构还贷并影响征信。",
        "坚决拒绝任何第三方贷款/分期协议！改为：「租金由乙方按月/按季直接转账至产权人本人或备案监管账户，不签署任何金融借贷或分期授信协议。」",
    ),
    (
        "RENT_HIDDEN_FEES",
        "MEDIUM",
        "模糊附加费（清洁费/管理费/服务费/卫生费未封顶）",
        r"(退房.{0,14}(强制|统一)收取.{0,12}(保洁费|清洁费|消杀费)|另行收取.{0,10}(服务费|管理费|公摊费|宽带费).{0,10}(以甲方通知为准|另计))",
        "《民法典》第496条、第510条：格式条款提供方应以显著方式提示费用承担，未明确标准与金额上限的隐形收费对承租人不发生效力。",
        "建议修改为：「除合同明确列明的租金、押金及官方据实水电燃气费外，甲方不得收取任何未书面写明金额上限的管理费、服务费或强制保洁费；乙方退房前自行打扫干净即可免收保洁费。」",
    ),
    (
        "RENT_ENTRY_PRIVACY_VIOLATION",
        "HIGH",
        "房东/中介可未经同意随时入室带看或检查",
        r"(甲方(有权|可)随时(进入|开门|带看)|无需提前通知.{0,12}(进入|看房)|保留钥匙.{0,12}随时入户)",
        "《民法典》第1032条、第1033条：自然人享有住宅安宁与隐私权，租赁期内未经承租人明确同意，出租人不得擅自进入租赁房屋。",
        "建议修改为：「租赁期内未经乙方事先同意，甲方及中介不得擅自进入房屋或入户带看；退租前 15 日内的带看须至少提前 24 小时征得乙方同意并在乙方在场时进行。」",
    ),
    (
        "RENT_LATE_FEE_EXCESSIVE",
        "HIGH",
        "逾期交租违约金过高（日息 ≥ 1% 或断水断电）",
        r"(逾期.{0,16}(每日|按日).{0,10}([1-9]%|千分之[五六七八九]|千分之十|5‰|10‰)|逾期.{0,12}(停水|停电|断水|断电|换锁|清退))",
        "《民法典》第585条：日息 1% 折合年化 365% 明显过高，且出租人不得采取断水断电、强行换锁等违法自力救济手段。",
        "建议修改为：「乙方逾期支付租金超过 5 个自然日的，每日按逾期未付金额的 0.05%（万分之五）计收滞纳金；甲方在任何情况下不得采取断水断电、换锁或扣押个人物品等措施。」",
    ),
    (
        "RENT_PERSONAL_PROPERTY_SEIZURE",
        "CRITICAL",
        "强行清空或没收租客室内个人物品",
        r"(屋内物品.{0,18}(视为放弃|归甲方所有|自行处理|有权清空|不负赔偿)|强行腾房)",
        "《民法典》第240条、第1165条：租客个人财产受法律保护，房东单方处置或变卖租客物品构成侵权甚至违法。",
        "建议删除该条，改为：「合同解除后乙方未及时搬离的，甲方应书面催告并给予至少 7 日宽限期，仍未搬离的通过公证清点或法律途径处理。」",
    ),
]


def audit_contract_text(text: str) -> Dict[str, Any]:
    lines = text.splitlines()
    findings: List[ClauseFinding] = []
    seen_codes = set()

    for idx, raw_line in enumerate(lines, start=1):
        line = raw_line.strip()
        if not line:
            continue
        for code, sev, title, pattern, law, script in LINE_RULES:
            if code in seen_codes:
                continue
            if re.search(pattern, line, flags=re.IGNORECASE):
                seen_codes.add(code)
                findings.append(
                    ClauseFinding(
                        code=code,
                        severity=sev,
                        title=title,
                        line=idx,
                        excerpt=line[:140],
                        law_ref=law,
                        negotiation_script=script,
                    )
                )

    # Structural missing-protection checks across whole document
    full = "\n".join(lines)
    if len(full.strip()) >= 80:
        if not re.search(r"(房产证|不动产权证|产权人|所有权证|授权委托书)", full):
            findings.append(
                ClauseFinding(
                    code="RENT_MISSING_OWNERSHIP_PROOF",
                    severity="HIGH",
                    title="全文未核验房产证或原房东书面授权",
                    line=0,
                    excerpt="（全文未出现房产证/不动产权证/授权委托书核验条款）",
                    law_ref="《民法典》第716条：签约前核验产权证与房东身份证原件是防范“假房东/跑路二房东”的核心底线。",
                    negotiation_script="建议补充：「附件一附甲方身份证复印件及本房屋不动产权证复印件（如为代理/转租，另附原房东亲笔签字的书面授权委托书）。」",
                )
            )
        if not re.search(r"(交接清单|物品清单|水表.{0,8}读数|电表.{0,8}读数|拍照留证)", full):
            findings.append(
                ClauseFinding(
                    code="RENT_MISSING_HANDOVER_INVENTORY",
                    severity="MEDIUM",
                    title="缺少《房屋交接与水电底数清单》条款",
                    line=0,
                    excerpt="（全文未约定入住水电表底数及家具现状交接清单）",
                    law_ref="《民法典》第709条、第710条：入住时书面登记并拍照留存原有划痕/家电老化与水电表底数，是退房拿回全额押金的关键证据。",
                    negotiation_script="建议补充：「交房当日双方共同签署《房屋设施与水电燃气表底数交接清单》并拍照留存，原有磨损与老化退房时均不计入乙方责任。」",
                )
            )

    crit = sum(1 for f in findings if f.severity == "CRITICAL")
    high = sum(1 for f in findings if f.severity == "HIGH")
    med = sum(1 for f in findings if f.severity == "MEDIUM")
    score = max(0, 100 - crit * 20 - high * 10 - med * 5)
    verdict = "DANGER_DO_NOT_SIGN" if crit > 0 else ("NEGOTIATE_BEFORE_SIGN" if high > 0 else "SAFE_TO_SIGN")
    return {
        "ok": True,
        "score": score,
        "verdict": verdict,
        "counts": {"CRITICAL": crit, "HIGH": high, "MEDIUM": med},
        "total": len(findings),
        "findings": [asdict(f) for f in findings],
    }


def render_markdown(rep: Dict[str, Any]) -> str:
    label_map = {
        "DANGER_DO_NOT_SIGN": "🚨 高危警告：存在致命霸王条款，修改前切勿签字打款",
        "NEGOTIATE_BEFORE_SIGN": "⚠️ 存在明显风险条款，建议先沟通修改再签约",
        "SAFE_TO_SIGN": "✅ 未检出常见高危霸王条款（仍建议核验产权证原件与拍照留证）",
    }
    out = [
        f"# 租房合同避坑体检报告（安全分：{rep['score']}/100）",
        f"- **综合结论**：{label_map.get(rep['verdict'], rep['verdict'])}",
        f"- **风险统计**：致命高危 `{rep['counts']['CRITICAL']}` 条 · 较高风险 `{rep['counts']['HIGH']}` 条 · 中等提醒 `{rep['counts']['MEDIUM']}` 条",
        "",
    ]
    for i, f in enumerate(rep["findings"], 1):
        loc = f"第 {f['line']} 行" if f["line"] > 0 else "全文缺失项"
        out.append(f"## {i}. [{f['severity']}] {f['title']}（{loc}）")
        out.append(f"- **命中原文**：`{f['excerpt']}`")
        out.append(f"- **法律依据**：{f['law_ref']}")
        out.append(f"- **可直接发给房东的修改话术**：{f['negotiation_script']}")
        out.append("")
    return "\n".join(out)


def main(argv: List[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="20ms 中国租房合同霸王条款体检工具")
    ap.add_argument("file", nargs="?", help="合同文本路径（.txt/.md），不传则从 stdin 读取")
    ap.add_argument("--json", action="store_true", help="输出 JSON 格式")
    args = ap.parse_args(argv)
    text = Path(args.file).read_text(encoding="utf-8", errors="ignore") if args.file else sys.stdin.read()
    rep = audit_contract_text(text)
    if args.json:
        print(json.dumps(rep, ensure_ascii=False, indent=2))
    else:
        print(render_markdown(rep))
    return 0 if rep["verdict"] == "SAFE_TO_SIGN" else 1


if __name__ == "__main__":
    raise SystemExit(main())
