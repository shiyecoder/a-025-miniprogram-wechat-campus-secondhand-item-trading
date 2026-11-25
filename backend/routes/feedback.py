# -*- coding: utf-8 -*-
"""
意见反馈管理路由
处理反馈的CRUD和回复功能
"""
from datetime import datetime
from flask import Blueprint, request
from flask_jwt_extended import get_jwt_identity
from models import db, Feedback
from utils.auth import admin_required, login_required
from utils.response import success, error, page_result

# 创建蓝图
feedback_bp = Blueprint('feedback', __name__, url_prefix='/api/feedbacks')


@feedback_bp.route('', methods=['GET'])
@login_required
def get_feedbacks():
    """获取反馈列表（分页）"""
    identity = get_jwt_identity()
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    status = request.args.get('status', type=int)
    keyword = request.args.get('keyword', '').strip()
    mine = request.args.get('mine', type=int)

    query = Feedback.query
    # 小程序端只看自己的反馈
    if mine:
        query = query.filter(Feedback.user_id == identity['id'])
    if status is not None:
        query = query.filter(Feedback.status == status)
    if keyword:
        query = query.filter(Feedback.content.like(f'%{keyword}%'))

    query = query.order_by(Feedback.create_time.desc())
    total = query.count()
    feedbacks = query.offset((page - 1) * page_size).limit(page_size).all()

    return page_result([f.to_dict() for f in feedbacks], total, page, page_size)


@feedback_bp.route('/<int:fb_id>', methods=['GET'])
@login_required
def get_feedback(fb_id):
    """获取反馈详情"""
    feedback = Feedback.query.get(fb_id)
    if not feedback:
        return error('反馈不存在', 404)
    return success(feedback.to_dict())


@feedback_bp.route('', methods=['POST'])
@login_required
def create_feedback():
    """提交反馈"""
    identity = get_jwt_identity()
    data = request.get_json()

    content = data.get('content', '').strip()
    if not content:
        return error('反馈内容不能为空')

    feedback = Feedback(
        user_id=identity['id'],
        content=content,
        images=data.get('images', ''),
        status=0
    )
    db.session.add(feedback)
    db.session.commit()
    return success(feedback.to_dict(), '反馈提交成功')


@feedback_bp.route('/<int:fb_id>/reply', methods=['PUT'])
@admin_required
def reply_feedback(fb_id):
    """回复反馈"""
    data = request.get_json()
    feedback = Feedback.query.get(fb_id)
    if not feedback:
        return error('反馈不存在', 404)

    reply = data.get('reply', '').strip()
    if not reply:
        return error('回复内容不能为空')

    feedback.reply = reply
    feedback.status = 1
    feedback.reply_time = datetime.now()
    db.session.commit()
    return success(feedback.to_dict(), '回复成功')


@feedback_bp.route('/<int:fb_id>', methods=['DELETE'])
@admin_required
def delete_feedback(fb_id):
    """删除反馈"""
    feedback = Feedback.query.get(fb_id)
    if not feedback:
        return error('反馈不存在', 404)
    db.session.delete(feedback)
    db.session.commit()
    return success(msg='删除成功')
