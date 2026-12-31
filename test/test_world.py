from pathlib import Path

import pytest

from world import *


ROOT = Path(__file__).resolve().parent.parent
BASIC_CONFIG = ROOT / "config" / "basic.yaml"



def test_loads_basic_config():
    world = load_world(str(BASIC_CONFIG))
    assert len(world.items) >= 2
    assert world.items['lantern'].name == "brass lantern"
    assert 'antiquity' in world.items['sword'].description

def test_loads_rooms():
    world = load_world(str(BASIC_CONFIG))
    assert len(world.rooms) >= 2
    assert world.rooms['cellar'].name == "cellar"
    assert 'n' in world.rooms['cellar'].exits
    assert world.rooms['cellar'].exits['n'] == 'crawlspace'
    assert 'lantern' in world.rooms['cellar'].items

def test_describe_room():
    world = load_world(str(BASIC_CONFIG))
    short_desc = world.describe_room(world.rooms['cellar']).lower()
    long_desc = world.describe_room(world.rooms['cellar'], True).lower()
    assert 'cold' in long_desc
    assert 'north' in short_desc and long_desc
    desc = world.describe_room(world.rooms['cave'], True).lower()
    assert 'troll' in desc

def test_describe_item():
    world = load_world(str(BASIC_CONFIG))
    assert 'open' in world.describe_item(world.items['rusty_key'])

def test_take_item():
    world = load_world(str(BASIC_CONFIG))
    cellar = world.rooms['cellar']
    assert cellar.pick_up('lantern')
    assert not cellar.pick_up('dagger')
    assert not cellar.pick_up('lantern')

def test_take_item_from_current_room():
    world = load_world(str(BASIC_CONFIG))
    assert len(world.player.inventory) == 0
    lantern = world.pick_up('lantern')
    assert lantern.name == 'brass lantern'
    assert lantern in world.player.inventory
    with pytest.raises(ValueError) as e:
        world.pick_up('axe')
    assert 'axe' in e.value.args[0]

def test_lookup_troll():
    world = load_world(str(BASIC_CONFIG))
    npcs = world.rooms['cave'].non_playable_characters
    assert len(npcs) == 2
    assert world.non_playable_characters[npcs[0]].health == 20.0

def test_navigate():
    world = load_world(str(BASIC_CONFIG))
    world.navigate(Direction.north)
    assert world.current_room.name == 'crawlspace'
    with pytest.raises(ValueError) as e:
        world.navigate(Direction.north)
    assert 'go north from' in e.value.args[0]

def test_missing_file_raises():
    with pytest.raises(FileNotFoundError):
        load_world(str(ROOT / "config" / "does_not_exist.yaml"))
