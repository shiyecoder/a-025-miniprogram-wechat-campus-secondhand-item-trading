# -*- coding: utf-8 -*-
"""
交易管理路由
处理交易记录的CRUD操作
"""
from flask import Blueprint, request
from flask_jwt_extended import get_jwt_identity
from models import db, Transaction, Goods
from utils.auth import admin_required, login_required
from utils.response import success, error, page_result

# 创建蓝图
transaction_bp = Blueprint('transaction', __name__, url_prefix='/api/transactions')


@transaction_bp.route('', methods=['GET'])
@login_required
def get_transactions():
    """获取交易列表（分页、筛选）"""
    identity = get_jwt_identity()
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    status = request.args.get('status', type=int)
    keyword = request.args.get('keyword', '').strip()
    user_id = request.args.get('user_id', type=int)
    mine = request.args.get('mine', type=int)
    role = request.args.get('role', '').strip()  # buyer=我买的, seller=我卖的

    query = Transaction.query
    if status is not None:
        query = query.filter(Transaction.status == status)
    if keyword:
        query = query.join(Goods).filter(Goods.title.like(f'%{keyword}%'))
    # 小程序端只看自己的订单
    if mine:
        uid = identity['id']
        if role == 'buyer':
            query = query.filter(Transaction.buyer_id == uid)
        elif role == 'seller':
            query = query.filter(Transaction.seller_id == uid)
        else:
            query = query.filter(
                db.or_(
                    Transaction.seller_id == uid,
                    Transaction.buyer_id == uid
                )
            )
    elif user_id:
        query = query.filter(
            db.or_(
                Transaction.seller_id == user_id,
                Transaction.buyer_id == user_id
            )
        )

    query = query.order_by(Transaction.create_time.desc())
    total = query.count()
    transactions = query.offset((page - 1) * page_size).limit(page_size).all()

    return page_result([t.to_dict() for t in transactions], total, page, page_size)


@transaction_bp.route('/<int:trans_id>', methods=['GET'])
@login_required
def get_transaction(trans_id):
    """获取交易详情"""
    transaction = Transaction.query.get(trans_id)
    if not transaction:
        return error('交易记录不存在', 404)
    return success(transaction.to_dict())


@transaction_bp.route('', methods=['POST'])
@login_required
def create_transaction():
    """创建交易"""
    identity = get_jwt_identity()
    data = request.get_json()

    goods_id = data.get('goods_id')
    if not goods_id:
        return error('请选择商品')

    goods = Goods.query.get(goods_id)
    if not goods:
        return error('商品不存在')
    if goods.status != 1:
        return error('商品已下架或已售出')

    buyer_id = identity.get('id')
    if buyer_id == goods.user_id:
        return error('不能购买自己的商品')

    # 检查该商品是否已有活跃订单（待付款0或已付款1）
    active_order = Transaction.query.filter(
        Transaction.goods_id == goods_id,
        Transaction.status.in_([0, 1])
    ).first()
    if active_order:
        if active_order.buyer_id == buyer_id:
            return error('您已为该商品下过订单，请勿重复下单')
        else:
            return error('该商品已有进行中的交易，暂时无法购买')

    transaction = Transaction(
        goods_id=goods_id,
        seller_id=goods.user_id,
        buyer_id=buyer_id,
        transaction_price=data.get('transaction_price', goods.price),
        status=0,
        remarks=data.get('remarks', '')
    )
    db.session.add(transaction)
    db.session.commit()

    return success(transaction.to_dict(), '交易创建成功')


@transaction_bp.route('/<int:trans_id>/status', methods=['PUT'])
@login_required
def update_transaction_status(trans_id):
    """更新交易状态"""
    data = request.get_json()
    transaction = Transaction.query.get(trans_id)

    if not transaction:
        return error('交易记录不存在', 404)

    new_status = data.get('status')
    transaction.status = new_status

    # 如果交易完成，更新商品状态为已售
    if new_status == 2:
        goods = Goods.query.get(transaction.goods_id)
        if goods:
            goods.status = 2

    db.session.commit()
    return success(transaction.to_dict(), '交易状态更新成功')


@transaction_bp.route('/<int:trans_id>', methods=['PUT'])
@admin_required
def update_transaction(trans_id):
    """管理员编辑交易信息"""
    data = request.get_json()
    transaction = Transaction.query.get(trans_id)
    if not transaction:
        return error('交易记录不存在', 404)

    allowed = ['status', 'transaction_price', 'remarks']
    for k in allowed:
        if k in data:
            setattr(transaction, k, data[k])

    # 如果状态改为已完成，同步更新商品状态
    if data.get('status') == 2:
        goods = Goods.query.get(transaction.goods_id)
        if goods:
            goods.status = 2

    db.session.commit()
    return success(transaction.to_dict(), '交易信息更新成功')


@transaction_bp.route('/<int:trans_id>', methods=['DELETE'])
@admin_required
def delete_transaction(trans_id):
    """删除交易记录（管理员）"""
    transaction = Transaction.query.get(trans_id)
    if not transaction:
        return error('交易记录不存在', 404)
    db.session.delete(transaction)
    db.session.commit()
    return success(msg='删除成功')
