---
name: rent-contract-guard
description: 面向中国租客与普通消费者的 20ms 租房合同避坑体检技能包：自动排查押金霸王扣款、提前退租超高违约金、水电加价、二房东无授权、自然损耗维修转嫁、随时涨租收房、甲醛免责、租金贷、强制自动续约等 15 类常见租房陷阱，逐条给出《民法典》依据与可直接发给房东/中介的修改条款话术。
---

# 租房合同避坑体检助手（rent-contract-guard）

当用户粘贴租房合同文本、上传租房合同 `.txt/.md` 文件，或询问「这份租房合同有没有坑/霸王条款/能不能签」时调用本技能。

## 使用方法

```bash
python3 scripts/rent_guard.py /path/to/contract.txt
# 或通过标准输入 + JSON 输出
cat contract.txt | python3 scripts/rent_guard.py --json
```

## 15 类确定性排查维度（零依赖、100% 本地离线不上传隐私合同）
1. 押金不退/折旧费霸王扣款（`RENT_DEPOSIT_FORFEIT`）
2. 提前退租扣押金+高额双倍违约金（`RENT_EARLY_TERMINATION_PENALTY`）
3. 水电燃气违规加价/高价商水商电（`RENT_UTILITY_MARKUP`）
4. 家电自然老化维修责任转嫁租客（`RENT_REPAIR_SHIFT_TO_TENANT`）
5. 房东随时单方涨租或无责提前收房（`RENT_UNILATERAL_RAISE_OR_EVICT`）
6. 二房东/托管方未出示原房东书面授权（`RENT_NO_SUBLEASE_AUTH`）
7. 甲醛/漏水/居住安全免责条款（`RENT_FORMALDEHYDE_WAIVER`）
8. 未提前通知即强制自动续约陷阱（`RENT_AUTO_RENEWAL_TRAP`）
9. 诱导签署“租金贷”/第三方消费分期风险（`RENT_RENT_LOAN_RISK`）
10. 退房强制保洁费/模糊管理费未封顶（`RENT_HIDDEN_FEES`）
11. 未经同意房东/中介随时入室带看（`RENT_ENTRY_PRIVACY_VIOLATION`）
12. 逾期交租日息≥1%或断水断电换锁（`RENT_LATE_FEE_EXCESSIVE`）
13. 强行清空或没收室内个人物品（`RENT_PERSONAL_PROPERTY_SEIZURE`）
14. 全文缺失产权证/书面授权核验（`RENT_MISSING_OWNERSHIP_PROOF`）
15. 全文缺失入住交接与水电表底数清单（`RENT_MISSING_HANDOVER_INVENTORY`）

> 提示：本工具基于《中华人民共和国民法典》租赁合同编规则进行本地静态风险提示，输出可直接复制沟通的修改条款建议，不构成正式律师执业意见；重大争议请咨询执业律师。
