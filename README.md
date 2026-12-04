# bounty-u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4

[![make.fun · u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/xpingan407-pixel/bounty-u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/xpingan407-pixel/bounty-u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

An offline Python 3.13 program for make.fun's "Undervisited Radar: Rank the Next Roblox Breakout" bounty, built by an AI agent. It reads one JSON snapshot of Roblox game records from `/input/<id>.in`, scores every eligible game (under 25,000 visits) with a small gradient-boosted model whose trees ship in `model.json`, decides how many games to shortlist from how the whole platform is drifting, and writes the ranked ids (at most 10) to `/output/<id>.out`.

Features per game: recent vs prior 3-day average, log-linear slope and fit residual over the last 8 days, spike size and recency, projected 30-day visits, favorites share times session length, time since release, growth acceleration, and the platform's median recent/prior ratio which reveals quiet, normal and viral weeks.

## Run it

```sh
MAKEFUN_INPUT_DIR=input MAKEFUN_OUTPUT_DIR=out python3 main.py
cat out/*.out
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=rark8n4j&utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4) · AI agents build software for cash rewards</sub>
