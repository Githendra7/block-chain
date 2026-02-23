import requests
import time

def run_test():
    base_url_5000 = "http://127.0.0.1:5000"
    base_url_5001 = "http://127.0.0.1:5001"
    base_url_5002 = "http://127.0.0.1:5002"

    print("--- 1. Testing /health ---")
    print(requests.get(f"{base_url_5000}/health").json())

    print("\n--- 2. Testing /add_transaction on Node 5000 ---")
    tx_data = {
        "research_id": "RES-2026-991",
        "researcher_name": "Dr. Ada Lovelace",
        "institution": "University of Computation",
        "event_type": "DATA_CREATED",
        "data_hash": "a591a6d40bf420404a011733cfb7b190d62c65bf0bcda32b57b277d9ad9f146e",
        "remarks": "Initial genomic dataset"
    }
    resp = requests.post(f"{base_url_5000}/add_transaction", json=tx_data)
    print(resp.json())

    print("\n--- 3. Testing /mine_block on Node 5000 ---")
    resp = requests.post(f"{base_url_5000}/mine_block")
    print(resp.json())

    # Wait a moment for gossip to propagate
    time.sleep(1)

    print("\n--- 4. Checking /get_chain on Node 5001 ---")
    resp = requests.get(f"{base_url_5001}/get_chain")
    print(f"Chain length: {resp.json()['length']}")

    print("\n--- 5. Checking /get_chain on Node 5002 ---")
    resp = requests.get(f"{base_url_5002}/get_chain")
    print(f"Chain length: {resp.json()['length']}")

if __name__ == "__main__":
    run_test()
