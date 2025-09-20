from src.models.database import db, BaseModel

class Wallet(BaseModel):
    __tablename__ = 'wallets'
    
    name = db.Column(db.String(100), nullable=False)
    initial_balance = db.Column(db.Numeric(10, 2), nullable=False, default=0.00)
    current_balance = db.Column(db.Numeric(10, 2), nullable=False, default=0.00)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    transactions = db.relationship('Transaction', backref='wallet', lazy=True)
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if self.current_balance is None:
            self.current_balance = self.initial_balance or 0.00
    
    def update_balance(self, amount, operation='add'):
        """Update wallet balance"""
        if operation == 'add':
            self.current_balance = float(self.current_balance) + float(amount)
        elif operation == 'subtract':
            self.current_balance = float(self.current_balance) - float(amount)
        elif operation == 'set':
            self.current_balance = float(amount)
    
    def to_dict(self):
        """Convert wallet to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'initial_balance': float(self.initial_balance),
            'current_balance': float(self.current_balance),
            'user_id': self.user_id,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
