# Blockchain-Based Research Data Integrity & Publication Timeline System

## Project Overview
This project is an academic prototype of a permissioned blockchain system designed to secure research data integrity and provide a transparent, time-stamped publication timeline. The system focuses on tracking the lifecycle of academic research (creation, updates, submissions, acceptances, and publications) across multiple independent institutional nodes, without using cryptocurrency tokens, wallets, or specialized blockchain SDKs. 

It provides an immutable cryptographic audit trail indicating *who* authored a research piece, *what* the data consisted of (via SHA-256 hashes), and *when* lifecycle events occurred.

## Architecture
The system is built purely in Python using Flask for networking and `hashlib` for cryptography. It operates over standard HTTP APIs.

- **Nodes (`node.py`)**: Each node runs as a separate Flask server simulating an independent research institution.
- **Blockchain Engine (`blockchain.py`)**: Handles the creation of blocks, computing SHA-256 hashes, validation of the cryptographic chain, and Proof-of-Work (PoW) mining.
- **Transactions (`transaction.py`)**: Represents academic lifecycle events strictly. Requires metadata such as `research_id`, `event_type`, and `data_hash`.
- **Peer-to-Peer Networking (`network.py`)**: Implements a simple gossip protocol. When a node mines a block, it aggressively pushes it to other known nodes (`/receive_block`), and automatically requests the longest chain (`/get_chain`) from peers if it needs to resolve forks or tampering.
- **Persistence (`storage.py`)**: Each node maintains an independent local JSON file (`data/blockchain_<port>.json`) acting as its persistent ledger.

### Conceptual Mapping to Ethereum/Solana
Though a simplified educational prototype, this project maps closely to several core mechanisms seen in major public blockchains:
1. **The Mempool (Pending Transactions)**: Just as Ethereum holds unconfirmed transactions in a mempool, our nodes hold `pending_transactions` until a `mine_block` request is executed.
2. **Consensus and "Longest Chain" Rule**: Similar to Nakamoto Consensus (Bitcoin/Ethereum PoW), if a node receives a valid chain longer than its own, it adopts it, discarding its local fork.
3. **Decentralized State Machine**: Ethereum replicates a global state machine across thousands of nodes. Here, we replicate a ledger of academic events across 3 node ports, proving that state consistency can be achieved without central authority.
4. **Gossip Protocol**: Nodes actively broadcast (`broadcast_block`) newly discovered state changes rather than relying on a centralized coordinator.

## Execution Steps

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Start the Nodes
Open **three** separate terminal windows and run one node in each:
**Terminal 1:**
```bash
python node.py -p 5000
```
**Terminal 2:**
```bash
python node.py -p 5001
```
**Terminal 3:**
```bash
python node.py -p 5002
```

### 3. Open the UI Dashboard
The system includes a fully functional, localized web dashboard. Look inside the `frontend/` directory.
1. Double-click the `frontend/index.html` file to open it in your preferred web browser (Chrome, Edge, Firefox, etc.).
2. Because the Python nodes use CORS, the browser can securely push/pull data from them directly.
3. Use the dashboard to submit transactions, mine blocks, and watch the visualizer sync the blockchain across the nodes!

### 4. Interact via API (Optional/Advanced)
Use `curl` or Postman to interact with the network. Since this is a distributed system, you can submit a transaction to Node 5000, mine it there, and watch it propagate to 5001 and 5002.

## API Examples

### Adds a Research Event Transaction
```bash
curl -X POST http://127.0.0.1:5000/add_transaction \
     -H "Content-Type: application/json" \
     -d '{
         "research_id": "RES-2026-991",
         "researcher_name": "Dr. Ada Lovelace",
         "institution": "University of Computation",
         "event_type": "DATA_CREATED",
         "data_hash": "a591a6d40bf420404a011733cfb7b190d62c65bf0bcda32b57b277d9ad9f146e",
         "remarks": "Initial genomic dataset"
     }'
```

### Mine a Block
```bash
curl -X POST http://127.0.0.1:5000/mine_block
```

### Fetch the Chain to Verify Synchronization
Check peer nodes to confirm the generic broadcast was successful:
```bash
curl http://127.0.0.1:5001/get_chain
curl http://127.0.0.1:5002/get_chain
```

### Trigger Conflict Resolution (Tampering Test)
If you manually edit a node's JSON file (`data/blockchain_5001.json`) to simulate tampering, you can trigger a sync to force it to adopt the network's longest valid chain:
```bash
curl -X POST http://127.0.0.1:5001/resolve_conflicts
```

## Demo Video Instructions
To record a successful demonstration video:
1. Show your 3 terminals side-by-side. 
2. Start Node 5000, 5001, and 5002 sequentially. Point out that the `data/` directory generates three individual JSON files.
3. Use a 4th terminal to execute the `curl` POST transaction command to Port 5000.
4. Execute the `curl` POST mine command to Port 5000. Show the logs in Terminals 1, 2, and 3 indicating that the block was created and broadcasted successfully.
5. Manually open `blockchain_5001.json` and change a hash or timestamp to invalidate it, demonstrating a temper attempt.
6. Call `/resolve_conflicts` on Node 5001 and show the logs acknowledging the local chain is invalid/shorter and the node replaced it by syncing from peers.
