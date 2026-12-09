from dataclasses import dataclass, field
import yaml
import logging
log = logging.getLogger(__name__)


@dataclass(frozen=True)
class Item:
    id: str
    name: str
    description: str

def load_world(path: str) -> None:
    with open(path, encoding="utf-8") as f:
        raw = yaml.safe_load(f)

    items = {k: Item(k, **v) for k, v in raw.get("items", {}).items()}
    log.info(f"Loaded {len(items)} items from {path}")
    log.info(items["lantern"].description)

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    load_world("../config/basic.yaml")
