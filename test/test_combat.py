from pathlib import Path

import pytest

from world import *

from actions import *

ROOT = Path(__file__).resolve().parent.parent
BASIC_CONFIG = ROOT / "config" / "basic.yaml"
ACTIONS_CONFIG = ROOT / "config" / "actions.yaml"
load_actions(str(ACTIONS_CONFIG))

def test_alternate_descriptions():
    world = load_world(str(BASIC_CONFIG))
    troll = world.non_playable_characters['troll']
    troll.health = 20.0
    troll.health = 9.0
    assert 'injured' in troll.description()
    troll.health = 0.0
    assert 'dead' in troll.description()
    handle('e', world)
    assert 'dead' in handle('look', world)
