from dataclasses import dataclass, field
import yaml
import logging
from enum import Enum

log = logging.getLogger(__name__)


class Direction(Enum):
    north = 'n'
    east = 'e'
    south = 's'
    west = 'w'
    northeast = 'ne'
    southeast = 'se'
    southwest = 'sw'
    northwest = 'nw'
    #Add up and down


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
    non_playable_characters: list[str]

    def pick_up(self, item: str) -> str | None:
        if item in self.items:
            self.items.remove(item)
            return item
        else:
            return None

    def drop_item(self, item: str):
        self.items.append(item)

    def navigate(self, direction : Direction) -> str | None:
        if direction.value in self.exits:
            return self.exits[direction.value]
        else:
            return None

@dataclass
class Npc:
    id: str
    name: str
    description: str
    health: float
    skill: float
    damage: float
    aggressive: bool
    # drops: list[str]

@dataclass
class Player:
    inventory: list[Item]


@dataclass
class World:
    items: dict[str, Item]
    rooms: dict[str, Room]
    current_room: Room
    player: Player
    non_playable_characters: dict[str, Npc]
    visited_rooms: set[str] = field(default_factory = lambda: set())

    def describe_room(self, room: Room, full: bool = False) -> str:
        desc = room.name
        if room.id not in self.visited_rooms:
            self.visited_rooms.add(room.id)
            full = True
        if not full:
            desc += f'\n{room.short_description}'
        if full:
            desc += f'\n{room.long_description}'

        if room.exits:
            desc += f'\nThere are exits to the: {', '.join(Direction(d).name for d in room.exits)}'

        if room.items:
            desc += f'\nThe room contains:'
            for item in room.items:
                desc += f'\n\t{self.items[item].name}'

        if room.non_playable_characters:
            if len(room.non_playable_characters) > 1:
                desc += f'\nThere is a: '
                for character in room.non_playable_characters:
                    desc += f'\n\t{self.non_playable_characters[character].name}.'
            else:
                desc += f'\nThere is a {self.non_playable_characters[room.non_playable_characters[0]].name}.'

        return desc

    def describe_item(self, item: Item) -> str:
        return f'{item.name}\n{item.description}'

    def pick_up(self, item: str) -> Item:
        i = self.current_room.pick_up(item)
        if i:
            self.player.inventory.append(self.items[i])
            return self.items[i]
        else:
            raise ValueError(f'There is no {item} in the room.')

    def drop_item(self, item: str) -> Item:
        if item in self.items:
            current_item = self.items[item]
            if current_item in self.player.inventory:
                self.current_room.drop_item(item)
                self.player.inventory.remove(current_item)
                return current_item
        if item == 'all':
            raise ValueError ('You are not holding anything.')
        raise ValueError(f'There is no {item} in your inventory.')

    def navigate(self, direction : Direction):
        new_room = self.current_room.navigate(direction)
        if new_room:
            self.current_room = self.rooms[new_room]
        else:
            raise ValueError(f'You cannot go {direction.name} from here.')


def load_world(path: str) -> World:
    with open(path, encoding="utf-8") as f:
        raw = yaml.safe_load(f)

    # items = [Item(k, **v) for k, v in raw.get("items", {}).items()]
    items = {k: Item(k, **v) for k, v in raw.get("items", {}).items()}  # Might be better in a Dict, not sure
    rooms = {k: Room(k, **v) for k, v in raw.get("rooms", {}).items()}
    npcs = {k: Npc(k, **v) for k, v in raw.get("npcs", {}).items()}
    initial_room = rooms[raw.get("initial_room")]
    log.info(f"Loaded {len(items)} items from {path}")
    return World(items=items, rooms=rooms, current_room=initial_room, player=Player([]), non_playable_characters=npcs)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    load_world("../config/basic.yaml")
