import yaml
from functools import cache
from pathlib import Path

@cache
def get_configs(filename):
    filename= filename.strip()
    CONFIG_DIR = Path(__file__).parent.parent/"configs"
    with open(CONFIG_DIR/f"{filename}.yml") as f:
        config = yaml.safe_load(f)
        return config

