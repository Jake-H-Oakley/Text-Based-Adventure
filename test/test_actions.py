from pathlib import Path

import pytest

from world import *
from actions import *

ROOT = Path(__file__).resolve().parent.parent
BASIC_CONFIG = ROOT / "config" / "basic.yaml"
ACTIONS_CONFIG = ROOT / "config" / "actions.yaml"
load_actions(str(ACTIONS_CONFIG))


def test_navigation():
    world = load_world(str(BASIC_CONFIG))
    assert handle('nOrTh', world)

def test_raw_string():
    world = load_world(str(BASIC_CONFIG))
    response = handle('north', world)
    assert 'narrow' in response
    response = handle('north', world)
    assert 'cannot go north' in response

def test_pick_up():
    world = load_world(str(BASIC_CONFIG))
    response = handle('take lantern', world)
    assert 'up brass lantern' in response
    response = handle('take bat', world)
    assert 'bat in the' in response
    assert world.items['lantern'] in world.player.inventory
    handle('n', world)
    handle ('take all', world)
    assert world.items['sword'] in world.player.inventory
    assert 'nothing to pick' in handle('take all', world)

def test_drop():
    world = load_world(str(BASIC_CONFIG))
    handle('take lantern', world)
    assert 'lantern' in handle('drop lantern', world)
    assert 'lantern' in world.current_room.items
    assert world.items['lantern'] not in world.player.inventory

def test_check_inventory():
    world = load_world(str(BASIC_CONFIG))
    assert 'not carrying' in handle('inventory', world)
    handle('take lantern', world)
    assert 'brass lantern' in handle('inventory', world)

def test_drop_all():
    world = load_world(str(BASIC_CONFIG))
    handle('take lantern', world)
    handle('n', world)
    handle('take rusty_key', world)
    handle('drop all', world)
    assert len(world.player.inventory) == 0

def test_stop_words():
    world = load_world(str(BASIC_CONFIG))
    handle('take the lantern', world)
    assert world.items['lantern'] in world.player.inventory

def test_look():
    world = load_world(str(BASIC_CONFIG))
    assert 'Cold' in handle('look', world)
    assert 'batteries' in handle('look at lantern', world)

def test_attack():
    world = load_world(str(BASIC_CONFIG))
    handle('e', world)
    world.player.level = 100000000
    handle('attack troll', world)
    assert world.non_playable_characters['troll'].health < 20.0
    world.player.damage = 1000000000
    handle('attack troll', world)
    assert 'dead' in world.non_playable_characters['troll'].description()

def test_weapons():
    world = load_world(str(BASIC_CONFIG))
    handle('take knife', world)
    handle('n', world)
    handle('take sword', world)
    handle('s', world)
    handle('e', world)
    world.non_playable_characters['troll'].level = 0.001
    assert 'the ornate sword' in handle('attack troll', world)

def test_load_actions():
    load_actions(str(ACTIONS_CONFIG))
    assert 'take' in general_actions
    assert 'stab' in combat_actions
    assert 'grab' not in combat_actions
    assert 'kill' in general_actions