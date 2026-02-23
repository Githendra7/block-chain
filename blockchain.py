import time
import hashlib
import json
from config import POW_PREFIX
from transaction import Transaction
from storage import save_chain_to_disk, load_chain_from_disk

class Block:
    """
    Represents a single block in the blockchain.
    """
    def __init__(self, index, transactions, previous_hash, nonce=0, timestamp=None, current_hash=None):
        self.index = index
        # Expecting a list of Transaction dicts
        self.transactions = transactions
        self.previous_hash = previous_hash
        self.nonce = nonce
        self.timestamp = timestamp if timestamp is not None else time.time()
        self.current_hash = current_hash if current_hash is not None else self.compute_hash()

    def compute_hash(self):
        """
        Computes the SHA-256 hash of the block contents.
        """
        block_string = json.dumps(self.to_dict(include_hash=False), sort_keys=True)
        return hashlib.sha256(block_string.encode('utf-8')).hexdigest()

    def to_dict(self, include_hash=True):
        """
        Serializes the block into a dictionary.
        """
        data = {
            "index": self.index,
            "timestamp": self.timestamp,
            "transactions": self.transactions,
            "previous_hash": self.previous_hash,
            "nonce": self.nonce
        }
        if include_hash:
            data["current_hash"] = self.current_hash
        return data

    @classmethod
    def from_dict(cls, data):
        """
        Reconstructs a Block object from a dictionary.
        """
        return cls(
            index=data["index"],
            transactions=data["transactions"],
            previous_hash=data["previous_hash"],
            nonce=data["nonce"],
            timestamp=data["timestamp"],
            current_hash=data["current_hash"]
        )

class Blockchain:
    """
    Manages the overall blockchain state.
    """
    def __init__(self, port):
        self.port = port
        self.chain = []
        self.pending_transactions = []
        
        # Try to load existing local chain
        loaded_chain_data = load_chain_from_disk(self.port)
        if loaded_chain_data:
            self.chain = [Block.from_dict(b) for b in loaded_chain_data]
            print(f"[Node {self.port}] Loaded existing chain of length {len(self.chain)}")
        else:
            # Create genesis block if no chain exists
            print(f"[Node {self.port}] No existing chain found. Creating genesis block.")
            self.create_genesis_block()

    def create_genesis_block(self):
        """
        Generates the first block of the chain with a predefined previous_hash.
        """
        genesis_block = Block(index=0, transactions=[], previous_hash="0")
        genesis_block.current_hash = genesis_block.compute_hash()
        self.chain.append(genesis_block)
        self.save_chain()

    def save_chain(self):
        """
        Uses the storage wrapper to save the current chain to disk.
        """
        chain_data = [block.to_dict() for block in self.chain]
        save_chain_to_disk(chain_data, self.port)

    @property
    def last_block(self):
        return self.chain[-1]

    def add_transaction(self, transaction: Transaction):
        """
        Adds a new transaction to the pending transactions pool.
        """
        self.pending_transactions.append(transaction.to_dict())
        return self.last_block.index + 1

    def proof_of_work(self, block):
        """
        Simplistic Proof of Work: Finds a nonce such that the block's hash starts with POW_PREFIX.
        """
        block.nonce = 0
        computed_hash = block.compute_hash()
        while not computed_hash.startswith(POW_PREFIX):
            block.nonce += 1
            computed_hash = block.compute_hash()
        return computed_hash

    def mine_block(self):
        """
        Mines a new block containing all pending transactions.
        """
        if not self.pending_transactions:
            return None

        # Gather transactions and create the new block
        last_block = self.last_block
        new_block = Block(
            index=last_block.index + 1,
            transactions=self.pending_transactions,
            previous_hash=last_block.current_hash
        )

        # Compute valid hash through PoW
        proof_hash = self.proof_of_work(new_block)
        new_block.current_hash = proof_hash

        # Add to chain, clear pending, and save
        self.chain.append(new_block)
        self.pending_transactions = []
        self.save_chain()

        return new_block

    @classmethod
    def is_valid_chain(cls, chain):
        """
        Validates the structure, hashes, and proof-of-work of an entire chain list.
        """
        # Ensure genesis block matches expectations
        previous_block = chain[0]
        if previous_block.index != 0 or previous_block.previous_hash != "0":
            return False

        current_index = 1
        while current_index < len(chain):
            block = chain[current_index]
            
            # 1. Verify index sequence
            if block.index != previous_block.index + 1:
                print(f"Index mismatch at block {current_index}")
                return False
                
            # 2. Verify previous_hash link
            if block.previous_hash != previous_block.current_hash:
                print(f"Previous hash mismatch at block {current_index}")
                return False

            # 3. Verify timestamp is progressive (allowing equal timestamps just in case)
            if block.timestamp < previous_block.timestamp:
                print(f"Timestamp progression fault at block {current_index}")
                return False

            # 4. Verify PoW constraint
            if not block.current_hash.startswith(POW_PREFIX):
                print(f"Proof of Work failure at block {current_index}")
                return False

            # 5. Verify computed hash matches stored hash
            recomputed_hash = block.compute_hash()
            if block.current_hash != recomputed_hash:
                print(f"Hash mismatch at block {current_index}: stored {block.current_hash} vs computed {recomputed_hash}")
                return False

            previous_block = block
            current_index += 1

        return True

    def replace_chain(self, new_chain_data):
        """
        Attempts to replace the local chain with a newly received longer and valid chain.
        """
        new_chain = [Block.from_dict(b) for b in new_chain_data]
        
        # The chain must be longer and valid
        if len(new_chain) > len(self.chain) and self.is_valid_chain(new_chain):
            self.chain = new_chain
            self.save_chain()
            return True
        return False
        
    def add_received_block(self, block_data):
        """
        Appends a newly broadcasted block if it logically follows our local chain.
        """
        new_block = Block.from_dict(block_data)
        
        # It must link to our last block
        if new_block.previous_hash != self.last_block.current_hash:
            return False
            
        # It must have correct index
        if new_block.index != self.last_block.index + 1:
            return False
            
        # It must satisfy PoW
        if not new_block.current_hash.startswith(POW_PREFIX):
            return False
            
        # Computed hash must match
        if new_block.current_hash != new_block.compute_hash():
            return False

        # Add to chain and save
        self.chain.append(new_block)
        
        # Simple reconciliation of pending txs: remove any that were included in this block
        included_hashes = [tx["data_hash"] for tx in new_block.transactions]
        self.pending_transactions = [
            tx for tx in self.pending_transactions if tx["data_hash"] not in included_hashes
        ]
        
        self.save_chain()
        return True
