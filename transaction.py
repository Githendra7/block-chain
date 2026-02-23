import time
import hashlib
import json
from config import VALID_EVENT_TYPES

class Transaction:
    """
    Represents a research lifecycle event transaction.
    """
    def __init__(self, research_id, researcher_name, institution, event_type, data_hash, remarks, timestamp=None):
        if event_type not in VALID_EVENT_TYPES:
            raise ValueError(f"Invalid event type: {event_type}. Must be one of {VALID_EVENT_TYPES}")
        
        self.research_id = research_id
        self.researcher_name = researcher_name
        self.institution = institution
        self.event_type = event_type
        self.data_hash = data_hash
        self.remarks = remarks
        # Use provided timestamp or current UNIX epoch
        self.timestamp = timestamp if timestamp is not None else time.time()

    def to_dict(self):
        """
        Serializes the transaction into a dictionary format.
        """
        return {
            "research_id": self.research_id,
            "researcher_name": self.researcher_name,
            "institution": self.institution,
            "event_type": self.event_type,
            "data_hash": self.data_hash,
            "timestamp": self.timestamp,
            "remarks": self.remarks
        }

    @classmethod
    def from_dict(cls, data):
        """
        Reconstructs a Transaction object from a dictionary.
        """
        return cls(
            research_id=data["research_id"],
            researcher_name=data["researcher_name"],
            institution=data["institution"],
            event_type=data["event_type"],
            data_hash=data["data_hash"],
            remarks=data.get("remarks", ""),
            timestamp=data["timestamp"]
        )

    def compute_hash(self):
        """
        Computes SHA-256 hash of the transaction dict.
        Useful for internal integrity checks if needed.
        """
        tx_string = json.dumps(self.to_dict(), sort_keys=True)
        return hashlib.sha256(tx_string.encode('utf-8')).hexdigest()
