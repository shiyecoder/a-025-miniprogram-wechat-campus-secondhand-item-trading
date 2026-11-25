# -*- coding: utf-8 -*-
"""
系统配置文件
包含数据库连接、JWT密钥、文件上传路径等配置
"""
import os

class Config:
    """基础配置类"""
    # 数据库配置
    SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:123456@localhost:3306/campus_trade?charset=utf8mb4'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False

    # JWT配置
    JWT_SECRET_KEY = 'REPLACED_SENSITIVE_PLACEHOLDER'
    JWT_ACCESS_TOKEN_EXPIRES = 86400  # Token有效期24小时（秒）

    # 文件上传配置
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 最大上传16MB
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

    # 服务端口
    PORT = 8084

    # 分页默认配置
    DEFAULT_PAGE_SIZE = 10
