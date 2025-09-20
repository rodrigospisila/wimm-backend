from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from src.models.database import db
from src.models.wallet import Wallet
from src.models.user import User

wallet_bp = Blueprint('wallet', __name__)

@wallet_bp.route('/', methods=['GET'])
@jwt_required()
def get_wallets():
    """Get all wallets for current user"""
    try:
        user_id = get_jwt_identity()
        wallets = Wallet.query.filter_by(user_id=user_id, is_active=True).all()
        
        return jsonify({
            'wallets': [wallet.to_dict() for wallet in wallets]
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get wallets', 'details': str(e)}), 500

@wallet_bp.route('/', methods=['POST'])
@jwt_required()
def create_wallet():
    """Create a new wallet"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data or not data.get('name'):
            return jsonify({'error': 'Wallet name is required'}), 400
        
        name = data.get('name').strip()
        initial_balance = float(data.get('initial_balance', 0.0))
        
        # Check if wallet name already exists for this user
        existing_wallet = Wallet.query.filter_by(
            user_id=user_id, 
            name=name, 
            is_active=True
        ).first()
        
        if existing_wallet:
            return jsonify({'error': 'Wallet name already exists'}), 409
        
        # Create new wallet
        wallet = Wallet(
            name=name,
            initial_balance=initial_balance,
            current_balance=initial_balance,
            user_id=user_id
        )
        
        db.session.add(wallet)
        db.session.commit()
        
        return jsonify({
            'message': 'Wallet created successfully',
            'wallet': wallet.to_dict()
        }), 201
        
    except ValueError:
        return jsonify({'error': 'Invalid initial balance value'}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to create wallet', 'details': str(e)}), 500

@wallet_bp.route('/<int:wallet_id>', methods=['GET'])
@jwt_required()
def get_wallet(wallet_id):
    """Get specific wallet"""
    try:
        user_id = get_jwt_identity()
        wallet = Wallet.query.filter_by(
            id=wallet_id, 
            user_id=user_id, 
            is_active=True
        ).first()
        
        if not wallet:
            return jsonify({'error': 'Wallet not found'}), 404
        
        return jsonify({'wallet': wallet.to_dict()}), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get wallet', 'details': str(e)}), 500

@wallet_bp.route('/<int:wallet_id>', methods=['PUT'])
@jwt_required()
def update_wallet(wallet_id):
    """Update wallet"""
    try:
        user_id = get_jwt_identity()
        wallet = Wallet.query.filter_by(
            id=wallet_id, 
            user_id=user_id, 
            is_active=True
        ).first()
        
        if not wallet:
            return jsonify({'error': 'Wallet not found'}), 404
        
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        # Update allowed fields
        if 'name' in data:
            new_name = data['name'].strip()
            
            # Check if new name already exists for this user (excluding current wallet)
            existing_wallet = Wallet.query.filter_by(
                user_id=user_id, 
                name=new_name, 
                is_active=True
            ).filter(Wallet.id != wallet_id).first()
            
            if existing_wallet:
                return jsonify({'error': 'Wallet name already exists'}), 409
            
            wallet.name = new_name
        
        if 'initial_balance' in data:
            try:
                new_initial_balance = float(data['initial_balance'])
                balance_difference = new_initial_balance - float(wallet.initial_balance)
                
                wallet.initial_balance = new_initial_balance
                wallet.update_balance(balance_difference, 'add')
                
            except ValueError:
                return jsonify({'error': 'Invalid initial balance value'}), 400
        
        db.session.commit()
        
        return jsonify({
            'message': 'Wallet updated successfully',
            'wallet': wallet.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to update wallet', 'details': str(e)}), 500

@wallet_bp.route('/<int:wallet_id>', methods=['DELETE'])
@jwt_required()
def delete_wallet(wallet_id):
    """Deactivate wallet (soft delete)"""
    try:
        user_id = get_jwt_identity()
        wallet = Wallet.query.filter_by(
            id=wallet_id, 
            user_id=user_id, 
            is_active=True
        ).first()
        
        if not wallet:
            return jsonify({'error': 'Wallet not found'}), 404
        
        # Check if wallet has transactions
        if wallet.transactions:
            # Soft delete - just deactivate
            wallet.is_active = False
            db.session.commit()
            return jsonify({'message': 'Wallet deactivated successfully'}), 200
        else:
            # Hard delete if no transactions
            db.session.delete(wallet)
            db.session.commit()
            return jsonify({'message': 'Wallet deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to delete wallet', 'details': str(e)}), 500

@wallet_bp.route('/summary', methods=['GET'])
@jwt_required()
def get_wallets_summary():
    """Get summary of all wallets"""
    try:
        user_id = get_jwt_identity()
        wallets = Wallet.query.filter_by(user_id=user_id, is_active=True).all()
        
        total_balance = sum(float(wallet.current_balance) for wallet in wallets)
        
        summary = {
            'total_wallets': len(wallets),
            'total_balance': total_balance,
            'wallets': [wallet.to_dict() for wallet in wallets]
        }
        
        return jsonify({'summary': summary}), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get wallets summary', 'details': str(e)}), 500
