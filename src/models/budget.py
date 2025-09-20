from src.models.database import db, BaseModel
from datetime import datetime

class Budget(BaseModel):
    __tablename__ = 'budgets'
    
    monthly_limit = db.Column(db.Numeric(10, 2), nullable=False)
    current_spent = db.Column(db.Numeric(10, 2), default=0.00)
    month = db.Column(db.Integer, nullable=False)  # 1-12
    year = db.Column(db.Integer, nullable=False)
    
    # Foreign Keys
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)
    subcategory_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Relationships
    subcategory = db.relationship('Category', foreign_keys=[subcategory_id], backref='budget_subcategories')
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.month:
            self.month = datetime.now().month
        if not self.year:
            self.year = datetime.now().year
    
    def get_percentage_used(self):
        """Calculate percentage of budget used"""
        if float(self.monthly_limit) == 0:
            return 0
        return (float(self.current_spent) / float(self.monthly_limit)) * 100
    
    def get_remaining_amount(self):
        """Calculate remaining budget amount"""
        return float(self.monthly_limit) - float(self.current_spent)
    
    def is_over_budget(self):
        """Check if budget is exceeded"""
        return float(self.current_spent) > float(self.monthly_limit)
    
    def is_near_limit(self, threshold=0.8):
        """Check if budget is near limit (default 80%)"""
        return self.get_percentage_used() >= (threshold * 100)
    
    def to_dict(self):
        """Convert budget to dictionary"""
        return {
            'id': self.id,
            'monthly_limit': float(self.monthly_limit),
            'current_spent': float(self.current_spent),
            'month': self.month,
            'year': self.year,
            'category_id': self.category_id,
            'subcategory_id': self.subcategory_id,
            'user_id': self.user_id,
            'percentage_used': self.get_percentage_used(),
            'remaining_amount': self.get_remaining_amount(),
            'is_over_budget': self.is_over_budget(),
            'is_near_limit': self.is_near_limit(),
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
