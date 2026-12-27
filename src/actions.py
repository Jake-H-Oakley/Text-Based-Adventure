from world import *
from world import Item
from combat import *

#Todo: Externalise stop words
stop_words: set[str] = {'at', 'of', 'a', 'the'}

class Action:
    def understands(self, raw_text: str, tokens: list[str]) -> bool:
        raise NotImplementedError('Not implemented.')

    def perform(self, raw_text: str, tokens: list[str], world: World) -> str:
        raise NotImplementedError('Not implemented.')


class Movement(Action):
    def __init__(self):
        self.legal_directions = {k: v for k, v in Direction.__members__.items()} | {v.value: v for k, v in Direction.__members__.items()}

    def understands(self, raw_text: str, tokens: list[str]) -> bool:
        return len(tokens) == 1 and tokens[0].lower() in self.legal_directions

    def perform(self, raw_text: str, tokens: list[str], world: World) -> str:
        world.navigate(self.legal_directions[tokens[0].lower()])
        return world.describe_room(world.current_room)

class PickUp(Action):

    def understands(self, raw_text: str, tokens: list[str]) -> bool:
        return len(tokens) > 0 and tokens[0] == 'take'

    def perform(self, raw_text: str, tokens: list[str], world: World) -> str:
        world.pick_up(tokens[1])
        return f'Picked up {tokens[1]}' #Todo: change to item name rather than token
                                        #Todo: take all command

class Drop(Action):

    def understands(self, raw_text: str, tokens: list[str]) -> bool:
        return len(tokens) > 0 and tokens[0] == 'drop'

    def perform(self, raw_text: str, tokens: list[str], world: World) -> str:
        if tokens[1] == 'all' and len(world.player.inventory) > 0:
            current_items = [item for item in world.player.inventory]
            for item in current_items:
                world.drop_item(item.id)
            return f"Dropped \n\t{'\n\t'.join(item.name for item in current_items)}"
        else:
            current_item = world.drop_item(tokens[1]) #Todo: change to item name rather than token
            return f'Dropped {current_item.name}'

class CheckInventory(Action):

    def understands(self, raw_text: str, tokens: list[str]) -> bool:
        return len(tokens) == 1 and tokens[0].startswith('inv')

    def perform(self, raw_text: str, tokens: list[str], world: World) -> str:
        if world.player.inventory:
            return f"You are carrying: \n\t{'\n\t'.join(item.name for item in world.player.inventory)}"
        else:
            return "You are not carrying anything."

class LookAround(Action):
    def understands(self, raw_text: str, tokens: list[str]) -> bool:
        return len(tokens) > 0 and (tokens[0] == 'examine' or tokens[0] == 'look')

    def perform(self, raw_text: str, tokens: list[str], world: World) -> str:
        if len(tokens) == 1:
            return world.describe_room(world.current_room, True)
        if len(tokens) == 2 and tokens[1] in world.items and (tokens[1] in world.current_room.items or world.items[tokens[1]] in world.player.inventory):
            return world.describe_item(world.items[tokens[1]])
        return 'To do' #Todo: Item not in room message

class Attack(Action):
    def understands(self, raw_text: str, tokens: list[str]) -> bool:
        return len(tokens) > 0 and tokens[0] == 'attack'

    def best_weapon(self, inventory: list[Item]) -> Weapon | None:
        return max(
            (item for item in inventory if isinstance(item, Weapon)),
            key=lambda w: w.damage_multiplier + w.level_multiplier,
            default=None
        )

    def perform(self, raw_text: str, tokens: list[str], world: World) -> str:
        if tokens[1] in world.current_room.non_playable_characters:
            return basic_combat(world.player, world.non_playable_characters[tokens[1]],
                                self.best_weapon(world.player.inventory)) + \
                f'\n{world.non_playable_characters[tokens[1]].description()}'
        return f'There is no {tokens[1]} in the room.'


all_actions: list[Action] = [
    Movement(),
    PickUp(),
    Drop(),
    CheckInventory(),
    LookAround(),
    Attack(),
]
#Todo: Make a different set of actions available when in combat

def find_handler(raw_text: str, tokens: list[str]) -> Action:
    return next(action for action in all_actions if action.understands(raw_text, tokens))

def handle(raw_text: str, world: World) -> str:
    raw_text = raw_text.lower()
    tokens = [token for token in raw_text.strip().split(' ') if token and token not in stop_words]
    try:
        return find_handler(raw_text, tokens).perform(raw_text, tokens, world)

    except ValueError as e:
        return e.args[0]
    except StopIteration:
        return "I don't understand that."