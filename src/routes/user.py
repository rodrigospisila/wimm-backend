from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from src.models.database import db
from src.models.user import User, ThemePreference

user_bp = Blueprint('user', __name__)

@user_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    """Get current user profile"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify({'user': user.to_dict()}), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get profile', 'details': str(e)}), 500

@user_bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    """Update current user profile"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        # Update allowed fields
        if 'name' in data:
            user.name = data['name'].strip()
        
        if 'theme_preference' in data:
            theme = data['theme_preference'].lower()
            if theme in ['light', 'dark', 'system']:
                user.theme_preference = ThemePreference(theme)
            else:
                return jsonify({'error': 'Invalid theme preference'}), 400
        
        if 'biometric_enabled' in data:
            user.biometric_enabled = bool(data['biometric_enabled'])
        
        if 'pin_code' in data:
            pin_code = data['pin_code']
            if pin_code and (len(pin_code) != 6 or not pin_code.isdigit()):
                return jsonify({'error': 'PIN code must be 6 digits'}), 400
            user.pin_code = pin_code
        
        if 'notification_settings' in data:
            notification_settings = data['notification_settings']
            if isinstance(notification_settings, dict):
                user.notification_settings = notification_settings
        
        db.session.commit()
        
        return jsonify({
            'message': 'Profile updated successfully',
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to update profile', 'details': str(e)}), 500

@user_bp.route('/settings', methods=['GET'])
@jwt_required()
def get_settings():
    """Get user settings"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        settings = {
            'theme_preference': user.theme_preference.value if user.theme_preference else 'system',
            'biometric_enabled': user.biometric_enabled,
            'notification_settings': user.notification_settings,
            'pin_code_set': bool(user.pin_code)
        }
        
        return jsonify({'settings': settings}), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get settings', 'details': str(e)}), 500

@user_bp.route('/settings', methods=['PUT'])
@jwt_required()
def update_settings():
    """Update user settings"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        # Update settings
        if 'theme_preference' in data:
            theme = data['theme_preference'].lower()
            if theme in ['light', 'dark', 'system']:
                user.theme_preference = ThemePreference(theme)
            else:
                return jsonify({'error': 'Invalid theme preference'}), 400
        
        if 'biometric_enabled' in data:
            user.biometric_enabled = bool(data['biometric_enabled'])
        
        if 'notification_settings' in data:
            notification_settings = data['notification_settings']
            if isinstance(notification_settings, dict):
                # Merge with existing settings
                current_settings = user.notification_settings or {}
                current_settings.update(notification_settings)
                user.notification_settings = current_settings
        
        db.session.commit()
        
        return jsonify({'message': 'Settings updated successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to update settings', 'details': str(e)}), 500

@user_bp.route('/pin', methods=['POST'])
@jwt_required()
def set_pin():
    """Set or update PIN code"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        data = request.get_json()
        
        if not data or 'pin_code' not in data:
            return jsonify({'error': 'PIN code is required'}), 400
        
        pin_code = data['pin_code']
        
        if not pin_code or len(pin_code) != 6 or not pin_code.isdigit():
            return jsonify({'error': 'PIN code must be 6 digits'}), 400
        
        user.pin_code = pin_code
        db.session.commit()
        
        return jsonify({'message': 'PIN code set successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to set PIN code', 'details': str(e)}), 500

@user_bp.route('/pin', methods=['DELETE'])
@jwt_required()
def remove_pin():
    """Remove PIN code"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        user.pin_code = None
        db.session.commit()
        
        return jsonify({'message': 'PIN code removed successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to remove PIN code', 'details': str(e)}), 500
