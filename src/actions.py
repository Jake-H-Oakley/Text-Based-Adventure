from world import *
from world import Item, Npc
from combat import *

#Todo: Externalise stop words
stop_words: set[str] = {'at', 'of', 'a', 'the'}

class Action:
    def understands(self, raw_text: str, tokens: list[str]) -> bool:
        raise NotImplementedError('Not implemented.')

    def perform(self, raw_text: str, tokens: list[str], world: World) -> str:
        raise NotImplementedError('Not implemented.')


class NoArgAction(Action):
    def understands(self, raw_text: str, tokens: list[str]) -> bool:
        return len(tokens) == 1

class SingArgAction(Action):
    def understands(self, raw_text: str, tokens: list[str]) -> bool:
        return len(tokens) == 2 #Todo: Must be compatible with typing full names (e.g. 'ornate sword').

class Movement(NoArgAction):
    def __init__(self):
        self.legal_directions = {k: v for k, v in Direction.__members__.items()} | {v.value: v for k, v in Direction.__members__.items()}

    def perform(self, raw_text: str, tokens: list[str], world: World) -> str:
        world.navigate(self.legal_directions[tokens[0].lower()])
        return world.describe_room(world.current_room)

class PickUp(SingArgAction):

    def perform(self, raw_text: str, tokens: list[str], world: World) -> str:
        if tokens[1] == 'all' and len(world.current_room.items) > 0:
            current_items = [item for item in world.current_room.items]
            items = [world.pick_up(item) for item in current_items]
            return f"Picked up \n\t{'\n\t'.join(item.name for item in items)}"

        else:
            item = world.pick_up(tokens[1])
            return f'Picked up {item.name}'

class Drop(SingArgAction):

    def perform(self, raw_text: str, tokens: list[str], world: World) -> str:
        if tokens[1] == 'all' and len(world.player.inventory) > 0:
            current_items = [item for item in world.player.inventory]
            for item in current_items:
                world.drop_item(item.id)
            return f"Dropped \n\t{'\n\t'.join(item.name for item in current_items)}"
        else:
            current_item = world.drop_item(tokens[1])
            return f'Dropped {current_item.name}'

class CheckInventory(NoArgAction):

    def perform(self, raw_text: str, tokens: list[str], world: World) -> str:
        if world.player.inventory:
            return f"You are carrying: \n\t{'\n\t'.join(item.name for item in world.player.inventory)}"
        else:
            return "You are not carrying anything."

class LookAround(Action):
    def understands(self, raw_text: str, tokens: list[str]) -> bool:
        return len(tokens) > 0

    def perform(self, raw_text: str, tokens: list[str], world: World) -> str:
        if len(tokens) == 1:
            return world.describe_room(world.current_room, True)

        if tokens[1] not in item_synonyms:
            return f'There is no {tokens[1]} in the room.' #Possibly replace with 'there is no such item here'.
        ids = lookup_synonyms(tokens[1], world.current_room.items + [item.id for item in world.player.inventory])
        if ids:
            return world.describe_item(world.items[ids[0]])
        return f'There is no {tokens[1]} in the room.'

class Attack(Action):
    def understands(self, raw_text: str, tokens: list[str]) -> bool:
        return len(tokens) > 0

    def best_weapon(self, inventory: list[Item]) -> Weapon | None:
        return max(
            (item for item in inventory if isinstance(item, Weapon)),
            key=lambda w: w.damage_multiplier + w.level_multiplier,
            default=None
        )

    def perform(self, raw_text: str, tokens: list[str], world: World) -> str:
        if tokens[1] in world.current_room.non_playable_characters:
            world.non_playable_characters[tokens[1]].aggressive = True
            return basic_combat(world.player, world.non_playable_characters[tokens[1]],
                                self.best_weapon(world.player.inventory)) + \
                f'\n{world.non_playable_characters[tokens[1]].description()}'
        return f'There is no {tokens[1]} in the room.'

general_actions: dict[str, list[Action]] = {}
combat_actions: dict[str, list[Action]] = {}

def load_actions(path: str):
    with open(path, encoding='utf-8') as f:
        raw = yaml.safe_load(f)

        for classname in raw:
            attrs = raw[classname]
            action = globals()[classname]()
            for synonym in attrs['synonyms']:
                if synonym in general_actions:
                    general_actions[synonym].append(action)
                else:
                    general_actions[synonym] = [action]

                if attrs['combat']:
                    if synonym in combat_actions:
                        combat_actions[synonym].append(action)
                    else:
                        combat_actions[synonym] = [action]


def find_handler(raw_text: str, tokens: list[str], combat_mode: bool = False) -> Action:
    scoped_actions = combat_actions if combat_mode else general_actions
    return next(action for action in scoped_actions[tokens[0]] if action.understands(raw_text, tokens))
    #Todo: Change message when you try to do an invalid action during combat

def handle(raw_text: str, world: World) -> str:
    raw_text = raw_text.lower()
    combat_mode = len([npc for npc in world.current_room.non_playable_characters if world.non_playable_characters[npc].aggressive and world.non_playable_characters[npc].health > 0]) > 0
    tokens = [token for token in raw_text.strip().split(' ') if token and token not in stop_words]
    try:
        return find_handler(raw_text, tokens, combat_mode).perform(raw_text, tokens, world)

    except ValueError as e:
        return e.args[0]
    except StopIteration:
        return "I don't understand that."
    except KeyError:
        return "I don't understand that."
    except IndexError:
        return ''