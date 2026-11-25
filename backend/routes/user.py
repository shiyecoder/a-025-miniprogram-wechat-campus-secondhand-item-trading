# -*- coding: utf-8 -*-
"""
用户管理路由
处理用户的CRUD操作、认证审核等后台管理功能
"""
from flask import Blueprint, request
from flask_jwt_extended import get_jwt_identity
from models import db, User
from utils.auth import admin_required
from utils.response import success, error, page_result

# 创建蓝图
user_bp = Blueprint('user', __name__, url_prefix='/api/users')


@user_bp.route('', methods=['GET'])
@admin_required
def get_users():
    """获取用户列表（分页、搜索、筛选）"""
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    keyword = request.args.get('keyword', '').strip()
    status = request.args.get('status', type=int)
    is_authenticated = request.args.get('is_authenticated', type=int)

    # 构建查询
    query = User.query
    if keyword:
        query = query.filter(
            db.or_(
                User.nickname.like(f'%{keyword}%'),
                User.student_id.like(f'%{keyword}%'),
                User.real_name.like(f'%{keyword}%'),
                User.phone.like(f'%{keyword}%')
            )
        )
    if status is not None:
        query = query.filter(User.status == status)
    if is_authenticated is not None:
        query = query.filter(User.is_authenticated == is_authenticated)

    # 按创建时间倒序排列
    query = query.order_by(User.create_time.desc())
    total = query.count()
    users = query.offset((page - 1) * page_size).limit(page_size).all()

    return page_result([u.to_dict() for u in users], total, page, page_size)


@user_bp.route('/<int:user_id>', methods=['GET'])
@admin_required
def get_user(user_id):
    """获取单个用户详情"""
    user = User.query.get(user_id)
    if not user:
        return error('用户不存在', 404)
    return success(user.to_dict())


@user_bp.route('/<int:user_id>/status', methods=['PUT'])
@admin_required
def update_user_status(user_id):
    """更新用户状态（启用/禁用）"""
    data = request.get_json()
    user = User.query.get(user_id)
    if not user:
        return error('用户不存在', 404)

    user.status = data.get('status', user.status)
    db.session.commit()
    return success(user.to_dict(), '用户状态更新成功')


@user_bp.route('/<int:user_id>/authenticate', methods=['PUT'])
@admin_required
def authenticate_user(user_id):
    """审核用户认证信息"""
    data = request.get_json()
    user = User.query.get(user_id)
    if not user:
        return error('用户不存在', 404)

    user.is_authenticated = data.get('is_authenticated', user.is_authenticated)
    db.session.commit()
    return success(user.to_dict(), '认证状态更新成功')


@user_bp.route('/<int:user_id>', methods=['PUT'])
@admin_required
def update_user(user_id):
    """管理员编辑用户信息"""
    data = request.get_json()
    user = User.query.get(user_id)
    if not user:
        return error('用户不存在', 404)

    allowed = ['nickname', 'phone', 'real_name', 'student_id', 'email', 'status', 'is_authenticated']
    for k in allowed:
        if k in data:
            setattr(user, k, data[k])
    db.session.commit()
    return success(user.to_dict(), '用户信息更新成功')


@user_bp.route('/<int:user_id>', methods=['DELETE'])
@admin_required
def delete_user(user_id):
    """删除用户"""
    user = User.query.get(user_id)
    if not user:
        return error('用户不存在', 404)
    db.session.delete(user)
    db.session.commit()
    return success(msg='删除成功')
