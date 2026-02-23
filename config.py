import os

# Base directory for the project
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Data directory where blockchain JSON files will be stored
DATA_DIR = os.path.join(BASE_DIR, 'data')

# Proof of Work difficulty (e.g., number of leading zeros in hash)
POW_DIFFICULTY = 4
POW_PREFIX = "0" * POW_DIFFICULTY

# Valid event types for research transactions
VALID_EVENT_TYPES = [
    "DATA_CREATED",
    "DATA_UPDATED", 
    "PAPER_SUBMITTED", 
    "PAPER_ACCEPTED", 
    "PAPER_PUBLISHED"
]

# Configured Peers (can be expanded dynamically in a real system)
# We assume the user runs 3 nodes on these ports locally.
DEFAULT_PEERS = [
    "http://127.0.0.1:5000",
    "http://127.0.0.1:5001",
    "http://127.0.0.1:5002"
]
