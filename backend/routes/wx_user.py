# -*- coding: utf-8 -*-
"""
小程序端用户接口路由
处理小程序端的用户注册、登录、个人信息管理等功能
"""
from flask import Blueprint, request
from flask_jwt_extended import create_access_token, get_jwt_identity
from models import db, User
from utils.auth import hash_password, verify_password, user_required
from utils.response import success, error
import re

# 创建蓝图
wx_user_bp = Blueprint('wx_user', __name__, url_prefix='/api/wx/user')


@wx_user_bp.route('/login', methods=['POST'])
def wx_login():
    """小程序用户登录（通过openid或账号密码）"""
    data = request.get_json()

    # 方式一：通过openid登录（微信授权）
    openid = data.get('openid')
    if openid:
        user = User.query.filter_by(openid=openid).first()
        if not user:
            # 首次登录，自动创建账号
            user = User(
                openid=openid,
                nickname=data.get('nickname', '微信用户'),
                avatar=data.get('avatar', ''),
                status=1
            )
            db.session.add(user)
            db.session.commit()

        if user.status != 1:
            return error('账号已被禁用')

        token = create_access_token(identity={'id': user.id, 'type': 'user'})
        return success({'token': token, 'user': user.to_dict()}, '登录成功')

    # 方式二：通过学号+密码登录
    student_id = data.get('student_id', '').strip()
    password = data.get('password', '').strip()

    if not student_id or not password:
        return error('请输入学号和密码')

    user = User.query.filter_by(student_id=student_id).first()
    if not user:
        return error('学号或密码错误')
    if not user.password or not verify_password(password, user.password):
        return error('学号或密码错误')
    if user.status != 1:
        return error('账号已被禁用')

    token = create_access_token(identity={'id': user.id, 'type': 'user'})
    return success({'token': token, 'user': user.to_dict()}, '登录成功')


@wx_user_bp.route('/register', methods=['POST'])
def wx_register():
    """小程序用户注册"""
    data = request.get_json()
    student_id = data.get('student_id', '').strip()
    password = data.get('password', '').strip()
    nickname = data.get('nickname', '').strip()
    real_name = data.get('real_name', '').strip()

    # 参数校验
    if not student_id or not password:
        return error('学号和密码不能为空')

    # 学号格式校验（13位纯数字）
    if not re.match(r'^\d{13}$', student_id):
        return error('请输入13位有效学号')

    if len(password) < 6:
        return error('密码长度不能少于6位')

    # 检查学号是否已注册
    existing = User.query.filter_by(student_id=student_id).first()
    if existing:
        return error('该学号已注册')

    user = User(
        student_id=student_id,
        password=hash_password(password),
        nickname=nickname or f'用户{student_id[-4:]}',
        real_name=real_name,
        is_authenticated=1 if real_name else 0,
        status=1
    )
    db.session.add(user)
    db.session.commit()

    token = create_access_token(identity={'id': user.id, 'type': 'user'})
    return success({'token': token, 'user': user.to_dict()}, '注册成功')


@wx_user_bp.route('/info', methods=['GET'])
@user_required
def get_user_info():
    """获取当前用户信息"""
    identity = get_jwt_identity()
    user = User.query.get(identity['id'])
    if not user:
        return error('用户不存在', 404)
    return success(user.to_dict())


@wx_user_bp.route('/info', methods=['PUT'])
@user_required
def update_user_info():
    """修改个人信息"""
    identity = get_jwt_identity()
    data = request.get_json()
    user = User.query.get(identity['id'])

    if data.get('nickname'):
        user.nickname = data['nickname'].strip()
    if data.get('avatar') is not None:
        user.avatar = data['avatar']
    if data.get('phone'):
        user.phone = data['phone'].strip()
    if data.get('real_name'):
        user.real_name = data['real_name'].strip()

    db.session.commit()
    return success(user.to_dict(), '信息更新成功')


@wx_user_bp.route('/password', methods=['PUT'])
@user_required
def change_user_password():
    """修改用户密码"""
    identity = get_jwt_identity()
    data = request.get_json()
    old_password = data.get('old_password', '').strip()
    new_password = data.get('new_password', '').strip()

    if not old_password or not new_password:
        return error('请输入旧密码和新密码')
    if len(new_password) < 6:
        return error('新密码长度不能少于6位')

    user = User.query.get(identity['id'])
    if user.password and not verify_password(old_password, user.password):
        return error('旧密码错误')

    user.password = hash_password(new_password)
    db.session.commit()
    return success(msg='密码修改成功')


@wx_user_bp.route('/bind', methods=['POST'])
@user_required
def bind_student_id():
    """绑定学号（实名认证）"""
    identity = get_jwt_identity()
    data = request.get_json()
    student_id = data.get('student_id', '').strip()
    real_name = data.get('real_name', '').strip()

    if not student_id or not real_name:
        return error('学号和姓名不能为空')

    # 学号格式校验
    if not re.match(r'^\d{13}$', student_id):
        return error('请输入13位有效学号')

    # 检查学号是否已被绑定
    existing = User.query.filter_by(student_id=student_id).first()
    if existing and existing.id != identity['id']:
        return error('该学号已被其他用户绑定')

    user = User.query.get(identity['id'])
    user.student_id = student_id
    user.real_name = real_name
    user.is_authenticated = 1
    db.session.commit()

    return success(user.to_dict(), '学号绑定成功')
