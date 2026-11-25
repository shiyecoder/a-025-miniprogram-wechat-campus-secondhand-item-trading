# -*- coding: utf-8 -*-
"""
数据库模型定义
定义所有数据表对应的SQLAlchemy模型
"""
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

# 创建数据库实例
db = SQLAlchemy()


class User(db.Model):
    """用户表模型 - 存储小程序端学生用户信息"""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='用户唯一标识')
    openid = db.Column(db.String(100), unique=True, nullable=True, comment='微信唯一标识')
    student_id = db.Column(db.String(20), nullable=True, comment='13位学号')
    real_name = db.Column(db.String(50), nullable=True, comment='真实姓名')
    nickname = db.Column(db.String(50), nullable=False, default='', comment='昵称')
    avatar = db.Column(db.String(255), nullable=True, comment='头像路径')
    phone = db.Column(db.String(20), nullable=True, comment='手机号码')
    password = db.Column(db.String(255), nullable=True, comment='加密密码')
    is_authenticated = db.Column(db.SmallInteger, nullable=False, default=0, comment='认证状态0未认证1待审核2已认证')
    balance = db.Column(db.Numeric(10, 2), nullable=False, default=0, comment='账户余额')
    pay_password = db.Column(db.String(255), nullable=True, comment='支付密码(加密)')
    status = db.Column(db.SmallInteger, nullable=False, default=1, comment='账号状态0禁用1正常')
    create_time = db.Column(db.DateTime, nullable=False, default=datetime.now, comment='创建时间')
    update_time = db.Column(db.DateTime, nullable=False, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    @staticmethod
    def _strip_uploads(p):
        return p.lstrip('/').replace('uploads/', '', 1) if p and p.startswith('/uploads/') else p

    def to_dict(self):
        """将模型转换为字典"""
        return {
            'id': self.id,
            'openid': self.openid,
            'student_id': self.student_id,
            'real_name': self.real_name,
            'nickname': self.nickname,
            'avatar': self._strip_uploads(self.avatar),
            'phone': self.phone,
            'balance': float(self.balance) if self.balance else 0,
            'has_pay_password': bool(self.pay_password),
            'is_authenticated': self.is_authenticated,
            'status': self.status,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
            'update_time': self.update_time.strftime('%Y-%m-%d %H:%M:%S') if self.update_time else None,
        }


class Admin(db.Model):
    """管理员表模型 - 存储后台管理员信息"""
    __tablename__ = 'admins'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='管理员ID')
    username = db.Column(db.String(50), unique=True, nullable=False, comment='管理员账号')
    password = db.Column(db.String(255), nullable=False, comment='加密密码')
    name = db.Column(db.String(50), nullable=False, comment='管理员姓名')
    avatar = db.Column(db.String(255), nullable=True, comment='头像路径')
    role_id = db.Column(db.Integer, db.ForeignKey('roles.id'), nullable=True, comment='角色ID')
    status = db.Column(db.SmallInteger, nullable=False, default=1, comment='账号状态0禁用1正常')
    create_time = db.Column(db.DateTime, nullable=False, default=datetime.now, comment='创建时间')
    last_login_time = db.Column(db.DateTime, nullable=True, comment='最后登录时间')

    # 关联角色
    role = db.relationship('Role', backref='admins', lazy=True)

    def to_dict(self):
        """将模型转换为字典"""
        return {
            'id': self.id,
            'username': self.username,
            'name': self.name,
            'avatar': self.avatar,
            'role_id': self.role_id,
            'role_name': self.role.name if self.role else None,
            'status': self.status,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
            'last_login_time': self.last_login_time.strftime('%Y-%m-%d %H:%M:%S') if self.last_login_time else None,
        }


class Role(db.Model):
    """角色表模型 - 存储角色信息"""
    __tablename__ = 'roles'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='角色ID')
    name = db.Column(db.String(50), nullable=False, comment='角色名称')
    description = db.Column(db.String(200), nullable=True, comment='角色描述')
    status = db.Column(db.SmallInteger, nullable=False, default=1, comment='状态0禁用1正常')
    create_time = db.Column(db.DateTime, nullable=False, default=datetime.now, comment='创建时间')

    def to_dict(self):
        """将模型转换为字典"""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'status': self.status,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
        }


class Menu(db.Model):
    """菜单表模型 - 存储后台菜单信息"""
    __tablename__ = 'menus'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='菜单ID')
    name = db.Column(db.String(50), nullable=False, comment='菜单名称')
    path = db.Column(db.String(200), nullable=True, comment='路由路径')
    component = db.Column(db.String(200), nullable=True, comment='组件路径')
    icon = db.Column(db.String(50), nullable=True, comment='菜单图标')
    parent_id = db.Column(db.Integer, nullable=False, default=0, comment='父菜单ID,0为顶级')
    sort_order = db.Column(db.Integer, nullable=False, default=0, comment='排序序号')
    is_hidden = db.Column(db.SmallInteger, nullable=False, default=0, comment='是否隐藏0否1是')
    create_time = db.Column(db.DateTime, nullable=False, default=datetime.now, comment='创建时间')

    def to_dict(self):
        """将模型转换为字典"""
        return {
            'id': self.id,
            'name': self.name,
            'path': self.path,
            'component': self.component,
            'icon': self.icon,
            'parent_id': self.parent_id,
            'sort_order': self.sort_order,
            'is_hidden': self.is_hidden,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
        }


class RoleMenu(db.Model):
    """角色菜单关联表 - 存储角色与菜单的对应关系"""
    __tablename__ = 'role_menus'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='主键')
    role_id = db.Column(db.Integer, db.ForeignKey('roles.id'), nullable=False, comment='角色ID')
    menu_id = db.Column(db.Integer, db.ForeignKey('menus.id'), nullable=False, comment='菜单ID')


class GoodsCategory(db.Model):
    """商品分类表模型 - 存储商品分类信息"""
    __tablename__ = 'goods_categories'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='分类ID')
    name = db.Column(db.String(50), nullable=False, comment='分类名称')
    parent_id = db.Column(db.Integer, nullable=False, default=0, comment='父分类ID')
    sort_order = db.Column(db.Integer, nullable=False, default=0, comment='排序序号')
    status = db.Column(db.SmallInteger, nullable=False, default=1, comment='状态0禁用1正常')
    create_time = db.Column(db.DateTime, nullable=False, default=datetime.now, comment='创建时间')

    def to_dict(self):
        """将模型转换为字典"""
        return {
            'id': self.id,
            'name': self.name,
            'parent_id': self.parent_id,
            'sort_order': self.sort_order,
            'status': self.status,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
        }


class Goods(db.Model):
    """商品表模型 - 存储商品详细信息"""
    __tablename__ = 'goods'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='商品ID')
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, comment='发布者用户ID')
    category_id = db.Column(db.Integer, db.ForeignKey('goods_categories.id'), nullable=False, comment='商品分类ID')
    title = db.Column(db.String(100), nullable=False, comment='商品标题')
    price = db.Column(db.Numeric(10, 2), nullable=False, comment='商品价格')
    original_price = db.Column(db.Numeric(10, 2), nullable=True, comment='原价')
    content = db.Column(db.Text, nullable=True, comment='商品详细描述')
    images = db.Column(db.String(1000), nullable=True, comment='商品图片路径,逗号分隔')
    trade_type = db.Column(db.String(20), nullable=False, default='当面交易', comment='交易方式')
    trade_location = db.Column(db.String(100), nullable=True, comment='交易地点')
    status = db.Column(db.SmallInteger, nullable=False, default=1, comment='状态0下架1上架2已售')
    view_count = db.Column(db.Integer, nullable=False, default=0, comment='浏览量')
    create_time = db.Column(db.DateTime, nullable=False, default=datetime.now, comment='发布时间')
    update_time = db.Column(db.DateTime, nullable=False, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    # 关联用户和分类
    user = db.relationship('User', backref='goods', lazy=True)
    category = db.relationship('GoodsCategory', backref='goods', lazy=True)

    @staticmethod
    def _clean_path(p):
        """Strip /uploads/ prefix if present"""
        return p.lstrip('/').replace('uploads/', '', 1) if p and p.startswith('/uploads/') else p

    def to_dict(self):
        """将模型转换为字典"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'category_id': self.category_id,
            'title': self.title,
            'price': float(self.price) if self.price else 0,
            'original_price': float(self.original_price) if self.original_price else None,
            'content': self.content,
            'images': ','.join(self._clean_path(p) for p in self.images.split(',') if p) if self.images else self.images,
            'trade_type': self.trade_type,
            'trade_location': self.trade_location,
            'status': self.status,
            'view_count': self.view_count,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
            'update_time': self.update_time.strftime('%Y-%m-%d %H:%M:%S') if self.update_time else None,
            'user_nickname': self.user.nickname if self.user else None,
            'user_avatar': self._clean_path(self.user.avatar) if self.user and self.user.avatar else None,
            'user_phone': self.user.phone if self.user else None,
            'category_name': self.category.name if self.category else None,
        }


class Favorite(db.Model):
    """商品收藏表模型 - 存储用户收藏的商品"""
    __tablename__ = 'favorites'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='主键')
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, comment='用户ID')
    goods_id = db.Column(db.Integer, db.ForeignKey('goods.id'), nullable=False, comment='商品ID')
    create_time = db.Column(db.DateTime, nullable=False, default=datetime.now, comment='收藏时间')

    # 关联
    user = db.relationship('User', backref='favorites', lazy=True)
    goods = db.relationship('Goods', backref='favorites', lazy=True)

    def to_dict(self):
        """将模型转换为字典"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'goods_id': self.goods_id,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
            'goods': self.goods.to_dict() if self.goods else None,
        }


class Transaction(db.Model):
    """交易记录表模型 - 存储商品交易信息"""
    __tablename__ = 'transactions'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='交易记录ID')
    goods_id = db.Column(db.Integer, db.ForeignKey('goods.id'), nullable=False, comment='商品ID')
    seller_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, comment='卖家用户ID')
    buyer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, comment='买家用户ID')
    transaction_price = db.Column(db.Numeric(10, 2), nullable=False, comment='交易价格')
    status = db.Column(db.SmallInteger, nullable=False, default=0, comment='状态0待付款1已付款待发货2已完成3已取消4卖家拒绝')
    pay_time = db.Column(db.DateTime, nullable=True, comment='付款时间')
    remarks = db.Column(db.String(200), nullable=True, comment='备注')
    create_time = db.Column(db.DateTime, nullable=False, default=datetime.now, comment='创建时间')
    update_time = db.Column(db.DateTime, nullable=False, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    # 关联
    goods = db.relationship('Goods', backref='transactions', lazy=True)
    seller = db.relationship('User', foreign_keys=[seller_id], backref='sell_transactions', lazy=True)
    buyer = db.relationship('User', foreign_keys=[buyer_id], backref='buy_transactions', lazy=True)

    def to_dict(self):
        """将模型转换为字典"""
        return {
            'id': self.id,
            'goods_id': self.goods_id,
            'seller_id': self.seller_id,
            'buyer_id': self.buyer_id,
            'transaction_price': float(self.transaction_price) if self.transaction_price else 0,
            'status': self.status,
            'remarks': self.remarks,
            'pay_time': self.pay_time.strftime('%Y-%m-%d %H:%M:%S') if self.pay_time else None,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
            'update_time': self.update_time.strftime('%Y-%m-%d %H:%M:%S') if self.update_time else None,
            'goods_title': self.goods.title if self.goods else None,
            'goods_images': self.goods.images if self.goods else None,
            'goods_price': float(self.goods.price) if self.goods else 0,
            'seller_nickname': self.seller.nickname if self.seller else None,
            'buyer_nickname': self.buyer.nickname if self.buyer else None,
        }


class Review(db.Model):
    """评价表模型 - 存储交易评价信息"""
    __tablename__ = 'reviews'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='评价ID')
    transaction_id = db.Column(db.Integer, db.ForeignKey('transactions.id'), nullable=False, comment='交易记录ID')
    buyer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, comment='买家用户ID')
    seller_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, comment='卖家用户ID')
    reviewer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True, comment='评价人用户ID')
    rating = db.Column(db.SmallInteger, nullable=False, comment='评分1-5')
    content = db.Column(db.String(500), nullable=True, comment='评价内容')
    create_time = db.Column(db.DateTime, nullable=False, default=datetime.now, comment='评价时间')

    # 关联
    transaction = db.relationship('Transaction', backref='reviews', lazy=True)
    buyer = db.relationship('User', foreign_keys=[buyer_id], backref='buyer_reviews', lazy=True)
    seller = db.relationship('User', foreign_keys=[seller_id], backref='seller_reviews', lazy=True)
    reviewer = db.relationship('User', foreign_keys=[reviewer_id], lazy=True)

    def to_dict(self):
        """将模型转换为字典"""
        # 评价方向：buyer_to_seller 或 seller_to_buyer
        direction = 'buyer_to_seller'
        if self.reviewer_id and self.reviewer_id == self.seller_id:
            direction = 'seller_to_buyer'
        return {
            'id': self.id,
            'transaction_id': self.transaction_id,
            'buyer_id': self.buyer_id,
            'seller_id': self.seller_id,
            'reviewer_id': self.reviewer_id,
            'direction': direction,
            'rating': self.rating,
            'content': self.content,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
            'buyer_nickname': self.buyer.nickname if self.buyer else None,
            'seller_nickname': self.seller.nickname if self.seller else None,
            'reviewer_nickname': self.reviewer.nickname if self.reviewer else None,
            'goods_title': self.transaction.goods.title if self.transaction and self.transaction.goods else None,
        }


class Announcement(db.Model):
    """公告表模型 - 存储平台公告信息"""
    __tablename__ = 'announcements'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='主键')
    title = db.Column(db.String(100), nullable=False, comment='公告标题')
    content = db.Column(db.Text, nullable=False, comment='公告内容')
    admin_id = db.Column(db.Integer, db.ForeignKey('admins.id'), nullable=False, comment='发布管理员ID')
    status = db.Column(db.SmallInteger, nullable=False, default=1, comment='状态0禁用1正常')
    create_time = db.Column(db.DateTime, nullable=False, default=datetime.now, comment='创建时间')
    update_time = db.Column(db.DateTime, nullable=False, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    # 关联管理员
    admin = db.relationship('Admin', backref='announcements', lazy=True)

    def to_dict(self):
        """将模型转换为字典"""
        return {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'admin_id': self.admin_id,
            'admin_name': self.admin.name if self.admin else None,
            'status': self.status,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
            'update_time': self.update_time.strftime('%Y-%m-%d %H:%M:%S') if self.update_time else None,
        }


class Feedback(db.Model):
    """意见反馈表模型 - 存储用户反馈信息"""
    __tablename__ = 'feedbacks'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='主键')
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, comment='用户ID')
    content = db.Column(db.Text, nullable=False, comment='反馈内容')
    images = db.Column(db.String(1000), nullable=True, comment='图片路径')
    reply = db.Column(db.Text, nullable=True, comment='回复内容')
    status = db.Column(db.SmallInteger, nullable=False, default=0, comment='状态0未回复1已回复')
    create_time = db.Column(db.DateTime, nullable=False, default=datetime.now, comment='创建时间')
    reply_time = db.Column(db.DateTime, nullable=True, comment='回复时间')

    # 关联用户
    user = db.relationship('User', backref='feedbacks', lazy=True)

    def to_dict(self):
        """将模型转换为字典"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'user_nickname': self.user.nickname if self.user else None,
            'content': self.content,
            'images': self.images,
            'reply': self.reply,
            'status': self.status,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
            'reply_time': self.reply_time.strftime('%Y-%m-%d %H:%M:%S') if self.reply_time else None,
        }


class Address(db.Model):
    """收货地址表模型 - 存储用户收货地址"""
    __tablename__ = 'addresses'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='主键')
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, comment='用户ID')
    name = db.Column(db.String(50), nullable=False, comment='收货人姓名')
    phone = db.Column(db.String(20), nullable=False, comment='联系电话')
    address = db.Column(db.String(200), nullable=False, comment='详细地址')
    is_default = db.Column(db.SmallInteger, nullable=False, default=0, comment='是否默认0否1是')
    create_time = db.Column(db.DateTime, nullable=False, default=datetime.now, comment='创建时间')

    # 关联用户
    user = db.relationship('User', backref='addresses', lazy=True)

    def to_dict(self):
        """将模型转换为字典"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'name': self.name,
            'phone': self.phone,
            'address': self.address,
            'is_default': self.is_default,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
        }


class BalanceLog(db.Model):
    """余额流水表 - 记录每笔余额变动"""
    __tablename__ = 'balance_logs'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='主键')
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, comment='用户ID')
    type = db.Column(db.SmallInteger, nullable=False, comment='类型1充值2消费3退款4卖出收入')
    amount = db.Column(db.Numeric(10, 2), nullable=False, comment='变动金额(正数)')
    direction = db.Column(db.SmallInteger, nullable=False, comment='方向1收入2支出')
    balance_after = db.Column(db.Numeric(10, 2), nullable=False, comment='变动后余额')
    related_transaction_id = db.Column(db.Integer, nullable=True, comment='关联交易ID')
    description = db.Column(db.String(200), nullable=False, default='', comment='描述')
    create_time = db.Column(db.DateTime, nullable=False, default=datetime.now, comment='创建时间')

    user = db.relationship('User', backref='balance_logs', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'type': self.type,
            'amount': float(self.amount),
            'direction': self.direction,
            'balance_after': float(self.balance_after),
            'related_transaction_id': self.related_transaction_id,
            'description': self.description,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
        }
