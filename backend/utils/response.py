# -*- coding: utf-8 -*-
"""
统一响应格式工具
封装API返回的标准JSON格式
"""


def success(data=None, msg='操作成功'):
    """成功响应"""
    return {
        'code': 200,
        'msg': msg,
        'data': data
    }


def error(msg='操作失败', code=400):
    """错误响应"""
    return {
        'code': code,
        'msg': msg,
        'data': None
    }, code if code >= 400 else 200


def page_result(items, total, page, page_size):
    """分页结果响应"""
    return {
        'code': 200,
        'msg': '查询成功',
        'data': {
            'list': items,
            'total': total,
            'page': page,
            'page_size': page_size,
            'total_pages': (total + page_size - 1) // page_size
        }
    }
