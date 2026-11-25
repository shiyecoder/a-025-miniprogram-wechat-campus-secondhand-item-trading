# -*- coding: utf-8 -*-
"""
公告管理路由
处理公告的CRUD操作
"""
from flask import Blueprint, request
from flask_jwt_extended import get_jwt_identity
from models import db, Announcement
from utils.auth import admin_required
from utils.response import success, error, page_result

# 创建蓝图
announcement_bp = Blueprint('announcement', __name__, url_prefix='/api/announcements')


@announcement_bp.route('', methods=['GET'])
def get_announcements():
    """获取公告列表（分页）"""
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    keyword = request.args.get('keyword', '').strip()
    status = request.args.get('status', type=int)

    query = Announcement.query
    if keyword:
        query = query.filter(
            db.or_(
                Announcement.title.like(f'%{keyword}%'),
                Announcement.content.like(f'%{keyword}%')
            )
        )
    if status is not None:
        query = query.filter(Announcement.status == status)

    query = query.order_by(Announcement.create_time.desc())
    total = query.count()
    announcements = query.offset((page - 1) * page_size).limit(page_size).all()

    return page_result([a.to_dict() for a in announcements], total, page, page_size)


@announcement_bp.route('/<int:ann_id>', methods=['GET'])
def get_announcement(ann_id):
    """获取公告详情"""
    announcement = Announcement.query.get(ann_id)
    if not announcement:
        return error('公告不存在', 404)
    return success(announcement.to_dict())


@announcement_bp.route('', methods=['POST'])
@admin_required
def create_announcement():
    """发布公告"""
    identity = get_jwt_identity()
    data = request.get_json()

    title = data.get('title', '').strip()
    content = data.get('content', '').strip()
    if not title:
        return error('公告标题不能为空')
    if not content:
        return error('公告内容不能为空')

    announcement = Announcement(
        title=title,
        content=content,
        admin_id=identity['id'],
        status=data.get('status', 1)
    )
    db.session.add(announcement)
    db.session.commit()
    return success(announcement.to_dict(), '公告发布成功')


@announcement_bp.route('/<int:ann_id>', methods=['PUT'])
@admin_required
def update_announcement(ann_id):
    """编辑公告"""
    data = request.get_json()
    announcement = Announcement.query.get(ann_id)
    if not announcement:
        return error('公告不存在', 404)

    if data.get('title'):
        announcement.title = data['title'].strip()
    if data.get('content'):
        announcement.content = data['content'].strip()
    if data.get('status') is not None:
        announcement.status = data['status']

    db.session.commit()
    return success(announcement.to_dict(), '公告更新成功')


@announcement_bp.route('/<int:ann_id>', methods=['DELETE'])
@admin_required
def delete_announcement(ann_id):
    """删除公告"""
    announcement = Announcement.query.get(ann_id)
    if not announcement:
        return error('公告不存在', 404)
    db.session.delete(announcement)
    db.session.commit()
    return success(msg='删除成功')
