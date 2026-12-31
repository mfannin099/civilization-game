# Rules

Roll dice, collect resources and build. You have 15 turns to build a civilization
that lasts as many years as it can.

You start with 2 food and nothing else.

## Each turn

1. **Setback:** once in a while, something bad happens.
2. **Roll:** roll two six-sided dice and add them up.
3. **Collect:** take 3 of the resource your total pays, plus whatever your
   buildings give you.
4. **Feed your people:** pay 1 food, plus 1 for each house, plus 1 for every 5
   buildings of any kind. Lose 1 year for each food you can't pay.
5. **Build:** buy as many buildings as you can afford. If you couldn't pay all
   your food this turn, you can only build farms.

## What the dice pay

| Total   | You get                        | Chance |
| ------- | ------------------------------ | ------ |
| 7       | 3 food                         | 17%    |
| 6 or 8  | 3 wood                         | 28%    |
| 5 or 9  | 3 stone                        | 22%    |
| 4 or 10 | 3 gold                         | 17%    |
| 3 or 11 | 3 science                      | 11%    |
| 2 or 12 | 3 of any one resource you pick | 6%     |

## Buildings

| Building     | Cost            | You must own      | Each turn            | Lasts         |
| ------------ | --------------- | ----------------- | -------------------- | ------------- |
| Farm         | 2 wood          |                   | +1 food              | 1 to 2 years  |
| House        | 2 wood, 1 stone |                   | +1 to roll, -1 food  | 2 to 4 years  |
| Library      | 4 stone, 1 gold |                   | +1 science           | 3 to 5 years  |
| Lumber mill  | 4 stone         |                   | +1 wood              | 1 to 3 years  |
| Stone quarry | 3 wood          | 2 farms, 3 houses | +2 stone             | 2 to 4 years  |
| Gold mine    | 3 wood, 2 stone | 4 farms, 6 houses | +2 gold              | 2 to 4 years  |
| Hall         | 4 wood, 1 gold  |                   |                      | 5 to 7 years  |
| Monument     | 6 stone, 4 gold |                   |                      | 8 to 12 years |

- You can build several of the same kind.
- Each house adds 1 to what every roll pays, but needs 1 food every turn.
- Each monument you build adds an extra turn to the game, up to 3. You keep the
  turn even if you lose the monument.
- A new building starts working on your next turn.
- You only need the farms and houses for a quarry or mine when you build it. You
  keep them, and losing one later doesn't matter.

## Science

You never spend science. Reaching a level gives you 1 year and an upgrade that
lasts for the rest of the game, including for buildings you already own.

| Science | Upgrade                                 |
| ------- | --------------------------------------- |
| 5       | Farms give +2 food each, up from +1     |
| 10      | Houses add +2 to each roll, up from +1  |
| 15      | Storms and earthquakes can't hurt you   |
| 20      | Halls last 7 to 9 years, up from 5 to 7 |
| 25      | Monuments last 12 to 16 years, up from 8 to 12 |

## Setbacks

| Setback    | Chance each turn | What you lose                |
| ---------- | ---------------- | ---------------------------- |
| Famine     | 1 in 15          | Half your food, rounded down |
| Storm      | 1 in 20          | 1 house                      |
| Earthquake | 1 in 50          | 1 of your buildings, at random |

At most one setback happens per turn. If you have nothing to lose, you lose
nothing.

## The ending

After your last turn you stop building, and time does the rest. Your buildings fall one
at a time, starting with the ones that won't last long. Each building's years are
picked at random from its range, and the next one only starts to fade when the
last one has gone.

Setbacks can still strike in each of those years, and there can be a war too. The
buildings they destroy, picked at random, lose all the years they had left.

| Setback after the last turn | Chance each year | What you lose |
| --------------------------- | ---------------- | ------------- |
| Storm                       | 1 in 20          | 1 building    |
| Earthquake                  | 1 in 50          | 1 building    |
| War                         | 1 in 50          | 3 buildings   |

Science 15 protects you from storms and earthquakes here too, but not from war.

Your score is how many years your civilization lasts:

- the years from all your buildings
- plus 1 for each science level you reached
- plus 1 for every 5 food you have left
- minus 1 for each food you couldn't pay during the game
- minus the years that setbacks took from your buildings

Other leftover resources are worth nothing, and your score can't go below zero.
