# -*- coding: utf-8 -*-
"""
管理员认证路由
处理管理员登录、获取用户信息、修改密码、上传头像等功能
"""
from datetime import datetime
from flask import Blueprint, request
from flask_jwt_extended import create_access_token, get_jwt_identity
from models import db, Admin
from utils.auth import hash_password, verify_password, admin_required
from utils.response import success, error

# 创建蓝图
auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')


@auth_bp.route('/login', methods=['POST'])
def admin_login():
    """管理员登录接口"""
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()

    # 参数校验
    if not username or not password:
        return error('用户名和密码不能为空')

    # 查找管理员
    admin = Admin.query.filter_by(username=username).first()
    if not admin:
        return error('用户名或密码错误')

    # 验证密码
    if not verify_password(password, admin.password):
        return error('用户名或密码错误')

    # 检查状态
    if admin.status != 1:
        return error('账号已被禁用')

    # 更新最后登录时间
    admin.last_login_time = datetime.now()
    db.session.commit()

    # 生成Token
    token = create_access_token(
        identity={'id': admin.id, 'type': 'admin', 'role_id': admin.role_id}
    )

    return success({
        'token': token,
        'admin': admin.to_dict()
    }, '登录成功')


@auth_bp.route('/info', methods=['GET'])
@admin_required
def get_admin_info():
    """获取当前管理员信息"""
    identity = get_jwt_identity()
    admin = Admin.query.get(identity['id'])
    if not admin:
        return error('管理员不存在', 404)
    return success(admin.to_dict())


@auth_bp.route('/password', methods=['PUT'])
@admin_required
def change_password():
    """修改管理员密码"""
    identity = get_jwt_identity()
    data = request.get_json()
    old_password = data.get('old_password', '').strip()
    new_password = data.get('new_password', '').strip()

    if not old_password or not new_password:
        return error('请输入旧密码和新密码')

    if len(new_password) < 6:
        return error('新密码长度不能少于6位')

    admin = Admin.query.get(identity['id'])
    if not verify_password(old_password, admin.password):
        return error('旧密码错误')

    admin.password = hash_password(new_password)
    db.session.commit()
    return success(msg='密码修改成功')


@auth_bp.route('/profile', methods=['PUT'])
@admin_required
def update_profile():
    """修改管理员个人信息"""
    identity = get_jwt_identity()
    data = request.get_json()
    admin = Admin.query.get(identity['id'])

    if data.get('name'):
        admin.name = data['name'].strip()
    if data.get('avatar') is not None:
        admin.avatar = data['avatar']

    db.session.commit()
    return success(admin.to_dict(), '个人信息更新成功')
