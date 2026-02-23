import subprocess
import time
import requests
import sys

def verify():
    print("Starting 3 nodes...")
    # Clean up data dir before test
    import os
    import shutil
    if os.path.exists('data'):
        shutil.rmtree('data')
        
    p1 = subprocess.Popen([sys.executable, 'node.py', '-p', '5000'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    p2 = subprocess.Popen([sys.executable, 'node.py', '-p', '5001'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    p3 = subprocess.Popen([sys.executable, 'node.py', '-p', '5002'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    try:
        time.sleep(4) # Wait for nodes to initialize
        
        print("\n--- Testing: Node Starts Correctly ---")
        health = requests.get('http://127.0.0.1:5000/health').json()
        print(f"Node 5000 health: {health}")
        
        print("\n--- Testing: Accept Transaction ---")
        tx_data = {
            "research_id": "RES-TEST-1",
            "researcher_name": "Test User",
            "institution": "Test Inst",
            "event_type": "DATA_CREATED",
            "data_hash": "a591a6d40bf420404a011733cfb7b190d62c65bf0bcda32b57b277d9ad9f146e",
            "remarks": "Test dataset"
        }
        res = requests.post('http://127.0.0.1:5000/add_transaction', json=tx_data).json()
        print(f"Add transaction: {res}")
        
        print("\n--- Testing: Mine Block & Gossip ---")
        res = requests.post('http://127.0.0.1:5000/mine_block').json()
        print(f"Mine block: {res['message']}")
        
        time.sleep(2) # Wait for gossip broadcast
        
        print("\n--- Testing: Chain Sync on Peer 5001 ---")
        chain_5001 = requests.get('http://127.0.0.1:5001/get_chain').json()
        print(f"Node 5001 chain length: {chain_5001['length']}")
        
        print("\n--- Testing: Chain Sync on Peer 5002 ---")
        chain_5002 = requests.get('http://127.0.0.1:5002/get_chain').json()
        print(f"Node 5002 chain length: {chain_5002['length']}")
        
        # Test tamper
        print("\n--- Testing: Tamper Resistance (Manually modifying 5001 ledger) ---")
        import json
        with open('data/blockchain_5001.json', 'r') as f:
            corrupted_data = json.load(f)
        
        # Alter the hash of the genesis block to invalidate the chain
        corrupted_data[0]["current_hash"] = "tampered_hash_123"
        with open('data/blockchain_5001.json', 'w') as f:
            json.dump(corrupted_data, f)
            
        # Restart node 5001 or just call resolve_conflicts
        print("Calling /resolve_conflicts on node 5001...")
        resolve_res = requests.post('http://127.0.0.1:5001/resolve_conflicts').json()
        print(f"Resolve result message: {resolve_res['message']}")
        
        # Verify it fixed it
        with open('data/blockchain_5001.json', 'r') as f:
            fixed_data = json.load(f)
        print(f"Is fixed? {fixed_data[0]['current_hash'] != 'tampered_hash_123'}")

    finally:
        print("\nTerminating nodes...")
        p1.terminate()
        p2.terminate()
        p3.terminate()
        
if __name__ == '__main__':
    verify()
