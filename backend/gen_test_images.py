"""
Generate placeholder product images and update DB with image paths.
Creates colored placeholder images for all goods and sample avatars for users.
"""
import os
import sys
import struct
import zlib
import hashlib
from datetime import datetime

sys.path.insert(0, '.')
from app import app
from models import db, Goods, User

UPLOAD_BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'uploads')

# Colors for product images (RGB)
PRODUCT_COLORS = [
    (74, 144, 255),    # Blue
    (255, 149, 0),     # Orange
    (52, 199, 89),     # Green
    (255, 59, 48),     # Red
    (175, 82, 222),    # Purple
    (255, 204, 0),     # Yellow
    (0, 199, 190),     # Teal
    (255, 105, 180),   # Pink
    (88, 86, 214),     # Indigo
    (100, 210, 255),   # Light Blue
]

AVATAR_COLORS = [
    (74, 144, 255),
    (52, 199, 89),
    (255, 149, 0),
    (175, 82, 222),
    (255, 59, 48),
]


def create_png(width, height, r, g, b, text=""):
    """Create a minimal PNG image with solid color using pure Python."""
    def make_chunk(chunk_type, data):
        chunk = chunk_type + data
        return struct.pack('>I', len(data)) + chunk + struct.pack('>I', zlib.crc32(chunk) & 0xffffffff)

    # IHDR
    ihdr_data = struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0)  # 8bit RGB
    ihdr = make_chunk(b'IHDR', ihdr_data)

    # IDAT - raw image data
    raw_data = b''
    for y in range(height):
        raw_data += b'\x00'  # filter byte
        for x in range(width):
            # Add slight gradient for visual interest
            factor = 1.0 - (y / height) * 0.15
            pr = max(0, min(255, int(r * factor)))
            pg = max(0, min(255, int(g * factor)))
            pb = max(0, min(255, int(b * factor)))
            raw_data += bytes([pr, pg, pb])

    compressed = zlib.compress(raw_data)
    idat = make_chunk(b'IDAT', compressed)

    # IEND
    iend = make_chunk(b'IEND', b'')

    # PNG signature + chunks
    return b'\x89PNG\r\n\x1a\n' + ihdr + idat + iend


def generate_images():
    date_dir = datetime.now().strftime('%Y%m%d')
    save_dir = os.path.join(UPLOAD_BASE, date_dir)
    os.makedirs(save_dir, exist_ok=True)

    # Generate product images (2 per goods for variety)
    product_images = {}
    for i in range(20):  # enough for all goods
        color = PRODUCT_COLORS[i % len(PRODUCT_COLORS)]
        paths = []
        for j in range(2):  # 2 images per goods
            filename = f"product_{i+1}_{j+1}.png"
            filepath = os.path.join(save_dir, filename)
            # Slightly vary the second image
            c = color if j == 0 else tuple(min(255, v + 30) for v in color)
            img_data = create_png(200, 200, c[0], c[1], c[2])
            with open(filepath, 'wb') as f:
                f.write(img_data)
            paths.append(f"{date_dir}/{filename}")
        product_images[i] = ','.join(paths)

    # Generate avatar images
    avatar_paths = {}
    for i in range(20):
        color = AVATAR_COLORS[i % len(AVATAR_COLORS)]
        filename = f"avatar_{i+1}.png"
        filepath = os.path.join(save_dir, filename)
        img_data = create_png(100, 100, color[0], color[1], color[2])
        with open(filepath, 'wb') as f:
            f.write(img_data)
        avatar_paths[i] = f"{date_dir}/{filename}"

    return product_images, avatar_paths


with app.app_context():
    product_images, avatar_paths = generate_images()

    # Update goods with images
    goods_list = Goods.query.order_by(Goods.id).all()
    for idx, g in enumerate(goods_list):
        img_key = idx % len(product_images)
        g.images = product_images[img_key]
        print(f"Goods #{g.id} -> images={g.images}")

    # Update users with avatars
    users = User.query.order_by(User.id).all()
    for idx, u in enumerate(users):
        av_key = idx % len(avatar_paths)
        u.avatar = avatar_paths[av_key]
        print(f"User #{u.id} ({u.nickname}) -> avatar={u.avatar}")

    db.session.commit()
    print(f"\nDone! Updated {len(goods_list)} goods and {len(users)} users.")
