import requests
from config import DEFAULT_PEERS

def get_other_peers(current_port):
    """
    Returns a list of peer URLs excluding the current node.
    """
    current_node_url = f"http://127.0.0.1:{current_port}"
    return [peer for peer in DEFAULT_PEERS if peer != current_node_url]

def broadcast_block(block_data, current_port):
    """
    Pushes a newly mined block to all other known nodes in the network.
    """
    peers = get_other_peers(current_port)
    successful_broadcasts = 0

    for peer in peers:
        url = f"{peer}/receive_block"
        try:
            response = requests.post(url, json=block_data, timeout=3)
            if response.status_code == 201:
                successful_broadcasts += 1
                print(f"[Node {current_port}] Successfully broadcasted block to {peer}")
            else:
                print(f"[Node {current_port}] Failed to broadcast to {peer}: {response.text}")
        except requests.exceptions.RequestException as e:
            print(f"[Node {current_port}] Peer {peer} is unreachable for broadcast. Error: {e}")

    return successful_broadcasts

def fetch_longest_chain(current_port):
    """
    Contacts peers to find and return the longest valid chain in the network.
    """
    peers = get_other_peers(current_port)
    longest_chain = None
    max_length = 0

    for peer in peers:
        url = f"{peer}/get_chain"
        try:
            response = requests.get(url, timeout=3)
            if response.status_code == 200:
                data = response.json()
                chain = data.get("chain")
                length = data.get("length")

                if chain and length > max_length:
                    max_length = length
                    longest_chain = chain
        except requests.exceptions.RequestException as e:
            print(f"[Node {current_port}] Peer {peer} is unreachable for chain sync. Error: {e}")

    return longest_chain
