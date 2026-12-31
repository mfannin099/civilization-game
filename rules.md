# Rules

Single player, 15 turns, highest score wins. You start with 2 food.

These are the rules for the finished game, which is being built one version at a
time. The numbers are first guesses and will change as we test the balance.

## Each turn

1. **Setback:** once in a while, something bad happens. See the table below.
2. **Roll** two six-sided dice and add them up.
3. **Collect** 3 of the resource your total pays, plus any building bonuses.
4. **Feed your people:** pay 1 food, plus 1 per house. Lose 1 point for each
   food you can't pay.
5. **Build** anything you can afford.

## Setbacks

| Setback    | Chance each turn | What you lose                            |
| ---------- | ---------------- | ---------------------------------------- |
| Famine     | 1 in 15          | Half your food, rounded down             |
| Storm      | 1 in 20          | 1 house                                  |
| Earthquake | 1 in 50          | 1 building, picked at random from all you own |

- At most one setback happens per turn, before you roll.
- If you have nothing to lose, nothing happens.
- Losing farms or houses doesn't take away a stone quarry or gold mine you have
  already built.

## What each total pays

| Total   | You get                       | Chance       |
| ------- | ----------------------------- | ------------ |
| 7       | 3 food                        | 6 in 36, 17% |
| 6 or 8  | 3 wood                        | 10 in 36, 28% |
| 5 or 9  | 3 stone                       | 8 in 36, 22% |
| 4 or 10 | 3 gold                        | 6 in 36, 17% |
| 3 or 11 | 3 science                     | 4 in 36, 11% |
| 2 or 12 | 3 of any one resource you pick | 2 in 36, 6%  |

## Buildings

| Building     | Cost            | Needs first         | Effect                                                  |
| ------------ | --------------- | ------------------- | ------------------------------------------------------- |
| Farm         | 2 wood          |                     | +1 food every turn                                      |
| House        | 2 wood, 1 stone |                     | +1 to what each roll pays, but +1 food to pay each turn |
| Library      | 2 stone, 1 gold |                     | +1 science every turn                                   |
| Monument     | 6 stone, 4 gold |                     | 5 points                                                |
| Hall         | 4 wood, 1 gold  |                     | 2 points                                                |
| Stone quarry | 3 wood          | 2 farms, 3 houses   | +2 stone every turn                                     |
| Gold mine    | 3 wood, 2 stone | 4 farms, 7 houses   | +2 gold every turn                                      |

"Needs first" means you must already own those buildings. You keep them.

You can build as many as you can afford, including several of the same kind. A
building starts working on your next turn.

Science has no use until version 7.
