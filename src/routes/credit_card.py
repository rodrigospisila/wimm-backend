from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from src.models.database import db
from src.models.credit_card import CreditCard, CardTransaction, Installment
from src.models.category import Category
from datetime import datetime, timedelta
from sqlalchemy import and_, desc

credit_card_bp = Blueprint('credit_card', __name__)

@credit_card_bp.route('/', methods=['GET'])
@jwt_required()
def get_credit_cards():
    """Get all credit cards for current user"""
    try:
        user_id = get_jwt_identity()
        credit_cards = CreditCard.query.filter_by(
            user_id=user_id, 
            is_active=True
        ).all()
        
        return jsonify({
            'credit_cards': [card.to_dict() for card in credit_cards]
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get credit cards', 'details': str(e)}), 500

@credit_card_bp.route('/', methods=['POST'])
@jwt_required()
def create_credit_card():
    """Create a new credit card"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        # Validate required fields
        required_fields = ['name', 'limit', 'closing_day', 'due_day']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'{field} is required'}), 400
        
        name = data.get('name').strip()
        limit = data.get('limit')
        closing_day = data.get('closing_day')
        due_day = data.get('due_day')
        bank_code = data.get('bank_code', '').strip() if data.get('bank_code') else None
        
        # Validate limit
        try:
            limit = float(limit)
            if limit <= 0:
                return jsonify({'error': 'Limit must be positive'}), 400
        except (ValueError, TypeError):
            return jsonify({'error': 'Invalid limit value'}), 400
        
        # Validate closing day
        try:
            closing_day = int(closing_day)
            if closing_day < 1 or closing_day > 28:
                return jsonify({'error': 'Closing day must be between 1 and 28'}), 400
        except (ValueError, TypeError):
            return jsonify({'error': 'Invalid closing day value'}), 400
        
        # Validate due day
        try:
            due_day = int(due_day)
            if due_day < 1 or due_day > 31:
                return jsonify({'error': 'Due day must be between 1 and 31'}), 400
            if due_day <= closing_day:
                return jsonify({'error': 'Due day must be after closing day'}), 400
        except (ValueError, TypeError):
            return jsonify({'error': 'Invalid due day value'}), 400
        
        # Check if credit card name already exists for this user
        existing_card = CreditCard.query.filter_by(
            user_id=user_id,
            name=name,
            is_active=True
        ).first()
        
        if existing_card:
            return jsonify({'error': 'Credit card name already exists'}), 409
        
        # Create new credit card
        credit_card = CreditCard(
            name=name,
            limit=limit,
            closing_day=closing_day,
            due_day=due_day,
            bank_code=bank_code,
            user_id=user_id
        )
        
        db.session.add(credit_card)
        db.session.commit()
        
        return jsonify({
            'message': 'Credit card created successfully',
            'credit_card': credit_card.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to create credit card', 'details': str(e)}), 500

@credit_card_bp.route('/<int:card_id>', methods=['GET'])
@jwt_required()
def get_credit_card(card_id):
    """Get specific credit card"""
    try:
        user_id = get_jwt_identity()
        credit_card = CreditCard.query.filter_by(
            id=card_id,
            user_id=user_id,
            is_active=True
        ).first()
        
        if not credit_card:
            return jsonify({'error': 'Credit card not found'}), 404
        
        return jsonify({'credit_card': credit_card.to_dict()}), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get credit card', 'details': str(e)}), 500

@credit_card_bp.route('/<int:card_id>', methods=['PUT'])
@jwt_required()
def update_credit_card(card_id):
    """Update credit card"""
    try:
        user_id = get_jwt_identity()
        credit_card = CreditCard.query.filter_by(
            id=card_id,
            user_id=user_id,
            is_active=True
        ).first()
        
        if not credit_card:
            return jsonify({'error': 'Credit card not found'}), 404
        
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        # Update allowed fields
        if 'name' in data:
            new_name = data['name'].strip()
            
            # Check if new name already exists for this user (excluding current card)
            existing_card = CreditCard.query.filter_by(
                user_id=user_id,
                name=new_name,
                is_active=True
            ).filter(CreditCard.id != card_id).first()
            
            if existing_card:
                return jsonify({'error': 'Credit card name already exists'}), 409
            
            credit_card.name = new_name
        
        if 'limit' in data:
            try:
                new_limit = float(data['limit'])
                if new_limit <= 0:
                    return jsonify({'error': 'Limit must be positive'}), 400
                credit_card.limit = new_limit
            except (ValueError, TypeError):
                return jsonify({'error': 'Invalid limit value'}), 400
        
        if 'closing_day' in data:
            try:
                new_closing_day = int(data['closing_day'])
                if new_closing_day < 1 or new_closing_day > 28:
                    return jsonify({'error': 'Closing day must be between 1 and 28'}), 400
                if new_closing_day >= credit_card.due_day:
                    return jsonify({'error': 'Closing day must be before due day'}), 400
                credit_card.closing_day = new_closing_day
            except (ValueError, TypeError):
                return jsonify({'error': 'Invalid closing day value'}), 400
        
        if 'due_day' in data:
            try:
                new_due_day = int(data['due_day'])
                if new_due_day < 1 or new_due_day > 31:
                    return jsonify({'error': 'Due day must be between 1 and 31'}), 400
                if new_due_day <= credit_card.closing_day:
                    return jsonify({'error': 'Due day must be after closing day'}), 400
                credit_card.due_day = new_due_day
            except (ValueError, TypeError):
                return jsonify({'error': 'Invalid due day value'}), 400
        
        if 'bank_code' in data:
            credit_card.bank_code = data['bank_code'].strip() if data['bank_code'] else None
        
        db.session.commit()
        
        return jsonify({
            'message': 'Credit card updated successfully',
            'credit_card': credit_card.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to update credit card', 'details': str(e)}), 500

@credit_card_bp.route('/<int:card_id>', methods=['DELETE'])
@jwt_required()
def delete_credit_card(card_id):
    """Deactivate credit card (soft delete)"""
    try:
        user_id = get_jwt_identity()
        credit_card = CreditCard.query.filter_by(
            id=card_id,
            user_id=user_id,
            is_active=True
        ).first()
        
        if not credit_card:
            return jsonify({'error': 'Credit card not found'}), 404
        
        # Check if card has transactions
        if credit_card.card_transactions or credit_card.installments:
            # Soft delete - just deactivate
            credit_card.is_active = False
            db.session.commit()
            return jsonify({'message': 'Credit card deactivated successfully'}), 200
        else:
            # Hard delete if no transactions
            db.session.delete(credit_card)
            db.session.commit()
            return jsonify({'message': 'Credit card deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to delete credit card', 'details': str(e)}), 500

@credit_card_bp.route('/<int:card_id>/transactions', methods=['GET'])
@jwt_required()
def get_card_transactions(card_id):
    """Get transactions for specific credit card"""
    try:
        user_id = get_jwt_identity()
        
        # Verify card ownership
        credit_card = CreditCard.query.filter_by(
            id=card_id,
            user_id=user_id,
            is_active=True
        ).first()
        
        if not credit_card:
            return jsonify({'error': 'Credit card not found'}), 404
        
        # Get query parameters
        page = int(request.args.get('page', 1))
        per_page = min(int(request.args.get('per_page', 20)), 100)
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        # Build query
        query = CardTransaction.query.filter_by(credit_card_id=card_id)
        
        # Apply date filters
        if start_date:
            try:
                start_date_obj = datetime.fromisoformat(start_date.replace('Z', '+00:00'))
                query = query.filter(CardTransaction.date >= start_date_obj)
            except ValueError:
                return jsonify({'error': 'Invalid start_date format'}), 400
        
        if end_date:
            try:
                end_date_obj = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
                query = query.filter(CardTransaction.date <= end_date_obj)
            except ValueError:
                return jsonify({'error': 'Invalid end_date format'}), 400
        
        # Order by date (newest first)
        query = query.order_by(desc(CardTransaction.date), desc(CardTransaction.created_at))
        
        # Paginate
        pagination = query.paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )
        
        transactions = []
        for transaction in pagination.items:
            transaction_dict = transaction.to_dict()
            
            # Add related data
            if transaction.category:
                transaction_dict['category_name'] = transaction.category.name
            
            if transaction.subcategory:
                transaction_dict['subcategory_name'] = transaction.subcategory.name
            
            transactions.append(transaction_dict)
        
        return jsonify({
            'transactions': transactions,
            'pagination': {
                'page': pagination.page,
                'pages': pagination.pages,
                'per_page': pagination.per_page,
                'total': pagination.total,
                'has_next': pagination.has_next,
                'has_prev': pagination.has_prev
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get card transactions', 'details': str(e)}), 500

@credit_card_bp.route('/<int:card_id>/transactions', methods=['POST'])
@jwt_required()
def create_card_transaction():
    """Create a new card transaction"""
    try:
        user_id = get_jwt_identity()
        card_id = request.view_args['card_id']
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        # Verify card ownership
        credit_card = CreditCard.query.filter_by(
            id=card_id,
            user_id=user_id,
            is_active=True
        ).first()
        
        if not credit_card:
            return jsonify({'error': 'Credit card not found'}), 404
        
        # Validate required fields
        required_fields = ['description', 'amount', 'category_id']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'{field} is required'}), 400
        
        description = data.get('description').strip()
        amount = data.get('amount')
        category_id = data.get('category_id')
        subcategory_id = data.get('subcategory_id')
        notes = data.get('notes', '').strip() if data.get('notes') else None
        date_str = data.get('date')
        installments = data.get('installments')
        
        # Validate amount
        try:
            amount = float(amount)
            if amount <= 0:
                return jsonify({'error': 'Amount must be positive'}), 400
        except (ValueError, TypeError):
            return jsonify({'error': 'Invalid amount value'}), 400
        
        # Check available limit
        if amount > credit_card.get_available_limit():
            return jsonify({'error': 'Amount exceeds available credit limit'}), 400
        
        # Validate date
        transaction_date = datetime.utcnow()
        if date_str:
            try:
                transaction_date = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
            except ValueError:
                return jsonify({'error': 'Invalid date format'}), 400
        
        # Validate category
        category = Category.query.filter_by(
            id=category_id,
            user_id=user_id,
            is_active=True
        ).first()
        
        if not category:
            return jsonify({'error': 'Category not found'}), 404
        
        # Validate subcategory if provided
        if subcategory_id:
            subcategory = Category.query.filter_by(
                id=subcategory_id,
                user_id=user_id,
                is_active=True,
                parent_category_id=category_id
            ).first()
            
            if not subcategory:
                return jsonify({'error': 'Subcategory not found or does not belong to the specified category'}), 404
        
        # Handle installments
        installment_id = None
        if installments and installments > 1:
            try:
                installments = int(installments)
                if installments < 2 or installments > 60:
                    return jsonify({'error': 'Installments must be between 2 and 60'}), 400
                
                installment_amount = amount / installments
                
                # Create installment record
                installment = Installment(
                    description=f"{description} ({installments}x)",
                    total_amount=amount,
                    installment_count=installments,
                    installment_amount=installment_amount,
                    start_date=transaction_date,
                    credit_card_id=card_id,
                    category_id=category_id,
                    subcategory_id=subcategory_id,
                    user_id=user_id
                )
                
                db.session.add(installment)
                db.session.flush()  # Get the ID
                installment_id = installment.id
                
            except (ValueError, TypeError):
                return jsonify({'error': 'Invalid installments value'}), 400
        
        # Create card transaction
        card_transaction = CardTransaction(
            description=description,
            amount=amount,
            date=transaction_date,
            credit_card_id=card_id,
            category_id=category_id,
            subcategory_id=subcategory_id,
            installment_id=installment_id,
            user_id=user_id,
            notes=notes
        )
        
        db.session.add(card_transaction)
        db.session.commit()
        
        return jsonify({
            'message': 'Card transaction created successfully',
            'transaction': card_transaction.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to create card transaction', 'details': str(e)}), 500

@credit_card_bp.route('/<int:card_id>/bill', methods=['GET'])
@jwt_required()
def get_current_bill(card_id):
    """Get current bill for credit card"""
    try:
        user_id = get_jwt_identity()
        
        # Verify card ownership
        credit_card = CreditCard.query.filter_by(
            id=card_id,
            user_id=user_id,
            is_active=True
        ).first()
        
        if not credit_card:
            return jsonify({'error': 'Credit card not found'}), 404
        
        # Calculate current billing period
        today = datetime.now()
        
        if today.day >= credit_card.closing_day:
            # Current month billing period
            start_date = datetime(today.year, today.month, credit_card.closing_day)
            if today.month == 12:
                end_date = datetime(today.year + 1, 1, credit_card.closing_day) - timedelta(days=1)
                due_date = datetime(today.year + 1, 1, credit_card.due_day)
            else:
                end_date = datetime(today.year, today.month + 1, credit_card.closing_day) - timedelta(days=1)
                due_date = datetime(today.year, today.month + 1, credit_card.due_day)
        else:
            # Previous month billing period
            if today.month == 1:
                start_date = datetime(today.year - 1, 12, credit_card.closing_day)
                end_date = datetime(today.year, today.month, credit_card.closing_day) - timedelta(days=1)
                due_date = datetime(today.year, today.month, credit_card.due_day)
            else:
                start_date = datetime(today.year, today.month - 1, credit_card.closing_day)
                end_date = datetime(today.year, today.month, credit_card.closing_day) - timedelta(days=1)
                due_date = datetime(today.year, today.month, credit_card.due_day)
        
        # Get transactions in current billing period
        transactions = CardTransaction.query.filter(
            and_(
                CardTransaction.credit_card_id == card_id,
                CardTransaction.date >= start_date,
                CardTransaction.date <= end_date
            )
        ).order_by(desc(CardTransaction.date)).all()
        
        # Get installments for current period
        installments = []
        for installment in credit_card.installments:
            if installment.is_active_for_period(start_date, end_date):
                installments.append(installment.to_dict())
        
        # Calculate total
        total_transactions = sum(float(t.amount) for t in transactions)
        total_installments = sum(float(i['installment_amount']) for i in installments)
        total_amount = total_transactions + total_installments
        
        bill = {
            'period': {
                'start': start_date.isoformat(),
                'end': end_date.isoformat(),
                'due_date': due_date.isoformat()
            },
            'total_amount': total_amount,
            'available_limit': credit_card.get_available_limit(),
            'transactions': [t.to_dict() for t in transactions],
            'installments': installments,
            'summary': {
                'total_transactions': total_transactions,
                'total_installments': total_installments,
                'transaction_count': len(transactions),
                'installment_count': len(installments)
            }
        }
        
        return jsonify({'bill': bill}), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get current bill', 'details': str(e)}), 500
