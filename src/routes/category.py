from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from src.models.database import db
from src.models.category import Category, CategoryType

category_bp = Blueprint('category', __name__)

@category_bp.route('/', methods=['GET'])
@jwt_required()
def get_categories():
    """Get all categories for current user"""
    try:
        user_id = get_jwt_identity()
        categories = Category.query.filter_by(
            user_id=user_id, 
            is_active=True,
            parent_category_id=None  # Only main categories
        ).all()
        
        # Include subcategories
        categories_with_subcategories = []
        for category in categories:
            category_dict = category.to_dict()
            subcategories = Category.query.filter_by(
                parent_category_id=category.id,
                is_active=True
            ).all()
            category_dict['subcategories'] = [sub.to_dict() for sub in subcategories]
            categories_with_subcategories.append(category_dict)
        
        return jsonify({
            'categories': categories_with_subcategories
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get categories', 'details': str(e)}), 500

@category_bp.route('/flat', methods=['GET'])
@jwt_required()
def get_categories_flat():
    """Get all categories in flat structure"""
    try:
        user_id = get_jwt_identity()
        categories = Category.query.filter_by(user_id=user_id, is_active=True).all()
        
        return jsonify({
            'categories': [category.to_dict() for category in categories]
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get categories', 'details': str(e)}), 500

@category_bp.route('/', methods=['POST'])
@jwt_required()
def create_category():
    """Create a new category"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data or not data.get('name') or not data.get('type'):
            return jsonify({'error': 'Category name and type are required'}), 400
        
        name = data.get('name').strip()
        category_type = data.get('type').lower()
        parent_category_id = data.get('parent_category_id')
        monthly_budget = data.get('monthly_budget')
        
        # Validate category type
        if category_type not in ['income', 'expense']:
            return jsonify({'error': 'Category type must be income or expense'}), 400
        
        category_type_enum = CategoryType.INCOME if category_type == 'income' else CategoryType.EXPENSE
        
        # If parent category is specified, validate it
        if parent_category_id:
            parent_category = Category.query.filter_by(
                id=parent_category_id,
                user_id=user_id,
                is_active=True
            ).first()
            
            if not parent_category:
                return jsonify({'error': 'Parent category not found'}), 404
            
            if parent_category.type != category_type_enum:
                return jsonify({'error': 'Subcategory type must match parent category type'}), 400
        
        # Check if category name already exists for this user at the same level
        existing_query = Category.query.filter_by(
            user_id=user_id,
            name=name,
            parent_category_id=parent_category_id,
            is_active=True
        )
        
        if existing_query.first():
            return jsonify({'error': 'Category name already exists at this level'}), 409
        
        # Validate monthly budget
        if monthly_budget is not None:
            try:
                monthly_budget = float(monthly_budget)
                if monthly_budget < 0:
                    return jsonify({'error': 'Monthly budget must be positive'}), 400
            except ValueError:
                return jsonify({'error': 'Invalid monthly budget value'}), 400
        
        # Create new category
        category = Category(
            name=name,
            type=category_type_enum,
            parent_category_id=parent_category_id,
            monthly_budget=monthly_budget,
            user_id=user_id,
            is_default=False
        )
        
        db.session.add(category)
        db.session.commit()
        
        return jsonify({
            'message': 'Category created successfully',
            'category': category.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to create category', 'details': str(e)}), 500

@category_bp.route('/<int:category_id>', methods=['GET'])
@jwt_required()
def get_category(category_id):
    """Get specific category"""
    try:
        user_id = get_jwt_identity()
        category = Category.query.filter_by(
            id=category_id,
            user_id=user_id,
            is_active=True
        ).first()
        
        if not category:
            return jsonify({'error': 'Category not found'}), 404
        
        category_dict = category.to_dict()
        
        # Include subcategories if it's a main category
        if not category.parent_category_id:
            subcategories = Category.query.filter_by(
                parent_category_id=category.id,
                is_active=True
            ).all()
            category_dict['subcategories'] = [sub.to_dict() for sub in subcategories]
        
        return jsonify({'category': category_dict}), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get category', 'details': str(e)}), 500

@category_bp.route('/<int:category_id>', methods=['PUT'])
@jwt_required()
def update_category(category_id):
    """Update category"""
    try:
        user_id = get_jwt_identity()
        category = Category.query.filter_by(
            id=category_id,
            user_id=user_id,
            is_active=True
        ).first()
        
        if not category:
            return jsonify({'error': 'Category not found'}), 404
        
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        # Update allowed fields
        if 'name' in data:
            new_name = data['name'].strip()
            
            # Check if new name already exists at the same level (excluding current category)
            existing_category = Category.query.filter_by(
                user_id=user_id,
                name=new_name,
                parent_category_id=category.parent_category_id,
                is_active=True
            ).filter(Category.id != category_id).first()
            
            if existing_category:
                return jsonify({'error': 'Category name already exists at this level'}), 409
            
            category.name = new_name
        
        if 'monthly_budget' in data:
            monthly_budget = data['monthly_budget']
            if monthly_budget is not None:
                try:
                    monthly_budget = float(monthly_budget)
                    if monthly_budget < 0:
                        return jsonify({'error': 'Monthly budget must be positive'}), 400
                except ValueError:
                    return jsonify({'error': 'Invalid monthly budget value'}), 400
            
            category.monthly_budget = monthly_budget
        
        db.session.commit()
        
        return jsonify({
            'message': 'Category updated successfully',
            'category': category.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to update category', 'details': str(e)}), 500

@category_bp.route('/<int:category_id>', methods=['DELETE'])
@jwt_required()
def delete_category(category_id):
    """Deactivate category (soft delete)"""
    try:
        user_id = get_jwt_identity()
        category = Category.query.filter_by(
            id=category_id,
            user_id=user_id,
            is_active=True
        ).first()
        
        if not category:
            return jsonify({'error': 'Category not found'}), 404
        
        # Check if it's a default category
        if category.is_default:
            return jsonify({'error': 'Cannot delete default categories'}), 403
        
        # Check if category has transactions
        if category.transactions:
            # Soft delete - just deactivate
            category.is_active = False
            
            # Also deactivate subcategories
            subcategories = Category.query.filter_by(
                parent_category_id=category.id,
                is_active=True
            ).all()
            
            for subcategory in subcategories:
                subcategory.is_active = False
            
            db.session.commit()
            return jsonify({'message': 'Category deactivated successfully'}), 200
        else:
            # Hard delete if no transactions
            # First delete subcategories
            subcategories = Category.query.filter_by(
                parent_category_id=category.id
            ).all()
            
            for subcategory in subcategories:
                db.session.delete(subcategory)
            
            db.session.delete(category)
            db.session.commit()
            return jsonify({'message': 'Category deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to delete category', 'details': str(e)}), 500

@category_bp.route('/by-type/<category_type>', methods=['GET'])
@jwt_required()
def get_categories_by_type(category_type):
    """Get categories by type (income or expense)"""
    try:
        user_id = get_jwt_identity()
        
        if category_type.lower() not in ['income', 'expense']:
            return jsonify({'error': 'Category type must be income or expense'}), 400
        
        category_type_enum = CategoryType.INCOME if category_type.lower() == 'income' else CategoryType.EXPENSE
        
        categories = Category.query.filter_by(
            user_id=user_id,
            type=category_type_enum,
            is_active=True,
            parent_category_id=None  # Only main categories
        ).all()
        
        # Include subcategories
        categories_with_subcategories = []
        for category in categories:
            category_dict = category.to_dict()
            subcategories = Category.query.filter_by(
                parent_category_id=category.id,
                is_active=True
            ).all()
            category_dict['subcategories'] = [sub.to_dict() for sub in subcategories]
            categories_with_subcategories.append(category_dict)
        
        return jsonify({
            'categories': categories_with_subcategories
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get categories by type', 'details': str(e)}), 500
