from actions import *
from world import *
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
BASIC_CONFIG = ROOT / "config" / "basic.yaml"

def main():
    world = load_world(str(BASIC_CONFIG))
    print(handle('look', world))
    text = ''
    while text != 'exit':
        text = input('> ')
        if text == 'exit':
            exit()
        else:
            print(handle(text, world))


if __name__ == "__main__":
    main()