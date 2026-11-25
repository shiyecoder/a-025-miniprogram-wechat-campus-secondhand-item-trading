# -*- coding: utf-8 -*-
"""
Flask应用主入口
初始化Flask应用、注册蓝图、配置CORS跨域等
"""
import os
from datetime import timedelta
from flask import Flask, send_from_directory
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from models import db
from config import Config

def create_app():
    """创建并配置Flask应用"""
    app = Flask(__name__)

    # 加载配置
    app.config['SQLALCHEMY_DATABASE_URI'] = Config.SQLALCHEMY_DATABASE_URI
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = Config.SQLALCHEMY_TRACK_MODIFICATIONS
    app.config['JWT_SECRET_KEY'] = Config.JWT_SECRET_KEY
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(seconds=Config.JWT_ACCESS_TOKEN_EXPIRES)
    app.config['MAX_CONTENT_LENGTH'] = Config.MAX_CONTENT_LENGTH

    # 初始化数据库
    db.init_app(app)

    # 初始化JWT
    JWTManager(app)

    # 配置CORS跨域（允许所有来源访问）
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    # 注册所有路由蓝图
    from routes.auth import auth_bp
    from routes.user import user_bp
    from routes.goods import goods_bp
    from routes.category import category_bp
    from routes.transaction import transaction_bp
    from routes.review import review_bp
    from routes.menu import menu_bp
    from routes.role import role_bp
    from routes.announcement import announcement_bp
    from routes.feedback import feedback_bp
    from routes.favorite_address import favorite_bp, address_bp
    from routes.upload import upload_bp
    from routes.stats import stats_bp
    from routes.wx_user import wx_user_bp
    from routes.admin_manage import admin_manage_bp
    from routes.wallet import wallet_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(goods_bp)
    app.register_blueprint(category_bp)
    app.register_blueprint(transaction_bp)
    app.register_blueprint(review_bp)
    app.register_blueprint(menu_bp)
    app.register_blueprint(role_bp)
    app.register_blueprint(announcement_bp)
    app.register_blueprint(feedback_bp)
    app.register_blueprint(favorite_bp)
    app.register_blueprint(address_bp)
    app.register_blueprint(upload_bp)
    app.register_blueprint(stats_bp)
    app.register_blueprint(wx_user_bp)
    app.register_blueprint(admin_manage_bp)
    app.register_blueprint(wallet_bp)

    # 配置上传文件的静态访问
    upload_base = Config.UPLOAD_FOLDER
    if not os.path.exists(upload_base):
        os.makedirs(upload_base)

    @app.route('/uploads/<path:filename>')
    def uploaded_file(filename):
        """提供上传文件的访问路径"""
        return send_from_directory(upload_base, filename)

    return app


# 创建应用实例
app = create_app()

if __name__ == '__main__':
    # 启动Flask服务，端口8084
    app.run(host='0.0.0.0', port=Config.PORT, debug=True)
