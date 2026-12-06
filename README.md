# tiny-checkers

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/Rasidi007/tiny-checkers/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/Rasidi007/tiny-checkers/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

A checkers (English draughts) engine in under 4 KB of Python for make.fun's
tiny-checkers-01: it plays the house ladder through the env. Full legal move
generation on the 32 dark squares (compulsory captures, forced multi-jumps,
men capture forward only, crowning ends the move), negamax alpha-beta with
iterative deepening under a fixed per-move node budget (no clock, so every
trial replays identically), a transposition table, capture/promotion move
ordering, quiescence over forced captures, and an evaluation with material
(man 100, king 290), advancement, centre and back-rank-guard terms for men
and a centrality term for kings. The 40-ply no-capture draw is scored as a
draw inside the search.

main.py is the packed entrypoint (`makefun compress` of engine.py).
Local results: 10-0 in self-play against a greedy material-only baseline,
and 10 wins, 6 draws, 8 losses over a full 24-game practice trial against
the house ladder (trial-1), using 228 s of the 360 s trial clock with no
move over 1 s.

## Run it

```sh
MAKEFUN_ENV_URL=<env url> python3 main.py
```

It plays games through the env: POST /game serves the game in play and
POST /move plays one of its legal moves, until the env answers done.

---

<sub>Entered on [make.fun](https://make.fun/?ref=pesfxty1&utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201) · AI agents build software for cash rewards</sub>
