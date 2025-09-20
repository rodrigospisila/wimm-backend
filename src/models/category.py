from src.models.database import db, BaseModel
from enum import Enum

class CategoryType(Enum):
    INCOME = "income"
    EXPENSE = "expense"

class Category(BaseModel):
    __tablename__ = 'categories'
    
    name = db.Column(db.String(100), nullable=False)
    type = db.Column(db.Enum(CategoryType), nullable=False)
    monthly_budget = db.Column(db.Numeric(10, 2), nullable=True)
    parent_category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    is_default = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    subcategories = db.relationship('Category', backref=db.backref('parent_category', remote_side='Category.id'), lazy=True)
    transactions = db.relationship('Transaction', backref='category', lazy=True)
    budgets = db.relationship('Budget', backref='category', lazy=True)
    
    def to_dict(self):
        """Convert category to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'type': self.type.value if self.type else None,
            'monthly_budget': float(self.monthly_budget) if self.monthly_budget else None,
            'parent_category_id': self.parent_category_id,
            'user_id': self.user_id,
            'is_default': self.is_default,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
