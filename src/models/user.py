from src.models.database import db, BaseModel
from flask_bcrypt import generate_password_hash, check_password_hash
from enum import Enum

class ThemePreference(Enum):
    LIGHT = "light"
    DARK = "dark"
    SYSTEM = "system"

class User(BaseModel):
    __tablename__ = 'users'
    
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(128), nullable=False)
    theme_preference = db.Column(db.Enum(ThemePreference), default=ThemePreference.SYSTEM)
    biometric_enabled = db.Column(db.Boolean, default=False)
    pin_code = db.Column(db.String(6), nullable=True)
    notification_settings = db.Column(db.JSON, default=lambda: {
        'budget_alerts': True,
        'bill_reminders': True,
        'transaction_confirmations': True
    })
    
    # Relationships
    wallets = db.relationship('Wallet', backref='user', lazy=True, cascade='all, delete-orphan')
    categories = db.relationship('Category', backref='user', lazy=True, cascade='all, delete-orphan')
    transactions = db.relationship('Transaction', backref='user', lazy=True, cascade='all, delete-orphan')
    credit_cards = db.relationship('CreditCard', backref='user', lazy=True, cascade='all, delete-orphan')
    # budgets = db.relationship('Budget', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = generate_password_hash(password).decode('utf-8')
    
    def check_password(self, password):
        """Check if provided password matches hash"""
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        """Convert user to dictionary (excluding sensitive data)"""
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'theme_preference': self.theme_preference.value if self.theme_preference else 'system',
            'biometric_enabled': self.biometric_enabled,
            'notification_settings': self.notification_settings,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
