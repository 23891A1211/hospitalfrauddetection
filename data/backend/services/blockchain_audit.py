"""Blockchain-anchored immutable audit trail service."""

import hashlib
import json
from datetime import datetime
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)


class Block:
    """Represents a block in the blockchain audit trail."""
    
    def __init__(self, index: int, timestamp: str, data: Dict, previous_hash: str):
        self.index = index
        self.timestamp = timestamp
        self.data = data
        self.previous_hash = previous_hash
        self.nonce = 0
        self.hash = self.calculate_hash()
    
    def calculate_hash(self) -> str:
        """Calculate SHA-256 hash of the block."""
        block_string = json.dumps({
            'index': self.index,
            'timestamp': self.timestamp,
            'data': self.data,
            'previous_hash': self.previous_hash,
            'nonce': self.nonce
        }, sort_keys=True)
        return hashlib.sha256(block_string.encode()).hexdigest()
    
    def mine_block(self, difficulty: int = 2):
        """Mine block with proof-of-work (simplified)."""
        target = '0' * difficulty
        while self.hash[:difficulty] != target:
            self.nonce += 1
            self.hash = self.calculate_hash()
    
    def to_dict(self) -> Dict:
        """Convert block to dictionary."""
        return {
            'index': self.index,
            'timestamp': self.timestamp,
            'data': self.data,
            'previous_hash': self.previous_hash,
            'nonce': self.nonce,
            'hash': self.hash
        }


class BlockchainAuditTrail:
    """Immutable blockchain-based audit trail for fraud detection."""
    
    def __init__(self):
        self.chain: List[Block] = []
        self.pending_transactions: List[Dict] = []
        self.difficulty = 2
        self.create_genesis_block()
    
    def create_genesis_block(self):
        """Create the first block in the chain."""
        genesis_block = Block(0, datetime.utcnow().isoformat(), {
            'type': 'genesis',
            'message': 'Ayushman Bharat Fraud Detection - Genesis Block'
        }, '0')
        genesis_block.mine_block(self.difficulty)
        self.chain.append(genesis_block)
        logger.info("Genesis block created")
    
    def get_latest_block(self) -> Block:
        """Get the most recent block in the chain."""
        return self.chain[-1]
    
    def add_audit_entry(self, entry_type: str, data: Dict) -> str:
        """
        Add an audit entry to the blockchain.
        
        Args:
            entry_type: Type of audit entry (claim_ingested, fraud_detected, etc.)
            data: Audit data to record
        
        Returns:
            Hash of the created block
        """
        audit_data = {
            'type': entry_type,
            'timestamp': datetime.utcnow().isoformat(),
            'data': data
        }
        
        new_block = Block(
            index=len(self.chain),
            timestamp=datetime.utcnow().isoformat(),
            data=audit_data,
            previous_hash=self.get_latest_block().hash
        )
        
        new_block.mine_block(self.difficulty)
        self.chain.append(new_block)
        
        logger.info(f"Audit entry added: {entry_type} - Block #{new_block.index}")
        return new_block.hash
    
    def verify_chain(self) -> bool:
        """
        Verify the integrity of the blockchain.
        
        Returns:
            True if chain is valid, False otherwise
        """
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i - 1]
            
            # Verify current block's hash
            if current_block.hash != current_block.calculate_hash():
                logger.error(f"Block {i} has been tampered with!")
                return False
            
            # Verify link to previous block
            if current_block.previous_hash != previous_block.hash:
                logger.error(f"Block {i} is not properly linked!")
                return False
        
        logger.info("Blockchain integrity verified")
        return True
    
    def get_audit_trail(self, entry_type: Optional[str] = None) -> List[Dict]:
        """
        Retrieve audit trail entries.
        
        Args:
            entry_type: Filter by entry type (optional)
        
        Returns:
            List of audit entries
        """
        entries = []
        for block in self.chain[1:]:  # Skip genesis block
            if entry_type is None or block.data.get('type') == entry_type:
                entries.append(block.to_dict())
        return entries
    
    def get_claim_history(self, claim_id: str) -> List[Dict]:
        """
        Get complete audit history for a specific claim.
        
        Args:
            claim_id: Claim ID to search for
        
        Returns:
            List of audit entries for the claim
        """
        history = []
        for block in self.chain[1:]:
            if block.data.get('data', {}).get('claim_id') == claim_id:
                history.append(block.to_dict())
        return history
    
    def export_chain(self) -> List[Dict]:
        """Export entire blockchain for backup/analysis."""
        return [block.to_dict() for block in self.chain]
    
    def get_chain_stats(self) -> Dict:
        """Get blockchain statistics."""
        return {
            'total_blocks': len(self.chain),
            'chain_valid': self.verify_chain(),
            'genesis_timestamp': self.chain[0].timestamp,
            'latest_timestamp': self.get_latest_block().timestamp,
            'latest_hash': self.get_latest_block().hash
        }


# Global blockchain instance
audit_blockchain = BlockchainAuditTrail()


def log_claim_ingestion(claim_id: str, claim_data: Dict) -> str:
    """Log claim ingestion to blockchain."""
    return audit_blockchain.add_audit_entry('claim_ingested', {
        'claim_id': claim_id,
        'amount': claim_data.get('claim_amount'),
        'hospital_id': claim_data.get('hospital_id'),
        'patient_id': claim_data.get('patient_id')
    })


def log_fraud_detection(claim_id: str, fraud_data: Dict) -> str:
    """Log fraud detection to blockchain."""
    return audit_blockchain.add_audit_entry('fraud_detected', {
        'claim_id': claim_id,
        'fraud_type': fraud_data.get('fraud_type'),
        'confidence': fraud_data.get('confidence'),
        'risk_score': fraud_data.get('risk_score')
    })


def log_analysis_run(stats: Dict) -> str:
    """Log fraud analysis run to blockchain."""
    return audit_blockchain.add_audit_entry('analysis_run', {
        'total_claims': stats.get('total_claims'),
        'fraud_detected': stats.get('fraud_detected'),
        'timestamp': datetime.utcnow().isoformat()
    })


def verify_audit_integrity() -> bool:
    """Verify blockchain integrity."""
    return audit_blockchain.verify_chain()


def get_audit_trail(entry_type: Optional[str] = None) -> List[Dict]:
    """Get audit trail entries."""
    return audit_blockchain.get_audit_trail(entry_type)


def get_blockchain_stats() -> Dict:
    """Get blockchain statistics."""
    return audit_blockchain.get_chain_stats()
