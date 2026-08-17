# Recent Signal Radar

面向任意 AI Agent 的近期趋势情报 Skill：先建证据账本，再生成有日期、有引用、有不确定性说明的决策简报。

将 `skill/recent-signal-radar` 安装到 AI Skill 目录，或让 Agent 阅读其中的 `SKILL.md`。评分脚本只依赖 Python 标准库。

```bash
python skill/recent-signal-radar/scripts/score_signals.py ledger.json --output brief.md
```

MIT Licensed. 设计来源说明见 `THIRD_PARTY_NOTICES.md`。
