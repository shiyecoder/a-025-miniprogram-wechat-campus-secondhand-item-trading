# -*- coding: utf-8 -*-
"""
菜单管理路由
处理菜单的CRUD和角色菜单分配
"""
from flask import Blueprint, request
from models import db, Menu, RoleMenu
from utils.auth import admin_required
from utils.response import success, error
from flask_jwt_extended import get_jwt_identity

# 创建蓝图
menu_bp = Blueprint('menu', __name__, url_prefix='/api/menus')


@menu_bp.route('', methods=['GET'])
@admin_required
def get_menus():
    """获取菜单列表（树形结构）"""
    menus = Menu.query.order_by(Menu.sort_order.asc()).all()
    tree = build_menu_tree(menus, 0)
    return success(tree)


def build_menu_tree(menus, parent_id):
    """递归构建菜单树"""
    tree = []
    for menu in menus:
        if menu.parent_id == parent_id:
            node = menu.to_dict()
            node['children'] = build_menu_tree(menus, menu.id)
            tree.append(node)
    return tree


@menu_bp.route('/my', methods=['GET'])
@admin_required
def get_my_menus():
    """根据当前管理员角色获取其拥有的菜单（动态菜单）"""
    identity = get_jwt_identity()
    role_id = identity.get('role_id')

    if not role_id:
        # 没有角色则返回空菜单
        return success([])

    # 查询该角色关联的菜单ID
    role_menu_ids = [rm.menu_id for rm in RoleMenu.query.filter_by(role_id=role_id).all()]

    if not role_menu_ids:
        return success([])

    # 只获取非隐藏的菜单
    menus = Menu.query.filter(
        Menu.id.in_(role_menu_ids),
        Menu.is_hidden == 0
    ).order_by(Menu.sort_order.asc()).all()

    tree = build_menu_tree(menus, 0)
    return success(tree)


@menu_bp.route('', methods=['POST'])
@admin_required
def create_menu():
    """新增菜单"""
    data = request.get_json()
    name = data.get('name', '').strip()
    if not name:
        return error('菜单名称不能为空')

    menu = Menu(
        name=name,
        path=data.get('path', ''),
        component=data.get('component', ''),
        icon=data.get('icon', ''),
        parent_id=data.get('parent_id', 0),
        sort_order=data.get('sort_order', 0),
        is_hidden=data.get('is_hidden', 0)
    )
    db.session.add(menu)
    db.session.commit()
    return success(menu.to_dict(), '菜单创建成功')


@menu_bp.route('/<int:menu_id>', methods=['PUT'])
@admin_required
def update_menu(menu_id):
    """编辑菜单"""
    data = request.get_json()
    menu = Menu.query.get(menu_id)
    if not menu:
        return error('菜单不存在', 404)

    if data.get('name'):
        menu.name = data['name'].strip()
    if data.get('path') is not None:
        menu.path = data['path']
    if data.get('component') is not None:
        menu.component = data['component']
    if data.get('icon') is not None:
        menu.icon = data['icon']
    if data.get('parent_id') is not None:
        menu.parent_id = data['parent_id']
    if data.get('sort_order') is not None:
        menu.sort_order = data['sort_order']
    if data.get('is_hidden') is not None:
        menu.is_hidden = data['is_hidden']

    db.session.commit()
    return success(menu.to_dict(), '菜单更新成功')


@menu_bp.route('/<int:menu_id>', methods=['DELETE'])
@admin_required
def delete_menu(menu_id):
    """删除菜单"""
    menu = Menu.query.get(menu_id)
    if not menu:
        return error('菜单不存在', 404)

    # 检查是否有子菜单
    children = Menu.query.filter_by(parent_id=menu_id).count()
    if children > 0:
        return error('该菜单下有子菜单，无法删除')

    # 删除角色菜单关联
    RoleMenu.query.filter_by(menu_id=menu_id).delete()
    db.session.delete(menu)
    db.session.commit()
    return success(msg='删除成功')
