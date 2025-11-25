import importlib
import yaml
import os

FETCHER_CONFIG_PATH = os.path.join(os.path.dirname(__file__), "fetcher_config.yaml")

def load_fetcher_config():
    with open(FETCHER_CONFIG_PATH, "r") as f:
        return yaml.safe_load(f)

def get_available_fetchers():
    config = load_fetcher_config()
    return list(config.keys())

def load_fetcher_instances(fetcher_key, *args, **kwargs):
    config = load_fetcher_config()
    if fetcher_key not in config:
        raise ValueError(f"Fetcher '{fetcher_key}' not found in config")
    
    module_path = config[fetcher_key]["module"]
    class_name = config[fetcher_key]["class"]

    module = importlib.import_module(module_path)
    fetcher_class = getattr(module, class_name)
    print(fetcher_class)
    return fetcher_class(*args, **kwargs)