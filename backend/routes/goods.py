# -*- coding: utf-8 -*-
"""
商品管理路由
处理商品的CRUD、搜索、审核等功能
"""
from flask import Blueprint, request
from flask_jwt_extended import get_jwt_identity
from models import db, Goods, GoodsCategory
from utils.auth import admin_required, login_required
from utils.response import success, error, page_result

# 创建蓝图
goods_bp = Blueprint('goods', __name__, url_prefix='/api/goods')


@goods_bp.route('', methods=['GET'])
def get_goods_list():
    """获取商品列表（分页、搜索、筛选）- 公开接口"""
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    keyword = request.args.get('keyword', '').strip()
    category_id = request.args.get('category_id', type=int)
    status = request.args.get('status', type=int)
    min_price = request.args.get('min_price', type=float)
    max_price = request.args.get('max_price', type=float)
    sort_by = request.args.get('sort_by', 'create_time')  # create_time, price, view_count
    user_id = request.args.get('user_id', type=int)

    # 构建查询
    query = Goods.query
    if keyword:
        query = query.filter(
            db.or_(
                Goods.title.like(f'%{keyword}%'),
                Goods.content.like(f'%{keyword}%')
            )
        )
    if category_id:
        query = query.filter(Goods.category_id == category_id)
    if status is not None:
        query = query.filter(Goods.status == status)
    if min_price is not None:
        query = query.filter(Goods.price >= min_price)
    if max_price is not None:
        query = query.filter(Goods.price <= max_price)
    if user_id:
        query = query.filter(Goods.user_id == user_id)

    # 排序
    if sort_by == 'price':
        query = query.order_by(Goods.price.asc())
    elif sort_by == 'price_desc':
        query = query.order_by(Goods.price.desc())
    elif sort_by == 'view_count':
        query = query.order_by(Goods.view_count.desc())
    else:
        query = query.order_by(Goods.create_time.desc())

    total = query.count()
    goods = query.offset((page - 1) * page_size).limit(page_size).all()

    return page_result([g.to_dict() for g in goods], total, page, page_size)


@goods_bp.route('/<int:goods_id>', methods=['GET'])
def get_goods_detail(goods_id):
    """获取商品详情 - 公开接口"""
    goods = Goods.query.get(goods_id)
    if not goods:
        return error('商品不存在', 404)

    # 增加浏览量
    goods.view_count += 1
    db.session.commit()

    return success(goods.to_dict())


@goods_bp.route('', methods=['POST'])
@login_required
def create_goods():
    """发布商品"""
    identity = get_jwt_identity()
    data = request.get_json()

    # 参数校验
    title = data.get('title', '').strip()
    if not title or len(title) > 100:
        return error('商品标题不能为空且不超过100字')

    price = data.get('price')
    if price is None or float(price) < 0:
        return error('请输入有效的价格')

    category_id = data.get('category_id')
    if not category_id:
        return error('请选择商品分类')

    # 确定用户ID
    user_id = identity.get('id')

    # 创建商品
    goods = Goods(
        user_id=user_id,
        category_id=category_id,
        title=title,
        price=price,
        original_price=data.get('original_price'),
        content=data.get('content', ''),
        images=data.get('images', ''),
        trade_type=data.get('trade_type', '当面交易'),
        trade_location=data.get('trade_location', ''),
        status=1  # 默认上架
    )
    db.session.add(goods)
    db.session.commit()

    return success(goods.to_dict(), '商品发布成功')


@goods_bp.route('/<int:goods_id>', methods=['PUT'])
@login_required
def update_goods(goods_id):
    """编辑商品"""
    identity = get_jwt_identity()
    data = request.get_json()
    goods = Goods.query.get(goods_id)

    if not goods:
        return error('商品不存在', 404)

    # 非管理员只能修改自己的商品
    if identity.get('type') != 'admin' and goods.user_id != identity.get('id'):
        return error('无权修改此商品', 403)

    # 更新字段
    if data.get('title'):
        goods.title = data['title'].strip()
    if data.get('price') is not None:
        goods.price = data['price']
    if data.get('original_price') is not None:
        goods.original_price = data['original_price']
    if data.get('category_id'):
        goods.category_id = data['category_id']
    if data.get('content') is not None:
        goods.content = data['content']
    if data.get('images') is not None:
        goods.images = data['images']
    if data.get('trade_type'):
        goods.trade_type = data['trade_type']
    if data.get('trade_location') is not None:
        goods.trade_location = data['trade_location']
    if data.get('status') is not None:
        goods.status = data['status']

    db.session.commit()
    return success(goods.to_dict(), '商品更新成功')


@goods_bp.route('/<int:goods_id>', methods=['DELETE'])
@admin_required
def delete_goods(goods_id):
    """删除商品（管理员）"""
    goods = Goods.query.get(goods_id)
    if not goods:
        return error('商品不存在', 404)
    db.session.delete(goods)
    db.session.commit()
    return success(msg='删除成功')


@goods_bp.route('/<int:goods_id>/status', methods=['PUT'])
@admin_required
def update_goods_status(goods_id):
    """更新商品状态（管理员）"""
    data = request.get_json()
    goods = Goods.query.get(goods_id)
    if not goods:
        return error('商品不存在', 404)

    goods.status = data.get('status', goods.status)
    db.session.commit()
    return success(goods.to_dict(), '商品状态更新成功')
