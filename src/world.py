from dataclasses import dataclass, field
import yaml
import logging
from enum import Enum
log = logging.getLogger(__name__)

class Direction(Enum):
    north = 'N'
    east = 'E'
    south = 'S'
    west = 'W'
    northeast = 'NE'
    southeast = 'SE'
    southwest = 'SW'
    northwest = 'NW'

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
    items: dict[str, Item]
    rooms: list[Room]

    def describe_room(self, room:Room, full:bool=False) -> str:
        desc = room.name
        if not full:
            desc += f'\n{room.short_description}'
        if full:
            desc += f'\n{room.long_description}'

        if room.exits:
            desc += f'\nThere are exits to the: {', '.join([Direction(d).name for d in room.exits.keys()])}'

        if room.items:
            desc += f'\nThe room contains:'
            for item in room.items:
                desc += f'\n\t{self.items[item].name}'

        return desc


def load_world(path: str) -> World:
    with open(path, encoding="utf-8") as f:
        raw = yaml.safe_load(f)

    #items = [Item(k, **v) for k, v in raw.get("items", {}).items()]
    items = {k: Item(k, **v) for k, v in raw.get("items", {}).items()} # Might be better in a Dict, not sure
    rooms = [Room(k, **v) for k, v in raw.get("rooms", {}).items()]
    log.info(f"Loaded {len(items)} items from {path}")
    return World(items=items, rooms=rooms)

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    load_world("../config/basic.yaml")
