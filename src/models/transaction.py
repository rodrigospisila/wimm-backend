from src.models.database import db, BaseModel
from enum import Enum
from datetime import datetime

class TransactionType(Enum):
    INCOME = "income"
    EXPENSE = "expense"
    TRANSFER = "transfer"

class Transaction(BaseModel):
    __tablename__ = 'transactions'
    
    description = db.Column(db.String(255), nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    type = db.Column(db.Enum(TransactionType), nullable=False)
    
    # Foreign Keys
    wallet_id = db.Column(db.Integer, db.ForeignKey('wallets.id'), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)
    subcategory_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    transfer_to_wallet_id = db.Column(db.Integer, db.ForeignKey('wallets.id'), nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Additional fields
    notes = db.Column(db.Text, nullable=True)
    is_pending_sync = db.Column(db.Boolean, default=False)
    
    # Relationships
    subcategory = db.relationship('Category', foreign_keys=[subcategory_id], backref='subcategory_transactions')
    transfer_to_wallet = db.relationship('Wallet', foreign_keys=[transfer_to_wallet_id], backref='transfer_transactions')
    
    def to_dict(self):
        """Convert transaction to dictionary"""
        return {
            'id': self.id,
            'description': self.description,
            'amount': float(self.amount),
            'date': self.date.isoformat() if self.date else None,
            'type': self.type.value if self.type else None,
            'wallet_id': self.wallet_id,
            'category_id': self.category_id,
            'subcategory_id': self.subcategory_id,
            'transfer_to_wallet_id': self.transfer_to_wallet_id,
            'user_id': self.user_id,
            'notes': self.notes,
            'is_pending_sync': self.is_pending_sync,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
