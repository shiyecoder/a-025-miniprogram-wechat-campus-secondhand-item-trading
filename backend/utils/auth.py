# -*- coding: utf-8 -*-
"""
认证工具模块
JWT Token相关功能、密码加密与验证
"""
import hashlib
from functools import wraps
from flask import request, jsonify
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request


def hash_password(password):
    """使用SHA256加密密码"""
    return hashlib.sha256(password.encode('utf-8')).hexdigest()


def verify_password(password, hashed):
    """验证密码是否正确"""
    return hash_password(password) == hashed


def admin_required(fn):
    """管理员身份验证装饰器"""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            verify_jwt_in_request()
            identity = get_jwt_identity()
            # 检查是否为管理员身份
            if not identity or identity.get('type') != 'admin':
                return jsonify({'code': 401, 'msg': '需要管理员权限', 'data': None}), 401
        except Exception:
            return jsonify({'code': 401, 'msg': '未登录或Token已过期', 'data': None}), 401
        return fn(*args, **kwargs)
    return wrapper


def user_required(fn):
    """用户身份验证装饰器"""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            verify_jwt_in_request()
            identity = get_jwt_identity()
            # 检查是否为用户身份
            if not identity or identity.get('type') != 'user':
                return jsonify({'code': 401, 'msg': '需要用户权限', 'data': None}), 401
        except Exception:
            return jsonify({'code': 401, 'msg': '未登录或Token已过期', 'data': None}), 401
        return fn(*args, **kwargs)
    return wrapper


def login_required(fn):
    """通用登录验证装饰器（管理员或用户均可）"""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            verify_jwt_in_request()
        except Exception:
            return jsonify({'code': 401, 'msg': '未登录或Token已过期', 'data': None}), 401
        return fn(*args, **kwargs)
    return wrapper
