from dataclasses import dataclass, field
import yaml
import logging
log = logging.getLogger(__name__)


@dataclass(frozen=True)
class Item:
    id: str
    name: str
    description: str

@dataclass(frozen=True)
class Room:
    id: str
    name: str
    short_description: str
    long_description: str
    exits: dict[str, str]
    items: list[str]

@dataclass
class World:
    items: list[Item]
    rooms: list[Room]

def load_world(path: str) -> World:
    with open(path, encoding="utf-8") as f:
        raw = yaml.safe_load(f)

    items = [Item(k, **v) for k, v in raw.get("items", {}).items()]
    # items = {k: Item(k, **v) for k, v in raw.get("items", {}).items()} # Might be better in a Dict, not sure
    rooms = [Room(k, **v) for k, v in raw.get("rooms", {}).items()]
    log.info(f"Loaded {len(items)} items from {path}")
    return World(items=items, rooms=rooms)

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    load_world("../config/basic.yaml")
