# -*- coding: utf-8 -*-
"""
管理员管理路由
处理管理员账号的CRUD操作
"""
from flask import Blueprint, request
from models import db, Admin
from utils.auth import admin_required, hash_password
from utils.response import success, error, page_result

# 创建蓝图
admin_manage_bp = Blueprint('admin_manage', __name__, url_prefix='/api/admins')


@admin_manage_bp.route('', methods=['GET'])
@admin_required
def get_admins():
    """获取管理员列表（分页、搜索）"""
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    keyword = request.args.get('keyword', '').strip()

    query = Admin.query
    if keyword:
        query = query.filter(
            db.or_(
                Admin.username.like(f'%{keyword}%'),
                Admin.name.like(f'%{keyword}%')
            )
        )

    query = query.order_by(Admin.create_time.desc())
    total = query.count()
    admins = query.offset((page - 1) * page_size).limit(page_size).all()

    return page_result([a.to_dict() for a in admins], total, page, page_size)


@admin_manage_bp.route('/<int:admin_id>', methods=['GET'])
@admin_required
def get_admin(admin_id):
    """获取管理员详情"""
    admin = Admin.query.get(admin_id)
    if not admin:
        return error('管理员不存在', 404)
    return success(admin.to_dict())


@admin_manage_bp.route('', methods=['POST'])
@admin_required
def create_admin():
    """新增管理员"""
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()
    name = data.get('name', '').strip()

    if not username or not password or not name:
        return error('请完善管理员信息')

    # 检查用户名是否已存在
    existing = Admin.query.filter_by(username=username).first()
    if existing:
        return error('用户名已存在')

    admin = Admin(
        username=username,
        password=hash_password(password),
        name=name,
        role_id=data.get('role_id'),
        status=data.get('status', 1)
    )
    db.session.add(admin)
    db.session.commit()
    return success(admin.to_dict(), '管理员创建成功')


@admin_manage_bp.route('/<int:admin_id>', methods=['PUT'])
@admin_required
def update_admin(admin_id):
    """编辑管理员"""
    data = request.get_json()
    admin = Admin.query.get(admin_id)
    if not admin:
        return error('管理员不存在', 404)

    if data.get('name'):
        admin.name = data['name'].strip()
    if data.get('role_id') is not None:
        admin.role_id = data['role_id']
    if data.get('status') is not None:
        admin.status = data['status']
    if data.get('password'):
        admin.password = hash_password(data['password'].strip())

    db.session.commit()
    return success(admin.to_dict(), '管理员更新成功')


@admin_manage_bp.route('/<int:admin_id>', methods=['DELETE'])
@admin_required
def delete_admin(admin_id):
    """删除管理员"""
    admin = Admin.query.get(admin_id)
    if not admin:
        return error('管理员不存在', 404)

    # 不允许删除自己
    from flask_jwt_extended import get_jwt_identity
    identity = get_jwt_identity()
    if identity['id'] == admin_id:
        return error('不能删除自己的账号')

    db.session.delete(admin)
    db.session.commit()
    return success(msg='删除成功')
