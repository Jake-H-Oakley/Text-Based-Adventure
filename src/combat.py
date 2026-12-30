from random import random
from world import *

def basic_combat(player: Player, enemy: Npc, weapon: Weapon | None) -> str:
    player_level_multiplier = weapon.level_multiplier if weapon else 1.0
    player_damage_multiplier = weapon.damage_multiplier if weapon else 1.0
    weapon_description = f' using the {weapon.name}' if weapon else ''
    if player.level * random() * player_level_multiplier >= enemy.level * random():
        enemy.health -= player.damage * (0.25 + random()) * player_damage_multiplier
        if enemy.health <= 0:
            return f'You have killed the {enemy.name}{weapon_description}'
        else:
            return f'You have damaged the {enemy.name}{weapon_description}.'
    else:
        player.health -= enemy.damage * (0.25 + random())
        if player.health <= 0:
            return f'The {enemy.name} has killed you.'
        else:
            return f'The {enemy.name} landed a blow on you.' #Todo: Add more attack messages through yaml.

#Todo: Turn based combat