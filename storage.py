import os
import json
from config import DATA_DIR
from transaction import Transaction

def init_storage():
    """
    Safely creates the default data directory if it does not exist.
    """
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR, exist_ok=True)

def get_node_file_path(port):
    """
    Constructs the specific ledger JSON persistence path for a single node port.
    """
    return os.path.join(DATA_DIR, f"blockchain_{port}.json")

def save_chain_to_disk(chain_data, port):
    """
    Overwrites the local file to store the active chain state.
    Expected to be a list of block dictionaries.
    """
    init_storage()
    file_path = get_node_file_path(port)
    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(chain_data, file, indent=4)

def load_chain_from_disk(port):
    """
    Reads the ledger from disk for a specific node and returns it.
    If it does not exist, returns an empty list.
    """
    file_path = get_node_file_path(port)
    if not os.path.exists(file_path):
        return []
    
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            return json.load(file)
    except Exception as e:
        print(f"Error loading blockchain file for port {port}: {e}")
        return []
