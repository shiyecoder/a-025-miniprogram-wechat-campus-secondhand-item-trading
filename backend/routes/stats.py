# -*- coding: utf-8 -*-
"""
数据统计路由
为后台仪表盘提供各类统计数据接口
"""
from datetime import datetime, timedelta
from flask import Blueprint
from sqlalchemy import func, cast, Date
from models import db, User, Goods, Transaction, GoodsCategory
from utils.auth import admin_required
from utils.response import success

# 创建蓝图
stats_bp = Blueprint('stats', __name__, url_prefix='/api/stats')


@stats_bp.route('/overview', methods=['GET'])
@admin_required
def get_overview():
    """获取总览数据（卡片数据）"""
    today = datetime.now().date()

    # 总计数据
    total_users = User.query.count()
    total_goods = Goods.query.count()
    total_transactions = Transaction.query.count()

    # 今日新增
    today_users = User.query.filter(cast(User.create_time, Date) == today).count()
    today_goods = Goods.query.filter(cast(Goods.create_time, Date) == today).count()
    today_transactions = Transaction.query.filter(cast(Transaction.create_time, Date) == today).count()

    # 交易总金额（已完成的交易）
    total_amount = db.session.query(func.sum(Transaction.transaction_price)).filter(
        Transaction.status == 2
    ).scalar() or 0

    return success({
        'user_count': total_users,
        'goods_count': total_goods,
        'transaction_count': total_transactions,
        'total_amount': float(total_amount),
        'today_users': today_users,
        'today_goods': today_goods,
        'today_transactions': today_transactions,
    })


@stats_bp.route('/user_trend', methods=['GET'])
@admin_required
def get_user_trend():
    """用户注册趋势（最近30天）"""
    days = 30
    result = []
    for i in range(days - 1, -1, -1):
        date = datetime.now().date() - timedelta(days=i)
        count = User.query.filter(cast(User.create_time, Date) == date).count()
        result.append({
            'date': date.strftime('%m-%d'),
            'count': count
        })
    return success(result)


@stats_bp.route('/goods_trend', methods=['GET'])
@admin_required
def get_goods_trend():
    """商品发布趋势（最近30天）"""
    days = 30
    result = []
    for i in range(days - 1, -1, -1):
        date = datetime.now().date() - timedelta(days=i)
        count = Goods.query.filter(cast(Goods.create_time, Date) == date).count()
        result.append({
            'date': date.strftime('%m-%d'),
            'count': count
        })
    return success(result)


@stats_bp.route('/transaction_trend', methods=['GET'])
@admin_required
def get_transaction_trend():
    """交易量趋势（最近30天）"""
    days = 30
    result = []
    for i in range(days - 1, -1, -1):
        date = datetime.now().date() - timedelta(days=i)
        count = Transaction.query.filter(cast(Transaction.create_time, Date) == date).count()
        result.append({
            'date': date.strftime('%m-%d'),
            'count': count
        })
    return success(result)


@stats_bp.route('/category_stats', methods=['GET'])
@admin_required
def get_category_stats():
    """商品分类占比统计"""
    result = db.session.query(
        GoodsCategory.name,
        func.count(Goods.id).label('count')
    ).join(Goods, Goods.category_id == GoodsCategory.id).group_by(
        GoodsCategory.name
    ).all()

    return success([{'name': r[0], 'value': r[1]} for r in result])


@stats_bp.route('/active_users', methods=['GET'])
@admin_required
def get_active_users():
    """活跃用户排行（按发布商品数量排序前10）"""
    result = db.session.query(
        User.id, User.nickname, User.student_id,
        func.count(Goods.id).label('goods_count')
    ).join(Goods, Goods.user_id == User.id).group_by(
        User.id, User.nickname, User.student_id
    ).order_by(func.count(Goods.id).desc()).limit(10).all()

    return success([{
        'id': r[0],
        'nickname': r[1],
        'student_id': r[2],
        'goods_count': r[3]
    } for r in result])


@stats_bp.route('/amount_trend', methods=['GET'])
@admin_required
def get_amount_trend():
    """交易金额趋势（最近30天）"""
    days = 30
    result = []
    for i in range(days - 1, -1, -1):
        date = datetime.now().date() - timedelta(days=i)
        amount = db.session.query(func.sum(Transaction.transaction_price)).filter(
            cast(Transaction.create_time, Date) == date,
            Transaction.status == 2
        ).scalar() or 0
        result.append({
            'date': date.strftime('%m-%d'),
            'amount': float(amount)
        })
    return success(result)


@stats_bp.route('/auth_stats', methods=['GET'])
@admin_required
def get_auth_stats():
    """用户认证状态分布"""
    authenticated = User.query.filter_by(is_authenticated=2).count()
    pending = User.query.filter_by(is_authenticated=1).count()
    unauthenticated = User.query.filter_by(is_authenticated=0).count()
    return success([
        {'name': '已认证', 'value': authenticated},
        {'name': '待审核', 'value': pending},
        {'name': '未认证', 'value': unauthenticated}
    ])
