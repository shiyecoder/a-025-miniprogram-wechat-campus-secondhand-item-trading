# -*- coding: utf-8 -*-
"""
角色管理路由
处理角色的CRUD和角色菜单分配
"""
from flask import Blueprint, request
from models import db, Role, RoleMenu, Menu, Admin
from utils.auth import admin_required
from utils.response import success, error, page_result

# 创建蓝图
role_bp = Blueprint('role', __name__, url_prefix='/api/roles')


@role_bp.route('', methods=['GET'])
@admin_required
def get_roles():
    """获取角色列表（分页）"""
    page = request.args.get('page', type=int)
    page_size = request.args.get('page_size', 10, type=int)
    keyword = request.args.get('keyword', '').strip()

    query = Role.query
    if keyword:
        query = query.filter(Role.name.like(f'%{keyword}%'))

    query = query.order_by(Role.create_time.desc())

    if page:
        total = query.count()
        roles = query.offset((page - 1) * page_size).limit(page_size).all()
        return page_result([r.to_dict() for r in roles], total, page, page_size)
    else:
        roles = query.all()
        return success([r.to_dict() for r in roles])


@role_bp.route('/<int:role_id>', methods=['GET'])
@admin_required
def get_role(role_id):
    """获取角色详情"""
    role = Role.query.get(role_id)
    if not role:
        return error('角色不存在', 404)

    role_dict = role.to_dict()
    # 获取角色关联的菜单ID列表
    menu_ids = [rm.menu_id for rm in RoleMenu.query.filter_by(role_id=role_id).all()]
    role_dict['menu_ids'] = menu_ids
    return success(role_dict)


@role_bp.route('', methods=['POST'])
@admin_required
def create_role():
    """新增角色"""
    data = request.get_json()
    name = data.get('name', '').strip()
    if not name:
        return error('角色名称不能为空')

    existing = Role.query.filter_by(name=name).first()
    if existing:
        return error('角色名称已存在')

    role = Role(
        name=name,
        description=data.get('description', ''),
        status=data.get('status', 1)
    )
    db.session.add(role)
    db.session.commit()
    return success(role.to_dict(), '角色创建成功')


@role_bp.route('/<int:role_id>', methods=['PUT'])
@admin_required
def update_role(role_id):
    """编辑角色"""
    data = request.get_json()
    role = Role.query.get(role_id)
    if not role:
        return error('角色不存在', 404)

    if data.get('name'):
        role.name = data['name'].strip()
    if data.get('description') is not None:
        role.description = data['description']
    if data.get('status') is not None:
        role.status = data['status']

    db.session.commit()
    return success(role.to_dict(), '角色更新成功')


@role_bp.route('/<int:role_id>', methods=['DELETE'])
@admin_required
def delete_role(role_id):
    """删除角色"""
    role = Role.query.get(role_id)
    if not role:
        return error('角色不存在', 404)

    # 检查是否有管理员使用该角色
    admin_count = Admin.query.filter_by(role_id=role_id).count()
    if admin_count > 0:
        return error('该角色下有管理员，无法删除')

    # 删除角色菜单关联
    RoleMenu.query.filter_by(role_id=role_id).delete()
    db.session.delete(role)
    db.session.commit()
    return success(msg='删除成功')


@role_bp.route('/<int:role_id>/menus', methods=['PUT'])
@admin_required
def assign_menus(role_id):
    """为角色分配菜单"""
    data = request.get_json()
    menu_ids = data.get('menu_ids', [])

    role = Role.query.get(role_id)
    if not role:
        return error('角色不存在', 404)

    # 先删除旧的关联
    RoleMenu.query.filter_by(role_id=role_id).delete()

    # 创建新的关联
    for menu_id in menu_ids:
        role_menu = RoleMenu(role_id=role_id, menu_id=menu_id)
        db.session.add(role_menu)

    db.session.commit()
    return success(msg='菜单分配成功')


@role_bp.route('/<int:role_id>/menus', methods=['GET'])
@admin_required
def get_role_menus(role_id):
    """获取角色的菜单ID列表"""
    role = Role.query.get(role_id)
    if not role:
        return error('角色不存在', 404)

    menu_ids = [rm.menu_id for rm in RoleMenu.query.filter_by(role_id=role_id).all()]
    return success(menu_ids)
