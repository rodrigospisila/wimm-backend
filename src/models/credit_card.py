from src.models.database import db, BaseModel
from datetime import datetime, timedelta

class CreditCard(BaseModel):
    __tablename__ = 'credit_cards'
    
    name = db.Column(db.String(100), nullable=False)
    limit = db.Column(db.Numeric(10, 2), nullable=False)
    closing_day = db.Column(db.Integer, nullable=False)  # Day of month (1-28)
    due_day = db.Column(db.Integer, nullable=False)      # Day of month (1-31)
    bank_code = db.Column(db.String(10), nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    card_transactions = db.relationship('CardTransaction', backref='credit_card', lazy=True, cascade='all, delete-orphan')
    installments = db.relationship('Installment', backref='credit_card', lazy=True, cascade='all, delete-orphan')
    
    def get_current_bill_amount(self):
        """Calculate current bill amount"""
        today = datetime.now()
        
        # Calculate current billing period
        if today.day >= self.closing_day:
            # Current month billing period
            start_date = datetime(today.year, today.month, self.closing_day)
            if today.month == 12:
                end_date = datetime(today.year + 1, 1, self.closing_day) - timedelta(days=1)
            else:
                end_date = datetime(today.year, today.month + 1, self.closing_day) - timedelta(days=1)
        else:
            # Previous month billing period
            if today.month == 1:
                start_date = datetime(today.year - 1, 12, self.closing_day)
            else:
                start_date = datetime(today.year, today.month - 1, self.closing_day)
            end_date = datetime(today.year, today.month, self.closing_day) - timedelta(days=1)
        
        # Sum transactions in current billing period
        total = 0
        for transaction in self.card_transactions:
            if start_date <= transaction.date <= end_date:
                total += float(transaction.amount)
        
        # Add installments for current period
        for installment in self.installments:
            if installment.is_active_for_period(start_date, end_date):
                total += float(installment.installment_amount)
        
        return total
    
    def get_available_limit(self):
        """Calculate available credit limit"""
        current_bill = self.get_current_bill_amount()
        return float(self.limit) - current_bill
    
    def to_dict(self):
        """Convert credit card to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'limit': float(self.limit),
            'closing_day': self.closing_day,
            'due_day': self.due_day,
            'bank_code': self.bank_code,
            'user_id': self.user_id,
            'is_active': self.is_active,
            'current_bill_amount': self.get_current_bill_amount(),
            'available_limit': self.get_available_limit(),
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class CardTransaction(BaseModel):
    __tablename__ = 'card_transactions'
    
    description = db.Column(db.String(255), nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    # Foreign Keys
    credit_card_id = db.Column(db.Integer, db.ForeignKey('credit_cards.id'), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)
    subcategory_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    installment_id = db.Column(db.Integer, db.ForeignKey('installments.id'), nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Additional fields
    notes = db.Column(db.Text, nullable=True)
    
    # Relationships
    category = db.relationship('Category', foreign_keys=[category_id], backref='card_transactions')
    subcategory = db.relationship('Category', foreign_keys=[subcategory_id], backref='card_subcategory_transactions')
    installment = db.relationship('Installment', backref='card_transactions')
    
    def to_dict(self):
        """Convert card transaction to dictionary"""
        return {
            'id': self.id,
            'description': self.description,
            'amount': float(self.amount),
            'date': self.date.isoformat() if self.date else None,
            'credit_card_id': self.credit_card_id,
            'category_id': self.category_id,
            'subcategory_id': self.subcategory_id,
            'installment_id': self.installment_id,
            'user_id': self.user_id,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class Installment(BaseModel):
    __tablename__ = 'installments'
    
    description = db.Column(db.String(255), nullable=False)
    total_amount = db.Column(db.Numeric(10, 2), nullable=False)
    installment_count = db.Column(db.Integer, nullable=False)
    current_installment = db.Column(db.Integer, default=1)
    installment_amount = db.Column(db.Numeric(10, 2), nullable=False)
    start_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    # Foreign Keys
    credit_card_id = db.Column(db.Integer, db.ForeignKey('credit_cards.id'), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)
    subcategory_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Relationships
    category = db.relationship('Category', foreign_keys=[category_id], backref='installments')
    subcategory = db.relationship('Category', foreign_keys=[subcategory_id], backref='installment_subcategories')
    
    def is_active_for_period(self, start_date, end_date):
        """Check if installment is active for given period"""
        installment_date = self.start_date
        for i in range(self.installment_count):
            if start_date <= installment_date <= end_date:
                return True
            # Move to next month
            if installment_date.month == 12:
                installment_date = installment_date.replace(year=installment_date.year + 1, month=1)
            else:
                installment_date = installment_date.replace(month=installment_date.month + 1)
        return False
    
    def to_dict(self):
        """Convert installment to dictionary"""
        return {
            'id': self.id,
            'description': self.description,
            'total_amount': float(self.total_amount),
            'installment_count': self.installment_count,
            'current_installment': self.current_installment,
            'installment_amount': float(self.installment_amount),
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'credit_card_id': self.credit_card_id,
            'category_id': self.category_id,
            'subcategory_id': self.subcategory_id,
            'user_id': self.user_id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
