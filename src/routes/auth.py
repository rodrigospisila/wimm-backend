from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from src.models.database import db
from src.models.user import User
from src.models.category import Category, CategoryType
import re

auth_bp = Blueprint('auth', __name__)

def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_password(password):
    """Validate password strength"""
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    if not re.search(r'[A-Za-z]', password):
        return False, "Password must contain at least one letter"
    if not re.search(r'[0-9]', password):
        return False, "Password must contain at least one number"
    return True, "Password is valid"

def create_default_categories(user_id):
    """Create default categories for new user"""
    default_categories = [
        # Expense categories
        {'name': 'Alimentação', 'type': CategoryType.EXPENSE, 'subcategories': ['Supermercado', 'Restaurante', 'Delivery', 'Café']},
        {'name': 'Transporte', 'type': CategoryType.EXPENSE, 'subcategories': ['Combustível', 'Uber/99', 'Ônibus/Metrô', 'Estacionamento']},
        {'name': 'Moradia', 'type': CategoryType.EXPENSE, 'subcategories': ['Aluguel', 'Condomínio', 'Energia Elétrica', 'Água', 'Internet']},
        {'name': 'Saúde', 'type': CategoryType.EXPENSE, 'subcategories': ['Plano de Saúde', 'Médico', 'Farmácia', 'Exames']},
        {'name': 'Lazer', 'type': CategoryType.EXPENSE, 'subcategories': ['Cinema', 'Shows', 'Viagens', 'Streaming']},
        
        # Income categories
        {'name': 'Salário', 'type': CategoryType.INCOME, 'subcategories': ['Salário Principal', 'Hora Extra', '13º Salário']},
        {'name': 'Freelance', 'type': CategoryType.INCOME, 'subcategories': ['Projetos', 'Consultoria', 'Vendas']},
        {'name': 'Investimentos', 'type': CategoryType.INCOME, 'subcategories': ['Dividendos', 'Juros', 'Rendimento']},
    ]
    
    for cat_data in default_categories:
        # Create main category
        category = Category(
            name=cat_data['name'],
            type=cat_data['type'],
            user_id=user_id,
            is_default=True
        )
        db.session.add(category)
        db.session.flush()  # Get the ID
        
        # Create subcategories
        for subcat_name in cat_data['subcategories']:
            subcategory = Category(
                name=subcat_name,
                type=cat_data['type'],
                parent_category_id=category.id,
                user_id=user_id,
                is_default=True
            )
            db.session.add(subcategory)

@auth_bp.route('/register', methods=['POST'])
def register():
    """Register a new user"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data or not data.get('name') or not data.get('email') or not data.get('password'):
            return jsonify({'error': 'Name, email and password are required'}), 400
        
        name = data.get('name').strip()
        email = data.get('email').strip().lower()
        password = data.get('password')
        
        # Validate email format
        if not validate_email(email):
            return jsonify({'error': 'Invalid email format'}), 400
        
        # Validate password strength
        is_valid, message = validate_password(password)
        if not is_valid:
            return jsonify({'error': message}), 400
        
        # Check if user already exists
        if User.query.filter_by(email=email).first():
            return jsonify({'error': 'Email already registered'}), 409
        
        # Create new user
        user = User(name=name, email=email)
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        # Create default categories
        create_default_categories(user.id)
        db.session.commit()
        
        # Create access token
        access_token = create_access_token(identity=user.id)
        
        return jsonify({
            'message': 'User registered successfully',
            'access_token': access_token,
            'user': user.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Registration failed', 'details': str(e)}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    """Login user"""
    try:
        data = request.get_json()
        
        if not data or not data.get('email') or not data.get('password'):
            return jsonify({'error': 'Email and password are required'}), 400
        
        email = data.get('email').strip().lower()
        password = data.get('password')
        
        # Find user
        user = User.query.filter_by(email=email).first()
        
        if not user or not user.check_password(password):
            return jsonify({'error': 'Invalid email or password'}), 401
        
        # Create access token
        access_token = create_access_token(identity=user.id)
        
        return jsonify({
            'message': 'Login successful',
            'access_token': access_token,
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Login failed', 'details': str(e)}), 500

@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    """Get current user information"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify({'user': user.to_dict()}), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get user information', 'details': str(e)}), 500

@auth_bp.route('/change-password', methods=['POST'])
@jwt_required()
def change_password():
    """Change user password"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        data = request.get_json()
        
        if not data or not data.get('current_password') or not data.get('new_password'):
            return jsonify({'error': 'Current password and new password are required'}), 400
        
        current_password = data.get('current_password')
        new_password = data.get('new_password')
        
        # Verify current password
        if not user.check_password(current_password):
            return jsonify({'error': 'Current password is incorrect'}), 401
        
        # Validate new password
        is_valid, message = validate_password(new_password)
        if not is_valid:
            return jsonify({'error': message}), 400
        
        # Update password
        user.set_password(new_password)
        db.session.commit()
        
        return jsonify({'message': 'Password changed successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to change password', 'details': str(e)}), 500
