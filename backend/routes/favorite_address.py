# -*- coding: utf-8 -*-
"""
收藏与地址管理路由
"""
from flask import Blueprint, request
from flask_jwt_extended import get_jwt_identity
from models import db, Favorite, Address
from utils.auth import login_required
from utils.response import success, error, page_result

# 创建蓝图
favorite_bp = Blueprint('favorite', __name__, url_prefix='/api/favorites')
address_bp = Blueprint('address', __name__, url_prefix='/api/addresses')


# ===== 收藏相关接口 =====

@favorite_bp.route('', methods=['GET'])
@login_required
def get_favorites():
    """获取收藏列表（分页）"""
    identity = get_jwt_identity()
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)

    query = Favorite.query.filter_by(user_id=identity['id'])
    query = query.order_by(Favorite.create_time.desc())
    total = query.count()
    favorites = query.offset((page - 1) * page_size).limit(page_size).all()

    return page_result([f.to_dict() for f in favorites], total, page, page_size)


@favorite_bp.route('', methods=['POST'])
@login_required
def add_favorite():
    """添加收藏"""
    identity = get_jwt_identity()
    data = request.get_json()
    goods_id = data.get('goods_id')

    if not goods_id:
        return error('请选择商品')

    # 检查是否已收藏
    existing = Favorite.query.filter_by(user_id=identity['id'], goods_id=goods_id).first()
    if existing:
        return error('已收藏该商品')

    favorite = Favorite(user_id=identity['id'], goods_id=goods_id)
    db.session.add(favorite)
    db.session.commit()
    return success(favorite.to_dict(), '收藏成功')


@favorite_bp.route('/<int:fav_id>', methods=['DELETE'])
@login_required
def remove_favorite(fav_id):
    """取消收藏（支持传入favorite id或goods_id）"""
    identity = get_jwt_identity()
    favorite = Favorite.query.get(fav_id)
    if not favorite:
        # 尝试按goods_id查找
        favorite = Favorite.query.filter_by(user_id=identity['id'], goods_id=fav_id).first()
    if not favorite:
        return error('收藏不存在', 404)
    db.session.delete(favorite)
    db.session.commit()
    return success(msg='取消收藏成功')


@favorite_bp.route('/check/<int:goods_id>', methods=['GET'])
@login_required
def check_favorite(goods_id):
    """检查是否已收藏某商品"""
    identity = get_jwt_identity()
    fav = Favorite.query.filter_by(user_id=identity['id'], goods_id=goods_id).first()
    return success({'is_favorite': fav is not None, 'favorite_id': fav.id if fav else None})


# ===== 地址相关接口 =====

@address_bp.route('', methods=['GET'])
@login_required
def get_addresses():
    """获取地址列表"""
    identity = get_jwt_identity()
    addresses = Address.query.filter_by(user_id=identity['id']).order_by(Address.is_default.desc()).all()
    return success([a.to_dict() for a in addresses])


@address_bp.route('', methods=['POST'])
@login_required
def create_address():
    """新增地址"""
    identity = get_jwt_identity()
    data = request.get_json()

    name = data.get('name', '').strip()
    phone = data.get('phone', '').strip()
    address_text = data.get('address', '').strip()

    if not name or not phone or not address_text:
        return error('请完善地址信息')

    is_default = data.get('is_default', 0)
    # 如果设为默认，取消其他默认地址
    if is_default:
        Address.query.filter_by(user_id=identity['id']).update({'is_default': 0})

    address = Address(
        user_id=identity['id'],
        name=name,
        phone=phone,
        address=address_text,
        is_default=is_default
    )
    db.session.add(address)
    db.session.commit()
    return success(address.to_dict(), '地址添加成功')


@address_bp.route('/<int:addr_id>', methods=['PUT'])
@login_required
def update_address(addr_id):
    """编辑地址"""
    identity = get_jwt_identity()
    data = request.get_json()
    address = Address.query.get(addr_id)

    if not address:
        return error('地址不存在', 404)

    if data.get('name'):
        address.name = data['name'].strip()
    if data.get('phone'):
        address.phone = data['phone'].strip()
    if data.get('address'):
        address.address = data['address'].strip()
    if data.get('is_default') is not None:
        if data['is_default']:
            Address.query.filter_by(user_id=identity['id']).update({'is_default': 0})
        address.is_default = data['is_default']

    db.session.commit()
    return success(address.to_dict(), '地址更新成功')


@address_bp.route('/<int:addr_id>', methods=['DELETE'])
@login_required
def delete_address(addr_id):
    """删除地址"""
    address = Address.query.get(addr_id)
    if not address:
        return error('地址不存在', 404)
    db.session.delete(address)
    db.session.commit()
    return success(msg='删除成功')
