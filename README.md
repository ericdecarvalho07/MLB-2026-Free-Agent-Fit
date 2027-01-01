# MLB Free Agent Fit Model

Which teams could use each free agent, and which signing would do the most for a team's playoff chances?

This project matches 2026–27 MLB free agents (15 position players, 10 starting pitchers and 11 relievers) with all 30 teams, using 2026 season stats. It is written in Python with what I learned in CS 110 at UMass Boston.

## Two questions, two rankings

- **Best stat fits:** Whose weaknesses does this player help with, without making others worse?
- **Biggest contender boost:** Where would his wins move a team's playoff chances the most?

## How it works

1. Each stat is turned into a z-score (distance from the average), so different stats can be compared. Positive always means good.
2. Every stat starts with a weight of 1. If a team is weak in it (z-score below -0.5), the weight goes up.
3. If a player is below average where the team is already weak, that penalty counts double. A power hitter who strikes out a lot gets less credit on a team that already strikes out too much.
4. Playoff chance is estimated as `1 / (1 + 2 ** ((88 - wins) / 3))`, so 88 wins is about 50/50. The boost is the chance with the player's WAR added, minus the chance without it.
5. The boost list only includes teams where the player helps and adds to no weakness.

## Stats used

| Group | Player stats | Team stats |
|---|---|---|
| Position players | Batting, baserunning and fielding run value, barrel %, whiff % | wRC+, BsR, FRV, barrel %, K % |
| Pitchers | FIP, K %, BB %, HR/9 | The same four, for rotation and bullpen separately |

Player WAR and team wins are used for the playoff estimate. Position player stats come from Baseball Savant. Pitcher stats, team stats and WAR come from FanGraphs. Data was collected in December 2026.

## Sample results

| Player | Biggest contender boost |
|---|---|
| Brandon Lowe (2B) | Red Sox, +26.9 points |
| Randy Arozarena (LF) | Cubs, +26.0 points |
| Casey Mize (SP) | Red Sox, +13.2 points |

**[View the interactive dashboard](https://public.tableau.com/app/profile/eric.de.carvalho/viz/MLB2026FreeAgentsAnalysisTeamRecommendationModel/Dashboard1#1)**

## How to run it

You need Python 3 and `stdio.py` and `instream.py` from the [stdlib-python](https://introcs.cs.princeton.edu/python/code/) library by Sedgewick, Wayne and Dondero.

```
python3 rank_hitters.py < hitters.txt
python3 rank_pitchers.py SP < starters.txt
python3 rank_pitchers.py RP < relievers.txt
```

`rank_hitters.py` also reads `teams.txt`, and `rank_pitchers.py` reads `pitching_teams.txt`.

## Limitations

- It does not consider who a new player would replace.
- Salaries, payroll and player preference are left out.
- Team wins are from 2026, not projections for 2027.
- The playoff curve and the weighting rules are simplified choices of mine, not tested against past seasons.
- Team stats only partly match the player stats (for example, K % for teams and whiff % for hitters).
- FIP and HR/9 are not adjusted for ballparks.
- Which positions each team needs for hitters is my own judgment. Every team is treated as open to pitching.
- A designated hitter's fielding is treated as neutral.

## What I would add next

- Compare each free agent with the current starter at his position.
- Add contracts and team payroll.
- Test the model against where players actually sign.

## Sources Used

I used Claude, an AI assistant, to help me write some code and this README though the project idea, the data collection and many of the design choices are entirely mine.
