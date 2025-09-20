from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from src.models.database import db
from src.models.transaction import Transaction, TransactionType
from src.models.wallet import Wallet
from src.models.category import Category
from datetime import datetime, timedelta
from sqlalchemy import and_, or_, desc

transaction_bp = Blueprint('transaction', __name__)

@transaction_bp.route('/', methods=['GET'])
@jwt_required()
def get_transactions():
    """Get transactions with optional filters"""
    try:
        user_id = get_jwt_identity()
        
        # Get query parameters
        page = int(request.args.get('page', 1))
        per_page = min(int(request.args.get('per_page', 20)), 100)  # Max 100 per page
        wallet_id = request.args.get('wallet_id')
        category_id = request.args.get('category_id')
        transaction_type = request.args.get('type')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        search = request.args.get('search')
        
        # Build query
        query = Transaction.query.filter_by(user_id=user_id)
        
        # Apply filters
        if wallet_id:
            query = query.filter_by(wallet_id=wallet_id)
        
        if category_id:
            query = query.filter(
                or_(
                    Transaction.category_id == category_id,
                    Transaction.subcategory_id == category_id
                )
            )
        
        if transaction_type and transaction_type.lower() in ['income', 'expense', 'transfer']:
            type_enum = TransactionType(transaction_type.lower())
            query = query.filter_by(type=type_enum)
        
        if start_date:
            try:
                start_date_obj = datetime.fromisoformat(start_date.replace('Z', '+00:00'))
                query = query.filter(Transaction.date >= start_date_obj)
            except ValueError:
                return jsonify({'error': 'Invalid start_date format'}), 400
        
        if end_date:
            try:
                end_date_obj = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
                query = query.filter(Transaction.date <= end_date_obj)
            except ValueError:
                return jsonify({'error': 'Invalid end_date format'}), 400
        
        if search:
            query = query.filter(
                or_(
                    Transaction.description.ilike(f'%{search}%'),
                    Transaction.notes.ilike(f'%{search}%')
                )
            )
        
        # Order by date (newest first)
        query = query.order_by(desc(Transaction.date), desc(Transaction.created_at))
        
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
            if transaction.wallet:
                transaction_dict['wallet_name'] = transaction.wallet.name
            
            if transaction.category:
                transaction_dict['category_name'] = transaction.category.name
            
            if transaction.subcategory:
                transaction_dict['subcategory_name'] = transaction.subcategory.name
            
            if transaction.transfer_to_wallet:
                transaction_dict['transfer_to_wallet_name'] = transaction.transfer_to_wallet.name
            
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
        return jsonify({'error': 'Failed to get transactions', 'details': str(e)}), 500

@transaction_bp.route('/', methods=['POST'])
@jwt_required()
def create_transaction():
    """Create a new transaction"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        # Validate required fields
        required_fields = ['description', 'amount', 'wallet_id', 'category_id', 'type']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'{field} is required'}), 400
        
        description = data.get('description').strip()
        amount = data.get('amount')
        wallet_id = data.get('wallet_id')
        category_id = data.get('category_id')
        transaction_type = data.get('type').lower()
        subcategory_id = data.get('subcategory_id')
        transfer_to_wallet_id = data.get('transfer_to_wallet_id')
        notes = data.get('notes', '').strip() if data.get('notes') else None
        date_str = data.get('date')
        
        # Validate amount
        try:
            amount = float(amount)
            if amount <= 0:
                return jsonify({'error': 'Amount must be positive'}), 400
        except (ValueError, TypeError):
            return jsonify({'error': 'Invalid amount value'}), 400
        
        # Validate transaction type
        if transaction_type not in ['income', 'expense', 'transfer']:
            return jsonify({'error': 'Transaction type must be income, expense, or transfer'}), 400
        
        type_enum = TransactionType(transaction_type)
        
        # Validate date
        transaction_date = datetime.utcnow()
        if date_str:
            try:
                transaction_date = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                
                # Check if date is not too far in the future (max 30 days)
                max_future_date = datetime.utcnow() + timedelta(days=30)
                if transaction_date > max_future_date:
                    return jsonify({'error': 'Date cannot be more than 30 days in the future'}), 400
                    
            except ValueError:
                return jsonify({'error': 'Invalid date format'}), 400
        
        # Validate wallet
        wallet = Wallet.query.filter_by(
            id=wallet_id,
            user_id=user_id,
            is_active=True
        ).first()
        
        if not wallet:
            return jsonify({'error': 'Wallet not found'}), 404
        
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
        
        # Validate transfer wallet if transfer transaction
        transfer_to_wallet = None
        if transaction_type == 'transfer':
            if not transfer_to_wallet_id:
                return jsonify({'error': 'Transfer destination wallet is required for transfer transactions'}), 400
            
            transfer_to_wallet = Wallet.query.filter_by(
                id=transfer_to_wallet_id,
                user_id=user_id,
                is_active=True
            ).first()
            
            if not transfer_to_wallet:
                return jsonify({'error': 'Transfer destination wallet not found'}), 404
            
            if transfer_to_wallet_id == wallet_id:
                return jsonify({'error': 'Cannot transfer to the same wallet'}), 400
        
        # Create transaction
        transaction = Transaction(
            description=description,
            amount=amount,
            date=transaction_date,
            type=type_enum,
            wallet_id=wallet_id,
            category_id=category_id,
            subcategory_id=subcategory_id,
            transfer_to_wallet_id=transfer_to_wallet_id,
            user_id=user_id,
            notes=notes
        )
        
        db.session.add(transaction)
        
        # Update wallet balances
        if transaction_type == 'income':
            wallet.update_balance(amount, 'add')
        elif transaction_type == 'expense':
            wallet.update_balance(amount, 'subtract')
        elif transaction_type == 'transfer':
            wallet.update_balance(amount, 'subtract')
            transfer_to_wallet.update_balance(amount, 'add')
        
        db.session.commit()
        
        return jsonify({
            'message': 'Transaction created successfully',
            'transaction': transaction.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to create transaction', 'details': str(e)}), 500

@transaction_bp.route('/<int:transaction_id>', methods=['GET'])
@jwt_required()
def get_transaction(transaction_id):
    """Get specific transaction"""
    try:
        user_id = get_jwt_identity()
        transaction = Transaction.query.filter_by(
            id=transaction_id,
            user_id=user_id
        ).first()
        
        if not transaction:
            return jsonify({'error': 'Transaction not found'}), 404
        
        transaction_dict = transaction.to_dict()
        
        # Add related data
        if transaction.wallet:
            transaction_dict['wallet_name'] = transaction.wallet.name
        
        if transaction.category:
            transaction_dict['category_name'] = transaction.category.name
        
        if transaction.subcategory:
            transaction_dict['subcategory_name'] = transaction.subcategory.name
        
        if transaction.transfer_to_wallet:
            transaction_dict['transfer_to_wallet_name'] = transaction.transfer_to_wallet.name
        
        return jsonify({'transaction': transaction_dict}), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get transaction', 'details': str(e)}), 500

@transaction_bp.route('/<int:transaction_id>', methods=['PUT'])
@jwt_required()
def update_transaction(transaction_id):
    """Update transaction"""
    try:
        user_id = get_jwt_identity()
        transaction = Transaction.query.filter_by(
            id=transaction_id,
            user_id=user_id
        ).first()
        
        if not transaction:
            return jsonify({'error': 'Transaction not found'}), 404
        
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        # Store original values for balance updates
        original_amount = float(transaction.amount)
        original_type = transaction.type
        original_wallet_id = transaction.wallet_id
        original_transfer_to_wallet_id = transaction.transfer_to_wallet_id
        
        # Update fields
        if 'description' in data:
            transaction.description = data['description'].strip()
        
        if 'amount' in data:
            try:
                new_amount = float(data['amount'])
                if new_amount <= 0:
                    return jsonify({'error': 'Amount must be positive'}), 400
                transaction.amount = new_amount
            except (ValueError, TypeError):
                return jsonify({'error': 'Invalid amount value'}), 400
        
        if 'date' in data:
            try:
                new_date = datetime.fromisoformat(data['date'].replace('Z', '+00:00'))
                
                # Check if date is not too far in the future (max 30 days)
                max_future_date = datetime.utcnow() + timedelta(days=30)
                if new_date > max_future_date:
                    return jsonify({'error': 'Date cannot be more than 30 days in the future'}), 400
                
                transaction.date = new_date
            except ValueError:
                return jsonify({'error': 'Invalid date format'}), 400
        
        if 'notes' in data:
            transaction.notes = data['notes'].strip() if data['notes'] else None
        
        # Handle wallet changes
        if 'wallet_id' in data:
            new_wallet = Wallet.query.filter_by(
                id=data['wallet_id'],
                user_id=user_id,
                is_active=True
            ).first()
            
            if not new_wallet:
                return jsonify({'error': 'Wallet not found'}), 404
            
            transaction.wallet_id = data['wallet_id']
        
        # Handle category changes
        if 'category_id' in data:
            new_category = Category.query.filter_by(
                id=data['category_id'],
                user_id=user_id,
                is_active=True
            ).first()
            
            if not new_category:
                return jsonify({'error': 'Category not found'}), 404
            
            transaction.category_id = data['category_id']
            
            # Reset subcategory if category changed
            if transaction.subcategory_id and transaction.subcategory and transaction.subcategory.parent_category_id != data['category_id']:
                transaction.subcategory_id = None
        
        if 'subcategory_id' in data:
            if data['subcategory_id']:
                subcategory = Category.query.filter_by(
                    id=data['subcategory_id'],
                    user_id=user_id,
                    is_active=True,
                    parent_category_id=transaction.category_id
                ).first()
                
                if not subcategory:
                    return jsonify({'error': 'Subcategory not found or does not belong to the specified category'}), 404
            
            transaction.subcategory_id = data['subcategory_id']
        
        # Revert original balance changes
        original_wallet = Wallet.query.get(original_wallet_id)
        if original_wallet:
            if original_type == TransactionType.INCOME:
                original_wallet.update_balance(original_amount, 'subtract')
            elif original_type == TransactionType.EXPENSE:
                original_wallet.update_balance(original_amount, 'add')
            elif original_type == TransactionType.TRANSFER:
                original_wallet.update_balance(original_amount, 'add')
                if original_transfer_to_wallet_id:
                    original_transfer_to_wallet = Wallet.query.get(original_transfer_to_wallet_id)
                    if original_transfer_to_wallet:
                        original_transfer_to_wallet.update_balance(original_amount, 'subtract')
        
        # Apply new balance changes
        current_wallet = Wallet.query.get(transaction.wallet_id)
        if current_wallet:
            if transaction.type == TransactionType.INCOME:
                current_wallet.update_balance(float(transaction.amount), 'add')
            elif transaction.type == TransactionType.EXPENSE:
                current_wallet.update_balance(float(transaction.amount), 'subtract')
            elif transaction.type == TransactionType.TRANSFER:
                current_wallet.update_balance(float(transaction.amount), 'subtract')
                if transaction.transfer_to_wallet_id:
                    transfer_to_wallet = Wallet.query.get(transaction.transfer_to_wallet_id)
                    if transfer_to_wallet:
                        transfer_to_wallet.update_balance(float(transaction.amount), 'add')
        
        db.session.commit()
        
        return jsonify({
            'message': 'Transaction updated successfully',
            'transaction': transaction.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to update transaction', 'details': str(e)}), 500

@transaction_bp.route('/<int:transaction_id>', methods=['DELETE'])
@jwt_required()
def delete_transaction(transaction_id):
    """Delete transaction"""
    try:
        user_id = get_jwt_identity()
        transaction = Transaction.query.filter_by(
            id=transaction_id,
            user_id=user_id
        ).first()
        
        if not transaction:
            return jsonify({'error': 'Transaction not found'}), 404
        
        # Revert balance changes
        wallet = Wallet.query.get(transaction.wallet_id)
        if wallet:
            if transaction.type == TransactionType.INCOME:
                wallet.update_balance(float(transaction.amount), 'subtract')
            elif transaction.type == TransactionType.EXPENSE:
                wallet.update_balance(float(transaction.amount), 'add')
            elif transaction.type == TransactionType.TRANSFER:
                wallet.update_balance(float(transaction.amount), 'add')
                if transaction.transfer_to_wallet_id:
                    transfer_to_wallet = Wallet.query.get(transaction.transfer_to_wallet_id)
                    if transfer_to_wallet:
                        transfer_to_wallet.update_balance(float(transaction.amount), 'subtract')
        
        db.session.delete(transaction)
        db.session.commit()
        
        return jsonify({'message': 'Transaction deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to delete transaction', 'details': str(e)}), 500

@transaction_bp.route('/summary', methods=['GET'])
@jwt_required()
def get_transactions_summary():
    """Get transactions summary for current month"""
    try:
        user_id = get_jwt_identity()
        
        # Get current month range
        now = datetime.utcnow()
        start_of_month = datetime(now.year, now.month, 1)
        if now.month == 12:
            end_of_month = datetime(now.year + 1, 1, 1) - timedelta(seconds=1)
        else:
            end_of_month = datetime(now.year, now.month + 1, 1) - timedelta(seconds=1)
        
        # Get transactions for current month
        transactions = Transaction.query.filter(
            and_(
                Transaction.user_id == user_id,
                Transaction.date >= start_of_month,
                Transaction.date <= end_of_month
            )
        ).all()
        
        # Calculate summary
        total_income = sum(float(t.amount) for t in transactions if t.type == TransactionType.INCOME)
        total_expense = sum(float(t.amount) for t in transactions if t.type == TransactionType.EXPENSE)
        total_transfers = sum(float(t.amount) for t in transactions if t.type == TransactionType.TRANSFER)
        
        # Get expenses by category
        expenses_by_category = {}
        for transaction in transactions:
            if transaction.type == TransactionType.EXPENSE:
                category_name = transaction.category.name if transaction.category else 'Uncategorized'
                if category_name not in expenses_by_category:
                    expenses_by_category[category_name] = 0
                expenses_by_category[category_name] += float(transaction.amount)
        
        summary = {
            'period': {
                'start': start_of_month.isoformat(),
                'end': end_of_month.isoformat()
            },
            'total_income': total_income,
            'total_expense': total_expense,
            'total_transfers': total_transfers,
            'net_amount': total_income - total_expense,
            'transaction_count': len(transactions),
            'expenses_by_category': expenses_by_category
        }
        
        return jsonify({'summary': summary}), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get transactions summary', 'details': str(e)}), 500
