# -*- coding: utf-8 -*-
"""
评价管理路由
处理评价的CRUD操作
"""
from flask import Blueprint, request
from flask_jwt_extended import get_jwt_identity
from models import db, Review, Transaction
from utils.auth import admin_required, login_required
from utils.response import success, error, page_result

# 创建蓝图
review_bp = Blueprint('review', __name__, url_prefix='/api/reviews')


@review_bp.route('', methods=['GET'])
def get_reviews():
    """获取评价列表（分页、筛选）"""
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    seller_id = request.args.get('seller_id', type=int)
    keyword = request.args.get('keyword', '').strip()

    query = Review.query
    if seller_id:
        query = query.filter(Review.seller_id == seller_id)
    if keyword:
        query = query.filter(Review.content.like(f'%{keyword}%'))

    query = query.order_by(Review.create_time.desc())
    total = query.count()
    reviews = query.offset((page - 1) * page_size).limit(page_size).all()

    return page_result([r.to_dict() for r in reviews], total, page, page_size)


@review_bp.route('', methods=['POST'])
@login_required
def create_review():
    """创建评价（买家或卖家均可）"""
    identity = get_jwt_identity()
    data = request.get_json()
    user_id = identity['id']

    transaction_id = data.get('transaction_id')
    if not transaction_id:
        return error('请选择交易记录')

    transaction = Transaction.query.get(transaction_id)
    if not transaction:
        return error('交易记录不存在')
    if transaction.status != 2:
        return error('交易未完成，无法评价')

    # 当前用户必须是买家或卖家
    if user_id != transaction.buyer_id and user_id != transaction.seller_id:
        return error('无权评价此交易', 403)

    # 检查是否已评价
    existing = Review.query.filter_by(transaction_id=transaction_id, reviewer_id=user_id).first()
    if existing:
        return error('您已评价过此订单')

    rating = data.get('rating', 5)
    try:
        rating = int(rating)
    except (TypeError, ValueError):
        rating = 5
    rating = max(1, min(5, rating))

    review = Review(
        transaction_id=transaction_id,
        buyer_id=transaction.buyer_id,
        seller_id=transaction.seller_id,
        reviewer_id=user_id,
        rating=rating,
        content=data.get('content', '')
    )
    db.session.add(review)
    db.session.commit()

    return success(review.to_dict(), '评价成功')


@review_bp.route('/transaction/<int:trans_id>', methods=['GET'])
@login_required
def get_transaction_reviews(trans_id):
    """获取某笔交易的评价情况（买卖双方各最多一条）"""
    identity = get_jwt_identity()
    user_id = identity['id']
    reviews = Review.query.filter_by(transaction_id=trans_id).all()
    return success({
        'list': [r.to_dict() for r in reviews],
        'my_review': next((r.to_dict() for r in reviews if r.reviewer_id == user_id), None),
    })


@review_bp.route('/<int:review_id>', methods=['GET'])
def get_review(review_id):
    """获取评价详情"""
    review = Review.query.get(review_id)
    if not review:
        return error('评价不存在', 404)
    return success(review.to_dict())


@review_bp.route('/<int:review_id>', methods=['PUT'])
@admin_required
def update_review(review_id):
    """管理员编辑评价"""
    data = request.get_json()
    review = Review.query.get(review_id)
    if not review:
        return error('评价不存在', 404)

    allowed = ['rating', 'content']
    for k in allowed:
        if k in data:
            setattr(review, k, data[k])
    db.session.commit()
    return success(review.to_dict(), '评价更新成功')


@review_bp.route('/<int:review_id>', methods=['DELETE'])
@admin_required
def delete_review(review_id):
    """删除评价（管理员）"""
    review = Review.query.get(review_id)
    if not review:
        return error('评价不存在', 404)
    db.session.delete(review)
    db.session.commit()
    return success(msg='删除成功')
