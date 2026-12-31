"""Tests for the rules in game.py. Run with: uv run pytest

Where possible, these read numbers from config.py. Changing a price won't break a
test, but breaking a rule will.
"""

import pytest

import config
import game


def make_player(food=0, science=0, **buildings):
    """Return a player with only the food, science and buildings given."""
    player = game.new_player()
    player.resources["food"] = food
    player.resources["science"] = science
    player.buildings.update(buildings)
    return player


def player_who_can_build(name):
    """Return a player with exactly what `name` costs and requires."""
    player = make_player()
    player.resources.update(config.BUILDINGS[name]["cost"])
    player.buildings.update(config.BUILDINGS[name]["requires"])
    return player


# Starting and ending the game


def test_player_starts_with_only_food():
    player = game.new_player()
    assert player.resources["food"] == config.STARTING_FOOD
    assert sum(player.resources.values()) == config.STARTING_FOOD
    assert sum(player.buildings.values()) == 0


def test_game_lasts_the_right_number_of_turns():
    state = game.new_game()
    turns = 0
    while not game.is_over(state):
        turns += 1
        game.end_turn(state)
    assert turns == config.TOTAL_TURNS


# Rolling and collecting


def test_dice_only_land_on_real_faces():
    dice = game.roll_dice(1000)
    assert len(dice) == 1000
    assert set(dice) <= set(config.DIE_FACES)


def test_every_possible_total_pays_something():
    for first in config.DIE_FACES:
        for second in config.DIE_FACES:
            resource = game.resource_for_roll([first, second])
            assert resource in config.RESOURCES or resource == "any"


def test_roll_pays_the_basic_amount():
    player = make_player()
    game.collect_roll(player, "wood")
    assert player.resources["wood"] == config.RESOURCES_PER_ROLL


def test_each_house_adds_to_the_roll():
    player = make_player(house=2)
    game.collect_roll(player, "wood")
    extra = 2 * config.BUILDINGS["house"]["per_roll"]
    assert player.resources["wood"] == config.RESOURCES_PER_ROLL + extra


def test_farms_make_food_every_turn():
    player = make_player(farm=3)
    game.collect_bonuses(player)
    assert player.resources["food"] == 3 * config.BUILDINGS["farm"]["per_turn"]["food"]


# Feeding


def test_feeding_takes_food():
    player = make_player(food=5)
    assert game.feed(player) == 0
    assert player.resources["food"] == 5 - config.FOOD_PER_TURN
    assert player.unpaid_food == 0


def test_each_house_needs_more_food(monkeypatch):
    monkeypatch.setattr(config, "BUILDINGS_PER_EXTRA_FOOD", 100)
    player = make_player(house=3)
    extra = 3 * config.BUILDINGS["house"]["food_needed"]
    assert game.food_needed(player) == config.FOOD_PER_TURN + extra


def test_bigger_towns_need_more_food():
    size = config.BUILDINGS_PER_EXTRA_FOOD
    assert game.food_needed(make_player(farm=size - 1)) == config.FOOD_PER_TURN
    assert game.food_needed(make_player(farm=size - 1, hall=1)) == config.FOOD_PER_TURN + 1
    assert game.food_needed(make_player(farm=size, hall=size)) == config.FOOD_PER_TURN + 2


def test_unpaid_food_adds_up_and_food_stops_at_zero():
    player = make_player(food=1, house=2)
    needed = game.food_needed(player)
    assert game.feed(player) == needed - 1
    assert game.feed(player) == needed
    assert player.resources["food"] == 0
    assert player.unpaid_food == 2 * needed - 1


def test_hungry_people_only_build_farms():
    player = make_player(food=0)
    for resource in ["wood", "stone", "gold"]:
        player.resources[resource] = 100
    game.feed(player)
    assert game.available_buildings(player) == config.HUNGRY_CAN_BUILD
    with pytest.raises(ValueError):
        game.build(player, "library")


def test_paying_with_the_last_food_is_not_hungry():
    player = make_player(food=config.FOOD_PER_TURN)
    game.feed(player)
    assert player.resources["food"] == 0
    assert not player.is_hungry


def test_hunger_ends_once_everyone_eats():
    player = make_player(food=0)
    game.feed(player)
    assert player.is_hungry
    player.resources["food"] = config.FOOD_PER_TURN
    game.feed(player)
    assert not player.is_hungry


# Building. Each of these runs once for every building in the table.


@pytest.mark.parametrize("name", config.BUILDINGS)
def test_building_takes_its_cost(name):
    player = player_who_can_build(name)
    owned_before = player.buildings[name]
    game.build(player, name)
    assert player.buildings[name] == owned_before + 1
    assert sum(player.resources.values()) == 0


@pytest.mark.parametrize("name", config.BUILDINGS)
def test_cannot_build_when_one_resource_short(name):
    for resource in config.BUILDINGS[name]["cost"]:
        player = player_who_can_build(name)
        player.resources[resource] -= 1
        assert name not in game.available_buildings(player)
        with pytest.raises(ValueError):
            game.build(player, name)


@pytest.mark.parametrize("name", config.BUILDINGS)
def test_cannot_build_when_one_required_building_short(name):
    for required in config.BUILDINGS[name]["requires"]:
        player = player_who_can_build(name)
        player.buildings[required] -= 1
        with pytest.raises(ValueError):
            game.build(player, name)


def test_monuments_add_turns_up_to_the_limit():
    state = game.new_game()
    player = state.players[0]
    for built in range(1, config.MOST_EXTRA_TURNS + 3):
        player.resources.update(config.BUILDINGS["monument"]["cost"])
        game.build(player, "monument")
        extra = built * config.BUILDINGS["monument"]["extra_turns"]
        added = min(extra, config.MOST_EXTRA_TURNS)
        assert game.total_turns(state) == config.TOTAL_TURNS + added


def test_extra_turns_are_played_and_kept():
    state = game.new_game()
    player = state.players[0]
    player.resources.update(config.BUILDINGS["monument"]["cost"])
    game.build(player, "monument")
    game.lose_building(player, "monument")
    state.turn = game.total_turns(state)
    assert state.turn > config.TOTAL_TURNS
    assert not game.is_over(state)
    game.end_turn(state)
    assert game.is_over(state)


def test_ordinary_buildings_add_no_turns():
    player = player_who_can_build("house")
    game.build(player, "house")
    assert player.extra_turns == 0


def test_every_building_can_be_drawn():
    assert set(config.BUILDING_SHAPES) == set(config.BUILDINGS)


# Science


@pytest.mark.parametrize("level", config.SCIENCE_TIERS)
def test_tier_starts_exactly_at_its_level(level):
    assert level not in game.reached_tiers(make_player(science=level - 1))
    assert level in game.reached_tiers(make_player(science=level))


@pytest.mark.parametrize("level", config.SCIENCE_TIERS)
def test_tier_upgrades_buildings(level):
    player = make_player(science=level)
    for name, upgrade in config.SCIENCE_TIERS[level]["upgrades"].items():
        settings = game.building_settings(player, name)
        for setting, value in upgrade.items():
            assert settings[setting] == value


def test_upgrades_only_help_the_player_who_earned_them():
    expert = make_player(science=max(config.SCIENCE_TIERS))
    beginner = make_player()
    for tier in config.SCIENCE_TIERS.values():
        for name in tier["upgrades"]:
            upgraded = game.building_settings(expert, name)
            assert game.building_settings(beginner, name) != upgraded


# Setbacks


@pytest.mark.parametrize("food, left", [(0, 0), (1, 1), (2, 1), (5, 3), (10, 5)])
def test_famine_takes_half_the_food_rounded_down(food, left):
    player = make_player(food=food)
    game.apply_setback(player, "famine")
    assert player.resources["food"] == left


def test_storm_takes_houses_but_nothing_else():
    player = make_player(house=3, farm=2)
    game.apply_setback(player, "storm")
    assert player.buildings["house"] == 3 - config.STORM_HOUSES_LOST
    assert player.buildings["farm"] == 2


def test_earthquake_takes_one_building():
    player = make_player(farm=2, monument=1)
    game.apply_setback(player, "earthquake")
    assert sum(player.buildings.values()) == 2


@pytest.mark.parametrize("setback", config.SETBACK_CHANCES)
def test_setback_is_harmless_with_nothing_to_lose(setback):
    assert game.apply_setback(make_player(), setback) == {}


@pytest.mark.parametrize("level", config.SCIENCE_TIERS)
def test_science_blocks_setbacks(level):
    for setback in config.SCIENCE_TIERS[level]["blocks"]:
        player = make_player(science=level, house=2)
        assert game.apply_setback(player, setback) == {}
        assert player.buildings["house"] == 2


def test_roll_setback_follows_the_chances(monkeypatch):
    monkeypatch.setattr(config, "SETBACK_CHANCES", {"famine": 1})
    assert game.roll_setback() == "famine"
    monkeypatch.setattr(config, "SETBACK_CHANCES", {"famine": 0})
    assert game.roll_setback() is None


# How long the civilization lasts


@pytest.mark.parametrize("name", config.BUILDINGS)
def test_each_building_lasts_within_its_range(name):
    player = make_player(**{name: 200})
    fewest, most = config.BUILDINGS[name]["years"]
    rolled = {years for _, years in game.roll_lifespans(player)}
    assert rolled == set(range(fewest, most + 1))


def test_every_building_falls_shortest_first():
    player = make_player(monument=1, farm=3, hall=2)
    lifespans = game.roll_lifespans(player)
    names = [name for name, _ in lifespans]
    assert sorted(names) == ["farm"] * 3 + ["hall"] * 2 + ["monument"]
    assert lifespans == sorted(lifespans, key=lambda lifespan: lifespan[1])


def test_leftover_food_only_counts_in_full_years():
    assert game.food_years(make_player(food=config.FOOD_PER_EXTRA_YEAR - 1)) == 0
    assert game.food_years(make_player(food=config.FOOD_PER_EXTRA_YEAR)) == 1


def set_year_setback(monkeypatch, name, chance, buildings_lost):
    """Make this the only thing that can strike after the last turn."""
    setback = {"chance": chance, "buildings_lost": buildings_lost}
    monkeypatch.setattr(config, "YEAR_SETBACKS", {name: setback})


def test_years_add_up(monkeypatch):
    set_year_setback(monkeypatch, "war", chance=0, buildings_lost=1)
    food = 3 * config.FOOD_PER_EXTRA_YEAR
    player = make_player(food=food, science=min(config.SCIENCE_TIERS), hall=2)
    player.unpaid_food = 2
    extra = 3 + config.YEARS_PER_TIER - 2 * config.YEARS_LOST_PER_UNPAID_FOOD
    ending = game.play_out_years(player)
    assert ending.lasted == ending.building_years + extra
    assert ending.setback_years == 0


def test_buildings_fall_one_after_another(monkeypatch):
    set_year_setback(monkeypatch, "war", chance=0, buildings_lost=1)
    monkeypatch.setattr(game, "roll_lifespans", lambda player: [("farm", 1), ("house", 3)])
    ending = game.play_out_years(make_player(food=2 * config.FOOD_PER_EXTRA_YEAR))
    farm, house = [event.fallen[0] for event in ending.events]
    assert (farm.name, farm.fades_from, house.name, house.fades_from) == ("farm", 2, "house", 3)
    assert [event.year for event in ending.events] == [3, 6]


def test_war_takes_the_years_buildings_had_left(monkeypatch):
    set_year_setback(monkeypatch, "war", chance=1, buildings_lost=2)
    monkeypatch.setattr(game, "roll_lifespans", lambda player: [("hall", 6), ("hall", 7)])
    ending = game.play_out_years(make_player())
    assert [(event.year, event.cause) for event in ending.events] == [(1, "war")]
    assert ending.setback_years == 5 + 7
    assert ending.lasted == 1


@pytest.mark.parametrize("cause", config.YEAR_SETBACKS)
def test_science_still_protects_after_the_last_turn(monkeypatch, cause):
    set_year_setback(monkeypatch, cause, chance=1, buildings_lost=1)
    expert = make_player(science=max(config.SCIENCE_TIERS), hall=1)
    is_blocked = any(cause in tier["blocks"] for tier in config.SCIENCE_TIERS.values())
    assert (game.play_out_years(expert).setback_years == 0) == is_blocked


def test_every_building_falls_exactly_once():
    player = make_player(farm=20, house=10, monument=3)
    ending = game.play_out_years(player)
    fallen = [building.name for event in ending.events for building in event.fallen]
    assert sorted(fallen) == ["farm"] * 20 + ["house"] * 10 + ["monument"] * 3


def test_years_cannot_be_negative():
    player = make_player()
    player.unpaid_food = 4
    assert game.play_out_years(player).lasted == 0
