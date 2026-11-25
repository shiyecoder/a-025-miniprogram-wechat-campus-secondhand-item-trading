# -*- coding: utf-8 -*-
"""
钱包与支付路由
处理余额充值、支付密码、支付扣款、退款等
"""
from datetime import datetime
from decimal import Decimal
from flask import Blueprint, request
from flask_jwt_extended import get_jwt_identity
from models import db, User, Transaction, Goods, BalanceLog
from utils.auth import user_required, hash_password, verify_password
from utils.response import success, error

wallet_bp = Blueprint('wallet', __name__, url_prefix='/api/wx/wallet')


@wallet_bp.route('/balance', methods=['GET'])
@user_required
def get_balance():
    """获取当前余额"""
    identity = get_jwt_identity()
    user = User.query.get(identity['id'])
    if not user:
        return error('用户不存在', 404)
    return success({
        'balance': float(user.balance) if user.balance else 0,
        'has_pay_password': bool(user.pay_password),
    })


@wallet_bp.route('/pay_password', methods=['POST'])
@user_required
def set_pay_password():
    """设置/修改支付密码"""
    identity = get_jwt_identity()
    data = request.get_json()
    user = User.query.get(identity['id'])

    pay_password = data.get('pay_password', '').strip()
    old_pay_password = data.get('old_pay_password', '').strip()

    if not pay_password:
        return error('请输入支付密码')
    if len(pay_password) != 6 or not pay_password.isdigit():
        return error('支付密码必须为6位数字')

    # 如果已有支付密码，需验证旧密码
    if user.pay_password:
        if not old_pay_password:
            return error('请输入原支付密码')
        if not verify_password(old_pay_password, user.pay_password):
            return error('原支付密码错误')

    user.pay_password = hash_password(pay_password)
    db.session.commit()
    return success(msg='支付密码设置成功')


@wallet_bp.route('/verify_pay_password', methods=['POST'])
@user_required
def verify_pay_pwd():
    """验证支付密码"""
    identity = get_jwt_identity()
    data = request.get_json()
    user = User.query.get(identity['id'])

    if not user.pay_password:
        return error('请先设置支付密码')

    pay_password = data.get('pay_password', '').strip()
    if not pay_password:
        return error('请输入支付密码')

    if not verify_password(pay_password, user.pay_password):
        return error('支付密码错误')

    return success(msg='验证成功')


@wallet_bp.route('/recharge', methods=['POST'])
@user_required
def recharge():
    """余额充值（模拟）"""
    identity = get_jwt_identity()
    data = request.get_json()
    user = User.query.get(identity['id'])

    if not user.pay_password:
        return error('请先设置支付密码')

    pay_password = data.get('pay_password', '').strip()
    if not pay_password:
        return error('请输入支付密码')
    if not verify_password(pay_password, user.pay_password):
        return error('支付密码错误')

    amount = data.get('amount')
    try:
        amount = Decimal(str(amount))
        if amount <= 0 or amount > 10000:
            return error('充值金额需在0.01~10000之间')
    except (TypeError, ValueError, ArithmeticError):
        return error('金额格式错误')

    # 充值
    user.balance = (user.balance or Decimal('0')) + amount

    # 记录流水
    log = BalanceLog(
        user_id=user.id,
        type=1,  # 充值
        amount=amount,
        direction=1,  # 收入
        balance_after=user.balance,
        description=f'余额充值 +{amount}元'
    )
    db.session.add(log)
    db.session.commit()

    return success({
        'balance': float(user.balance),
    }, '充值成功')


@wallet_bp.route('/logs', methods=['GET'])
@user_required
def get_balance_logs():
    """获取余额流水"""
    identity = get_jwt_identity()
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 20, type=int)

    query = BalanceLog.query.filter_by(user_id=identity['id']).order_by(BalanceLog.create_time.desc())
    total = query.count()
    logs = query.offset((page - 1) * page_size).limit(page_size).all()

    return success({
        'list': [l.to_dict() for l in logs],
        'total': total,
    })


@wallet_bp.route('/pay', methods=['POST'])
@user_required
def pay_order():
    """支付订单 - 从余额扣款"""
    identity = get_jwt_identity()
    data = request.get_json()
    user = User.query.get(identity['id'])

    if not user.pay_password:
        return error('请先设置支付密码')

    pay_password = data.get('pay_password', '').strip()
    if not pay_password:
        return error('请输入支付密码')
    if not verify_password(pay_password, user.pay_password):
        return error('支付密码错误')

    transaction_id = data.get('transaction_id')
    if not transaction_id:
        return error('缺少订单ID')

    transaction = Transaction.query.get(transaction_id)
    if not transaction:
        return error('订单不存在')
    if transaction.buyer_id != user.id:
        return error('无权操作')
    if transaction.status != 0:
        return error('订单状态不允许支付')

    price = Decimal(str(transaction.transaction_price))
    balance = user.balance or Decimal('0')

    if balance < price:
        return error('余额不足，请先充值')

    # 扣款
    user.balance = balance - price
    transaction.status = 1  # 已付款待发货
    transaction.pay_time = datetime.now()

    # 记录买家支出流水
    log = BalanceLog(
        user_id=user.id,
        type=2,  # 消费
        amount=price,
        direction=2,  # 支出
        balance_after=user.balance,
        related_transaction_id=transaction.id,
        description=f'购买商品: {transaction.goods.title if transaction.goods else ""}'
    )
    db.session.add(log)
    db.session.commit()

    return success({
        'balance': float(user.balance),
        'transaction': transaction.to_dict(),
    }, '支付成功')


@wallet_bp.route('/confirm/<int:trans_id>', methods=['PUT'])
@user_required
def confirm_receive(trans_id):
    """确认收货 - 钱转入卖家账户"""
    identity = get_jwt_identity()
    transaction = Transaction.query.get(trans_id)

    if not transaction:
        return error('订单不存在')
    if transaction.buyer_id != identity['id']:
        return error('无权操作')
    if transaction.status != 1:
        return error('订单状态不允许确认收货')

    price = Decimal(str(transaction.transaction_price))
    seller = User.query.get(transaction.seller_id)

    # 卖家收款
    seller.balance = (seller.balance or Decimal('0')) + price
    transaction.status = 2  # 已完成

    # 更新商品状态为已售
    goods = Goods.query.get(transaction.goods_id)
    if goods:
        goods.status = 2

    # 卖家流水
    log = BalanceLog(
        user_id=seller.id,
        type=4,  # 卖出收入
        amount=price,
        direction=1,  # 收入
        balance_after=seller.balance,
        related_transaction_id=transaction.id,
        description=f'卖出商品: {goods.title if goods else ""}'
    )
    db.session.add(log)
    db.session.commit()

    return success(transaction.to_dict(), '确认收货成功，货款已到卖家账户')


@wallet_bp.route('/cancel/<int:trans_id>', methods=['PUT'])
@user_required
def cancel_order(trans_id):
    """取消订单 - 如已付款则退款"""
    identity = get_jwt_identity()
    transaction = Transaction.query.get(trans_id)

    if not transaction:
        return error('订单不存在')

    user_id = identity['id']
    # 买家或卖家都可以取消
    if transaction.buyer_id != user_id and transaction.seller_id != user_id:
        return error('无权操作')

    if transaction.status >= 2:
        return error('订单已完成或已取消，无法操作')

    # 如已付款，退款给买家
    refunded = transaction.status == 1
    if refunded:
        buyer = User.query.get(transaction.buyer_id)
        price = Decimal(str(transaction.transaction_price))
        buyer.balance = (buyer.balance or Decimal('0')) + price

        log = BalanceLog(
            user_id=buyer.id,
            type=3,  # 退款
            amount=price,
            direction=1,  # 收入
            balance_after=buyer.balance,
            related_transaction_id=transaction.id,
            description=f'订单取消退款: {transaction.goods.title if transaction.goods else ""}'
        )
        db.session.add(log)

    transaction.status = 3  # 已取消

    # 恢复商品状态为上架
    goods = Goods.query.get(transaction.goods_id)
    if goods and goods.status == 2:
        goods.status = 1

    db.session.commit()
    return success(transaction.to_dict(), '订单已取消' + ('，已退款到余额' if refunded else ''))


@wallet_bp.route('/reject/<int:trans_id>', methods=['PUT'])
@user_required
def reject_order(trans_id):
    """卖家拒绝订单 - 退款给买家"""
    identity = get_jwt_identity()
    transaction = Transaction.query.get(trans_id)

    if not transaction:
        return error('订单不存在')
    if transaction.seller_id != identity['id']:
        return error('只有卖家可以拒绝订单')
    if transaction.status not in (0, 1):
        return error('订单状态不允许拒绝')

    # 如已付款，退款给买家
    refunded = transaction.status == 1
    if refunded:
        buyer = User.query.get(transaction.buyer_id)
        price = Decimal(str(transaction.transaction_price))
        buyer.balance = (buyer.balance or Decimal('0')) + price

        log = BalanceLog(
            user_id=buyer.id,
            type=3,  # 退款
            amount=price,
            direction=1,  # 收入
            balance_after=buyer.balance,
            related_transaction_id=transaction.id,
            description=f'卖家拒绝退款: {transaction.goods.title if transaction.goods else ""}'
        )
        db.session.add(log)

    transaction.status = 4  # 卖家拒绝

    db.session.commit()
    return success(transaction.to_dict(), '已拒绝订单' + ('，已退款到买家余额' if refunded else ''))
