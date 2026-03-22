"""Functions for loading simulation configurations from YAML files."""
import os
import yaml


def load_configurations(configurations_folder_path: str) -> tuple[dict, list[dict[str, dict]]]:
    """Load configurations from YAML files in the specified folder path."""

    config_files = [f for f in os.listdir(configurations_folder_path) if f.endswith('.yaml')]
    houses = {}

    for config_file in config_files:
        if config_file == 'config_simulation.yaml':
            with open(os.path.join(configurations_folder_path, config_file), 'r') as file:
                config_simulation = yaml.safe_load(file)
            continue

        try: #save all house configs in one dictionary with id as key
            config_path = os.path.join(configurations_folder_path, config_file)
            with open(config_path, 'r') as file:
                config_data = yaml.safe_load(file)
                config_id = config_data["InitializationSettings"]["id"]
                houses[config_id] = config_data
            continue
            
        except KeyError as e:
            raise KeyError(f"Configuration file {config_file} is missing the 'config_id' key.") from e
    
    return config_simulation, houses