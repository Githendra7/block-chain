from flask_cors import CORS
import argparse
from flask import Flask, jsonify, request
from blockchain import Blockchain
from transaction import Transaction
import network

app = Flask(__name__)
CORS(app)
node_blockchain = None
PORT = None

@app.route('/health', methods=['GET'])
def health_check():
    """Simple endpoint to verify the node is alive."""
    return jsonify({"status": "healthy", "port": PORT}), 200

@app.route('/add_transaction', methods=['POST'])
def add_transaction():
    """
    Accepts a new research event.
    Expected JSON body:
    {
        "research_id": "REQ-1234",
        "researcher_name": "Dr. Smith",
        "institution": "University of Tech",
        "event_type": "DATA_CREATED",
        "data_hash": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
        "remarks": "Initial genomic sequence upload"
    }
    """
    data = request.get_json()
    
    required_fields = ["research_id", "researcher_name", "institution", "event_type", "data_hash"]
    if not all(field in data for field in required_fields):
        return jsonify({"message": "Missing mandatory fields"}), 400

    try:
        tx = Transaction(
            research_id=data["research_id"],
            researcher_name=data["researcher_name"],
            institution=data["institution"],
            event_type=data["event_type"],
            data_hash=data["data_hash"],
            remarks=data.get("remarks", "")
        )
        
        index = node_blockchain.add_transaction(tx)
        response = {"message": f"Transaction will be added to Block {index}"}
        return jsonify(response), 201
    except ValueError as e:
        return jsonify({"message": str(e)}), 400

@app.route('/mine_block', methods=['POST', 'GET'])
def mine_block():
    """
    Mines pending transactions into a new block using PoW.
    Broadcasts the newly mined block to peers.
    """
    if not node_blockchain.pending_transactions:
        return jsonify({"message": "No pending transactions to mine"}), 400

    new_block = node_blockchain.mine_block()
    
    if new_block:
        block_data = new_block.to_dict()
        # Broadcast immediately to gossip with peers
        network.broadcast_block(block_data, PORT)
        
        response = {
            "message": "New Block Forged successfully",
            "block": block_data
        }
        return jsonify(response), 200
    else:
        return jsonify({"message": "Mining failed"}), 500

@app.route('/receive_block', methods=['POST'])
def receive_block():
    """
    Endpoint for peers to push a newly mined block.
    """
    block_data = request.get_json()
    if not block_data:
        return jsonify({"message": "Invalid block data"}), 400

    added = node_blockchain.add_received_block(block_data)
    
    if added:
        return jsonify({"message": "Block appended successfully"}), 201
    else:
        return jsonify({"message": "Block discarded (invalid, out of order, or conflicting)"}), 400

@app.route('/get_chain', methods=['GET'])
def get_chain():
    """
    Returns the full local ledger.
    """
    chain_data = [block.to_dict() for block in node_blockchain.chain]
    response = {
        "chain": chain_data,
        "length": len(chain_data)
    }
    return jsonify(response), 200

@app.route('/resolve_conflicts', methods=['GET', 'POST'])
def resolve_conflicts():
    """
    Synchronizes the local chain with the longest valid chain in the peer network.
    Useful for resolving forks or repairing a corrupted node.
    """
    longest_chain = network.fetch_longest_chain(PORT)
    
    if longest_chain:
        replaced = node_blockchain.replace_chain(longest_chain)
        if replaced:
            response = {"message": "Our chain was replaced with a valid longer chain from peers.", "new_chain": longest_chain}
            return jsonify(response), 200
            
    response = {"message": "Our chain is authoritative or no valid longer chains found.", "chain": [block.to_dict() for block in node_blockchain.chain]}
    return jsonify(response), 200

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Run a Blockchain Node")
    parser.add_argument('-p', '--port', type=int, default=5000, help="Port to run the node on")
    args = parser.parse_args()
    
    PORT = args.port
    print(f"Starting Node on port {PORT}...")
    
    # Initialize Blockchain instance for this specific node
    node_blockchain = Blockchain(port=PORT)
    
    # Sync with network as a first step (find longest chain)
    print(f"Attempting initial network sync for Node {PORT}...")
    longest_chain = network.fetch_longest_chain(PORT)
    if longest_chain:
        node_blockchain.replace_chain(longest_chain)
        print(f"Node {PORT} synced successfully with network chain of length {len(longest_chain)}")
    else:
        print(f"Node {PORT} is running authoritative local chain of length {len(node_blockchain.chain)}")
        
    # Start the Flask app
    app.run(host='0.0.0.0', port=PORT, threaded=True)
