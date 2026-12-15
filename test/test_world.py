from pathlib import Path

import pytest

from world import load_world

ROOT = Path(__file__).resolve().parent.parent
BASIC_CONFIG = ROOT / "config" / "basic.yaml"


def test_loads_basic_config(caplog):
    world = load_world(str(BASIC_CONFIG))
    assert len(world.items) == 2
    assert world.items[0].name == "brass lantern"

def test_loads_rooms(caplog):
    world = load_world(str(BASIC_CONFIG))
    assert len(world.rooms) == 2
    assert world.rooms[0].name == "cellar"
    assert 'N' in world.rooms[0].exits
    assert world.rooms[0].exits['N'] == 'crawlspace'
    assert 'lantern' in world.rooms[0].items


def test_missing_file_raises():
    with pytest.raises(FileNotFoundError):
        load_world(str(ROOT / "config" / "does_not_exist.yaml"))
