from app import app
from models import db, Goods

with app.app_context():
    goods_list = Goods.query.limit(5).all()
    for g in goods_list:
        d = g.to_dict()
        print(f"id={d['id']} images={repr(d['images'])} avatar={repr(d['user_avatar'])}")
