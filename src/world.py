from dataclasses import dataclass, field
import yaml
import logging
from enum import Enum

log = logging.getLogger(__name__)

item_synonyms: dict[str, list[str]] = {}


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
    synonyms: list[str]
    #Todo: Multiple descriptions, weight, activation?

@dataclass(frozen=True)
class Weapon(Item):
    level_multiplier: float
    damage_multiplier: float

#Todo: Class for objects- can be interacted with but not picked up.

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
    description_full: str
    description_wounded: str
    description_dead: str
    health: float
    level: float
    damage: float
    aggressive: bool
    # drops: list[str]
    health_wounded: float

    def description(self):
        if self.health <= 0.0:
            return self.description_dead
        elif 0.0 < self.health <= self.health_wounded:
            return self.description_wounded
        else:
            return self.description_full

@dataclass
class Player:
    inventory: list[Item]
    health: float = field(default_factory = lambda: 20.0)
    level: float = field(default_factory = lambda: 5.0)
    damage: float = field(default_factory = lambda: 4.0)

@dataclass
class World:
    items: dict[str, Item]
    weapons: dict[str, Weapon]
    rooms: dict[str, Room]
    current_room: Room
    player: Player
    non_playable_characters: dict[str, Npc]
    visited_rooms: set[str] = field(default_factory = lambda: set())

    def describe_room(self, room: Room, full: bool = False) -> str:
        desc = room.name
        #Todo: Change so that full description describes whats in the room more nicely than a list.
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
                    desc += f'\n\t{self.non_playable_characters[character].description()}.'
            else:
                desc += f'\nThere is a {self.non_playable_characters[room.non_playable_characters[0]].description()}.'

        return desc

    def describe_item(self, item: Item) -> str:
        return f'{item.name}\n{item.description}'

    def pick_up(self, item: str) -> Item:
        if item not in item_synonyms and item != 'all':
            raise ValueError(f'There is no {item} in the room.')

        ids = lookup_synonyms(item, self.current_room.items)
        # ids = [id for id in item_synonyms[item] if id in self.current_room.items] if item != 'all' else []

        if ids:
            item = ids[0]
        i = self.current_room.pick_up(item)
        if i:
            self.player.inventory.append(self.items[i])
            return self.items[i]
        if item == 'all':
            raise ValueError ('There is nothing to pick up.')
        else:
            raise ValueError(f'There is no {item} in the room.')

    def drop_item(self, item: str) -> Item:
        if item not in item_synonyms and item != 'all':
            raise ValueError(f'There is no {item} in your inventory.')
        current_item = [i.id for i in self.player.inventory]
        ids = lookup_synonyms(item, current_item)
        if ids:
            item = ids[0]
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


def populate_item_synonyms(item: Item):
    for synonym in item.synonyms:
        if synonym in item_synonyms:
            item_synonyms[synonym].append(item.id)
        else:
            item_synonyms[synonym] = [item.id]

def lookup_synonyms(s: str, synonym_scope: list[str]) -> list[str]:
    return  [id for id in item_synonyms[s] if id in synonym_scope] if s != 'all' else []

def load_world(path: str) -> World:
    with open(path, encoding="utf-8") as f:
        raw = yaml.safe_load(f)

    # items = [Item(k, **v) for k, v in raw.get("items", {}).items()]
    items = {k: Item(k, **v) for k, v in raw.get("items", {}).items()}
    weapons = {k: Weapon(k, **v) for k, v in raw.get("weapons", {}).items()}  # Might be better in a Dict, not sure
    rooms = {k: Room(k, **v) for k, v in raw.get("rooms", {}).items()}
    npcs = {k: Npc(k, **v) for k, v in raw.get("npcs", {}).items()}
    initial_room = rooms[raw.get("initial_room")]
    log.info(f"Loaded {len(items)} items from {path}")
    world = World(items=items | weapons, weapons=weapons, rooms=rooms, current_room=initial_room, player=Player([]), non_playable_characters=npcs)
    for item in world.items.values():
        populate_item_synonyms(item)
    return world


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    load_world("../config/basic.yaml")
