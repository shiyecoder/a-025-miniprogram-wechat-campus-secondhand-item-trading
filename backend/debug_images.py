import sys
sys.path.insert(0, '.')
from app import app
from models import db, Goods, User

with app.app_context():
    print("=== Goods ===")
    for g in Goods.query.limit(10).all():
        d = g.to_dict()
        print("id=%s db_images=%r dict_images=%r user_avatar=%r" % (g.id, g.images, d['images'], d.get('user_avatar')))

    print("\n=== Users ===")
    for u in User.query.limit(5).all():
        d = u.to_dict()
        print("id=%s db_avatar=%r dict_avatar=%r" % (u.id, u.avatar, d.get('avatar')))
