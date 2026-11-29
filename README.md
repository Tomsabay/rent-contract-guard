# rent-contract-guard（租房合同避坑体检助手）

> **免登录在线体检（20ms 实时查 15 类霸王条款）**：https://stylefuse.top/rent-guard/

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](scripts/rent_guard.py)


```bash
# Install as an Agent Skill (Claude Code / Codex / Cursor / Antigravity / OpenClaw)
npx skills add Tomsabay/rent-contract-guard
```
零依赖纯 Python 标准库编写的中国租房合同风险静态体检工具与跨平台 Agent `SKILL.md`（支持 Claude Code / Codex / Cursor / OpenClaw）。无需上传合同隐私到第三方云端，20ms 自动排查 **15 类高频租房霸王条款**，逐条附带《中华人民共和国民法典》条文依据与可直接发给房东/中介的「修改条款话术」。

## 快速使用

```bash
python3 scripts/rent_guard.py path/to/contract.txt
# 输出 JSON 供 Agent / 脚本集成
cat contract.txt | python3 scripts/rent_guard.py --json
```

## 15 类覆盖红线
- 押金不退 / 无标准折旧费扣款
- 提前退租扣押金 + 高额双倍违约金
- 水电燃气违规加价（高价商水商电）
- 自然老化家电维修责任转嫁租客
- 房东单方随时涨租 / 无责提前收房
- 二房东未出示原房东书面转租授权
- 甲醛 / 漏水居住安全免责
- 未提前通知强制自动续约陷阱
- 诱导签署「租金贷」/ 第三方金融分期
- 模糊保洁费 / 管理费未封顶
- 未经同意随时入室带看
- 逾期日息 ≥1% 或断水断电换锁
- 强行清空或没收租客个人物品
- 全文缺失产权证 / 授权核验条款
- 全文缺失入住交接与水电表底数清单

> 免责声明：本工具依据《中华人民共和国民法典》租赁合同编进行自动化风险提示，仅供参考，不构成执业律师正式法律意见。
