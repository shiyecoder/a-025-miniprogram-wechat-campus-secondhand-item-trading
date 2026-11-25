# -*- coding: utf-8 -*-
"""
文件上传路由
处理图片上传功能，文件保存到D盘项目同名目录
"""
import os
import uuid
from datetime import datetime
from flask import Blueprint, request, send_from_directory, current_app
from utils.auth import login_required
from utils.response import success, error

# 创建蓝图
upload_bp = Blueprint('upload', __name__, url_prefix='/api/upload')

# 上传文件保存路径
UPLOAD_BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'uploads')

# 允许的文件扩展名
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}


def allowed_file(filename):
    """检查文件扩展名是否允许"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def ensure_upload_dir():
    """确保上传目录存在"""
    if not os.path.exists(UPLOAD_BASE):
        os.makedirs(UPLOAD_BASE)


@upload_bp.route('', methods=['POST'])
@login_required
def upload_file():
    """上传文件接口"""
    if 'file' not in request.files:
        return error('请选择要上传的文件')

    file = request.files['file']
    if file.filename == '':
        return error('请选择要上传的文件')

    if not allowed_file(file.filename):
        return error('不支持的文件格式，仅支持: png, jpg, jpeg, gif, webp')

    ensure_upload_dir()

    # 按日期创建子目录
    date_dir = datetime.now().strftime('%Y%m%d')
    save_dir = os.path.join(UPLOAD_BASE, date_dir)
    if not os.path.exists(save_dir):
        os.makedirs(save_dir)

    # 生成唯一文件名
    ext = file.filename.rsplit('.', 1)[1].lower()
    filename = f"{uuid.uuid4().hex}.{ext}"
    filepath = os.path.join(save_dir, filename)

    # 保存文件
    file.save(filepath)

    # 返回相对路径（用于数据库存储，不含/uploads/前缀）
    relative_path = f"{date_dir}/{filename}"
    return success({'path': relative_path, 'url': f'/uploads/{date_dir}/{filename}'}, '上传成功')


@upload_bp.route('/multiple', methods=['POST'])
@login_required
def upload_multiple():
    """批量上传文件接口"""
    files = request.files.getlist('files')
    if not files:
        return error('请选择要上传的文件')

    ensure_upload_dir()
    date_dir = datetime.now().strftime('%Y%m%d')
    save_dir = os.path.join(UPLOAD_BASE, date_dir)
    if not os.path.exists(save_dir):
        os.makedirs(save_dir)

    urls = []
    for file in files:
        if file.filename and allowed_file(file.filename):
            ext = file.filename.rsplit('.', 1)[1].lower()
            filename = f"{uuid.uuid4().hex}.{ext}"
            filepath = os.path.join(save_dir, filename)
            file.save(filepath)
            urls.append(f"/uploads/{date_dir}/{filename}")

    paths = [u.replace('/uploads/', '') for u in urls]
    return success({'paths': paths, 'urls': urls}, f'成功上传{len(urls)}个文件')


# 静态文件访问（提供上传文件的访问路径）
@upload_bp.route('/file/<path:filename>', methods=['GET'])
def get_file(filename):
    """获取上传的文件"""
    return send_from_directory(UPLOAD_BASE, filename)
