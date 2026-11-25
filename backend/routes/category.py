# -*- coding: utf-8 -*-
"""
商品分类管理路由
处理分类的CRUD操作
"""
from flask import Blueprint, request
from models import db, GoodsCategory
from utils.auth import admin_required
from utils.response import success, error, page_result

# 创建蓝图
category_bp = Blueprint('category', __name__, url_prefix='/api/categories')


@category_bp.route('', methods=['GET'])
def get_categories():
    """获取分类列表 - 公开接口"""
    # 支持两种模式：树形结构或平铺列表
    mode = request.args.get('mode', 'list')  # list或tree
    status = request.args.get('status', type=int)

    query = GoodsCategory.query
    if status is not None:
        query = query.filter(GoodsCategory.status == status)
    query = query.order_by(GoodsCategory.sort_order.asc())

    categories = query.all()

    if mode == 'tree':
        # 构建树形结构
        tree = build_category_tree(categories, 0)
        return success(tree)
    else:
        # 支持分页
        page = request.args.get('page', type=int)
        if page:
            page_size = request.args.get('page_size', 10, type=int)
            total = len(categories)
            start = (page - 1) * page_size
            end = start + page_size
            items = categories[start:end]
            return page_result([c.to_dict() for c in items], total, page, page_size)
        return success([c.to_dict() for c in categories])


def build_category_tree(categories, parent_id):
    """递归构建分类树形结构"""
    tree = []
    for cat in categories:
        if cat.parent_id == parent_id:
            node = cat.to_dict()
            node['children'] = build_category_tree(categories, cat.id)
            tree.append(node)
    return tree


@category_bp.route('/<int:cat_id>', methods=['GET'])
def get_category(cat_id):
    """获取单个分类详情"""
    category = GoodsCategory.query.get(cat_id)
    if not category:
        return error('分类不存在', 404)
    return success(category.to_dict())


@category_bp.route('', methods=['POST'])
@admin_required
def create_category():
    """新增分类"""
    data = request.get_json()
    name = data.get('name', '').strip()
    if not name:
        return error('分类名称不能为空')

    # 检查同名分类
    existing = GoodsCategory.query.filter_by(name=name, parent_id=data.get('parent_id', 0)).first()
    if existing:
        return error('相同层级下已存在同名分类')

    category = GoodsCategory(
        name=name,
        parent_id=data.get('parent_id', 0),
        sort_order=data.get('sort_order', 0),
        status=data.get('status', 1)
    )
    db.session.add(category)
    db.session.commit()
    return success(category.to_dict(), '分类创建成功')


@category_bp.route('/<int:cat_id>', methods=['PUT'])
@admin_required
def update_category(cat_id):
    """编辑分类"""
    data = request.get_json()
    category = GoodsCategory.query.get(cat_id)
    if not category:
        return error('分类不存在', 404)

    if data.get('name'):
        category.name = data['name'].strip()
    if data.get('parent_id') is not None:
        category.parent_id = data['parent_id']
    if data.get('sort_order') is not None:
        category.sort_order = data['sort_order']
    if data.get('status') is not None:
        category.status = data['status']

    db.session.commit()
    return success(category.to_dict(), '分类更新成功')


@category_bp.route('/<int:cat_id>', methods=['DELETE'])
@admin_required
def delete_category(cat_id):
    """删除分类"""
    category = GoodsCategory.query.get(cat_id)
    if not category:
        return error('分类不存在', 404)

    # 检查是否有子分类
    children = GoodsCategory.query.filter_by(parent_id=cat_id).count()
    if children > 0:
        return error('该分类下有子分类，无法删除')

    db.session.delete(category)
    db.session.commit()
    return success(msg='删除成功')
