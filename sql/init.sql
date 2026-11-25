-- ============================================
-- 基于Python的校园二手物品交易Web小程序 数据库初始化脚本
-- 包含建库、建表、初始数据及测试数据
-- ============================================

-- 创建数据库
CREATE DATABASE IF NOT EXISTS campus_trade DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE campus_trade;

-- ============================================
-- 1. 角色表
-- ============================================
DROP TABLE IF EXISTS balance_logs;
DROP TABLE IF EXISTS role_menus;
DROP TABLE IF EXISTS reviews;
DROP TABLE IF EXISTS transactions;
DROP TABLE IF EXISTS favorites;
DROP TABLE IF EXISTS feedbacks;
DROP TABLE IF EXISTS addresses;
DROP TABLE IF EXISTS announcements;
DROP TABLE IF EXISTS goods;
DROP TABLE IF EXISTS goods_categories;
DROP TABLE IF EXISTS admins;
DROP TABLE IF EXISTS menus;
DROP TABLE IF EXISTS roles;
DROP TABLE IF EXISTS users;

CREATE TABLE roles (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '角色ID',
    name VARCHAR(50) NOT NULL COMMENT '角色名称',
    description VARCHAR(200) DEFAULT NULL COMMENT '角色描述',
    status TINYINT(1) NOT NULL DEFAULT 1 COMMENT '状态0禁用1正常',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='角色表';

-- ============================================
-- 2. 菜单表
-- ============================================
CREATE TABLE menus (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '菜单ID',
    name VARCHAR(50) NOT NULL COMMENT '菜单名称',
    path VARCHAR(200) DEFAULT '' COMMENT '路由路径',
    component VARCHAR(200) DEFAULT '' COMMENT '组件路径',
    icon VARCHAR(50) DEFAULT '' COMMENT '菜单图标',
    parent_id INT NOT NULL DEFAULT 0 COMMENT '父菜单ID,0为顶级',
    sort_order INT NOT NULL DEFAULT 0 COMMENT '排序序号',
    is_hidden TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否隐藏0否1是',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='菜单表';

-- ============================================
-- 3. 角色菜单关联表
-- ============================================
CREATE TABLE role_menus (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键',
    role_id INT NOT NULL COMMENT '角色ID',
    menu_id INT NOT NULL COMMENT '菜单ID',
    FOREIGN KEY (role_id) REFERENCES roles(id),
    FOREIGN KEY (menu_id) REFERENCES menus(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='角色菜单关联表';

-- ============================================
-- 4. 管理员表
-- ============================================
CREATE TABLE admins (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '管理员ID',
    username VARCHAR(50) NOT NULL UNIQUE COMMENT '管理员账号',
    password VARCHAR(255) NOT NULL COMMENT '加密密码',
    name VARCHAR(50) NOT NULL COMMENT '管理员姓名',
    avatar VARCHAR(255) DEFAULT NULL COMMENT '头像路径',
    role_id INT DEFAULT NULL COMMENT '角色ID',
    status TINYINT(1) NOT NULL DEFAULT 1 COMMENT '账号状态0禁用1正常',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    last_login_time DATETIME DEFAULT NULL COMMENT '最后登录时间',
    FOREIGN KEY (role_id) REFERENCES roles(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='管理员表';

-- ============================================
-- 5. 用户表
-- ============================================
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '用户唯一标识',
    openid VARCHAR(100) DEFAULT NULL UNIQUE COMMENT '微信唯一标识',
    student_id VARCHAR(20) DEFAULT NULL COMMENT '13位学号',
    real_name VARCHAR(50) DEFAULT NULL COMMENT '真实姓名',
    nickname VARCHAR(50) NOT NULL DEFAULT '' COMMENT '昵称',
    avatar VARCHAR(255) DEFAULT NULL COMMENT '头像路径',
    phone VARCHAR(20) DEFAULT NULL COMMENT '手机号码',
    password VARCHAR(255) DEFAULT NULL COMMENT '加密密码',
    is_authenticated TINYINT(1) NOT NULL DEFAULT 0 COMMENT '认证状态0未认证1待审核2已认证',
    balance DECIMAL(10,2) NOT NULL DEFAULT 0 COMMENT '账户余额',
    pay_password VARCHAR(255) DEFAULT NULL COMMENT '支付密码(加密)',
    status TINYINT(1) NOT NULL DEFAULT 1 COMMENT '账号状态0禁用1正常',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表';

-- ============================================
-- 6. 商品分类表
-- ============================================
CREATE TABLE goods_categories (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '分类ID',
    name VARCHAR(50) NOT NULL COMMENT '分类名称',
    parent_id INT NOT NULL DEFAULT 0 COMMENT '父分类ID',
    sort_order INT NOT NULL DEFAULT 0 COMMENT '排序序号',
    status TINYINT(1) NOT NULL DEFAULT 1 COMMENT '状态0禁用1正常',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='商品分类表';

-- ============================================
-- 7. 商品表
-- ============================================
CREATE TABLE goods (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '商品ID',
    user_id INT NOT NULL COMMENT '发布者用户ID',
    category_id INT NOT NULL COMMENT '商品分类ID',
    title VARCHAR(100) NOT NULL COMMENT '商品标题',
    price DECIMAL(10,2) NOT NULL COMMENT '商品价格',
    original_price DECIMAL(10,2) DEFAULT NULL COMMENT '原价',
    content TEXT DEFAULT NULL COMMENT '商品详细描述',
    images VARCHAR(1000) DEFAULT NULL COMMENT '商品图片路径,逗号分隔',
    trade_type VARCHAR(20) NOT NULL DEFAULT '当面交易' COMMENT '交易方式',
    trade_location VARCHAR(100) DEFAULT NULL COMMENT '交易地点',
    status TINYINT(1) NOT NULL DEFAULT 1 COMMENT '状态0下架1上架2已售',
    view_count INT NOT NULL DEFAULT 0 COMMENT '浏览量',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '发布时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (category_id) REFERENCES goods_categories(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='商品表';

-- ============================================
-- 8. 商品收藏表
-- ============================================
CREATE TABLE favorites (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键',
    user_id INT NOT NULL COMMENT '用户ID',
    goods_id INT NOT NULL COMMENT '商品ID',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '收藏时间',
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (goods_id) REFERENCES goods(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='商品收藏表';

-- ============================================
-- 9. 交易记录表
-- ============================================
CREATE TABLE transactions (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '交易记录ID',
    goods_id INT NOT NULL COMMENT '商品ID',
    seller_id INT NOT NULL COMMENT '卖家用户ID',
    buyer_id INT NOT NULL COMMENT '买家用户ID',
    transaction_price DECIMAL(10,2) NOT NULL COMMENT '交易价格',
    status TINYINT(1) NOT NULL DEFAULT 0 COMMENT '状态0待付款1已付款2已完成3已取消4卖家拒绝',
    pay_time DATETIME DEFAULT NULL COMMENT '付款时间',
    remarks VARCHAR(200) DEFAULT NULL COMMENT '备注',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    FOREIGN KEY (goods_id) REFERENCES goods(id),
    FOREIGN KEY (seller_id) REFERENCES users(id),
    FOREIGN KEY (buyer_id) REFERENCES users(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='交易记录表';

-- ============================================
-- 10. 评价表
-- ============================================
CREATE TABLE reviews (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '评价ID',
    transaction_id INT NOT NULL COMMENT '交易记录ID',
    buyer_id INT NOT NULL COMMENT '买家用户ID',
    seller_id INT NOT NULL COMMENT '卖家用户ID',
    reviewer_id INT DEFAULT NULL COMMENT '评价人用户ID',
    rating TINYINT NOT NULL COMMENT '评分1-5',
    content VARCHAR(500) DEFAULT NULL COMMENT '评价内容',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '评价时间',
    FOREIGN KEY (transaction_id) REFERENCES transactions(id),
    FOREIGN KEY (buyer_id) REFERENCES users(id),
    FOREIGN KEY (seller_id) REFERENCES users(id),
    FOREIGN KEY (reviewer_id) REFERENCES users(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='评价表';

-- ============================================
-- 11. 公告表
-- ============================================
CREATE TABLE announcements (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键',
    title VARCHAR(100) NOT NULL COMMENT '公告标题',
    content TEXT NOT NULL COMMENT '公告内容',
    admin_id INT NOT NULL COMMENT '发布管理员ID',
    status TINYINT(1) NOT NULL DEFAULT 1 COMMENT '状态0禁用1正常',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    FOREIGN KEY (admin_id) REFERENCES admins(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='公告表';

-- ============================================
-- 12. 意见反馈表
-- ============================================
CREATE TABLE feedbacks (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键',
    user_id INT NOT NULL COMMENT '用户ID',
    content TEXT NOT NULL COMMENT '反馈内容',
    images VARCHAR(1000) DEFAULT NULL COMMENT '图片路径',
    reply TEXT DEFAULT NULL COMMENT '回复内容',
    status TINYINT(1) NOT NULL DEFAULT 0 COMMENT '状态0未回复1已回复',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    reply_time DATETIME DEFAULT NULL COMMENT '回复时间',
    FOREIGN KEY (user_id) REFERENCES users(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='意见反馈表';

-- ============================================
-- 13. 收货地址表
-- ============================================
CREATE TABLE addresses (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键',
    user_id INT NOT NULL COMMENT '用户ID',
    name VARCHAR(50) NOT NULL COMMENT '收货人姓名',
    phone VARCHAR(20) NOT NULL COMMENT '联系电话',
    address VARCHAR(200) NOT NULL COMMENT '详细地址',
    is_default TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否默认0否1是',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    FOREIGN KEY (user_id) REFERENCES users(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='收货地址表';

-- ============================================
-- 14. 余额流水表
-- ============================================
CREATE TABLE balance_logs (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键',
    user_id INT NOT NULL COMMENT '用户ID',
    type TINYINT NOT NULL COMMENT '类型1充值2消费3退款4卖出收入',
    amount DECIMAL(10,2) NOT NULL COMMENT '变动金额(正数)',
    direction TINYINT NOT NULL COMMENT '方向1收入2支出',
    balance_after DECIMAL(10,2) NOT NULL COMMENT '变动后余额',
    related_transaction_id INT DEFAULT NULL COMMENT '关联交易ID',
    description VARCHAR(200) NOT NULL DEFAULT '' COMMENT '描述',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    FOREIGN KEY (user_id) REFERENCES users(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='余额流水表';

-- ============================================
-- 初始数据插入
-- ============================================

-- 角色数据
INSERT INTO roles (name, description, status, create_time) VALUES
('超级管理员', '拥有所有权限', 1, '2025-12-01 09:00:00'),
('普通管理员', '拥有基本管理权限', 1, '2025-12-05 10:30:00'),
('运营人员', '负责内容运营管理', 1, '2025-12-10 14:20:00');

-- 菜单数据（菜单管理设为隐藏）
INSERT INTO menus (name, path, component, icon, parent_id, sort_order, is_hidden, create_time) VALUES
('首页', '/dashboard', 'Dashboard', 'HomeFilled', 0, 1, 0, '2025-12-01 09:00:00'),
('用户管理', '/users', 'UserManage', 'User', 0, 2, 0, '2025-12-01 09:00:00'),
('商品管理', '', '', 'Goods', 0, 3, 0, '2025-12-01 09:00:00'),
('商品列表', '/goods', 'GoodsManage', '', 3, 1, 0, '2025-12-01 09:00:00'),
('分类管理', '/categories', 'CategoryManage', '', 3, 2, 0, '2025-12-01 09:00:00'),
('交易管理', '/transactions', 'TransactionManage', 'ShoppingCart', 0, 4, 0, '2025-12-01 09:00:00'),
('评价管理', '/reviews', 'ReviewManage', 'ChatDotSquare', 0, 5, 0, '2025-12-01 09:00:00'),
('公告管理', '/announcements', 'AnnouncementManage', 'Bell', 0, 6, 0, '2025-12-01 09:00:00'),
('反馈管理', '/feedbacks', 'FeedbackManage', 'ChatLineSquare', 0, 7, 0, '2025-12-01 09:00:00'),
('系统管理', '', '', 'Setting', 0, 8, 0, '2025-12-01 09:00:00'),
('角色管理', '/roles', 'RoleManage', '', 10, 1, 0, '2025-12-01 09:00:00'),
('菜单管理', '/menus', 'MenuManage', '', 10, 2, 1, '2025-12-01 09:00:00'),
('管理员管理', '/admins', 'AdminManage', '', 10, 3, 0, '2025-12-01 09:00:00');

-- 角色菜单关联（超级管理员拥有所有菜单）
INSERT INTO role_menus (role_id, menu_id) VALUES
(1,1),(1,2),(1,3),(1,4),(1,5),(1,6),(1,7),(1,8),(1,9),(1,10),(1,11),(1,12),(1,13);

-- 普通管理员菜单
INSERT INTO role_menus (role_id, menu_id) VALUES
(2,1),(2,2),(2,3),(2,4),(2,5),(2,6),(2,7),(2,8),(2,9);

-- 运营人员菜单
INSERT INTO role_menus (role_id, menu_id) VALUES
(3,1),(3,3),(3,4),(3,5),(3,7),(3,8),(3,9);

-- 管理员数据（密码均为123456的SHA256哈希）
INSERT INTO admins (username, password, name, avatar, role_id, status, create_time, last_login_time) VALUES
('admin', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', '系统管理员', NULL, 1, 1, '2025-12-01 09:00:00', '2026-03-28 08:30:00'),
('zhangsan', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', '张三', NULL, 2, 1, '2025-12-15 10:00:00', '2026-03-25 14:20:00'),
('operator01', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', '运营小李', NULL, 3, 1, '2026-01-10 09:30:00', '2026-03-20 16:45:00');

-- 用户数据（密码均为123456的SHA256哈希）分散在不同日期创建
-- is_authenticated: 0=未认证, 1=待审核, 2=已认证
INSERT INTO users (openid, student_id, real_name, nickname, avatar, phone, password, is_authenticated, balance, pay_password, status, create_time, update_time) VALUES
('ox_001', '2240807010001', '曹峰', '小曹同学', '20260403/avatar_1.png', '13800138001', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 2, 500.00, NULL, 1, '2025-12-05 08:30:00', '2026-03-01 10:00:00'),
('ox_002', '2240807010002', '李明', '明哥', '20260403/avatar_2.png', '13800138002', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 2, 300.00, NULL, 1, '2025-12-08 14:20:00', '2026-02-20 16:30:00'),
('ox_003', '2240807010003', '王芳', '芳姐爱学习', '20260403/avatar_3.png', '13800138003', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 2, 200.00, NULL, 1, '2025-12-12 09:15:00', '2026-03-05 11:45:00'),
('ox_004', '2240807010004', '张伟', '小伟', '20260403/avatar_4.png', '13800138004', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 2, 100.00, NULL, 1, '2025-12-18 11:40:00', '2026-02-15 09:20:00'),
('ox_005', '2240807010005', '刘洋', '洋洋得意', '20260403/avatar_5.png', '13800138005', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 2, 800.00, NULL, 1, '2025-12-25 16:30:00', '2026-03-10 14:00:00'),
('ox_006', '2240807010006', '陈静', '静静', '20260403/avatar_6.png', '13800138006', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 2, 150.00, NULL, 1, '2026-01-03 10:00:00', '2026-03-15 08:30:00'),
('ox_007', '2240807010007', '赵强', '强哥', '20260403/avatar_7.png', '13800138007', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 2, 250.00, NULL, 1, '2026-01-10 13:25:00', '2026-03-18 17:00:00'),
('ox_008', '2240807010008', '孙丽', '丽丽', '20260403/avatar_8.png', '13800138008', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 1, 0.00, NULL, 1, '2026-01-18 15:50:00', '2026-01-18 15:50:00'),
('ox_009', '2240807010009', '周杰', '杰哥来了', '20260403/avatar_9.png', '13800138009', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 2, 400.00, NULL, 1, '2026-02-01 08:10:00', '2026-03-20 12:30:00'),
('ox_010', '2240807010010', '吴梅', '梅子同学', '20260403/avatar_10.png', '13800138010', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 2, 600.00, NULL, 1, '2026-02-10 10:45:00', '2026-03-22 15:10:00'),
('ox_011', NULL, NULL, '微信用户A', '20260403/avatar_11.png', NULL, NULL, 0, 0.00, NULL, 1, '2026-02-20 09:00:00', '2026-02-20 09:00:00'),
('ox_012', '2240807010012', '黄磊', '磊哥带你飞', '20260403/avatar_12.png', '13800138012', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 2, 350.00, NULL, 1, '2026-02-28 14:30:00', '2026-03-25 10:00:00'),
('ox_013', '2240807010013', '郑燕', '小燕子', '20260403/avatar_13.png', '13800138013', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 2, 180.00, NULL, 1, '2026-03-05 11:20:00', '2026-03-28 16:45:00'),
('ox_014', '2240807010014', '林涛', '涛声依旧', '20260403/avatar_14.png', '13800138014', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 2, 450.00, NULL, 1, '2026-03-10 08:50:00', '2026-03-30 09:15:00'),
('ox_015', '2240807010015', '何雪', '雪儿', '20260403/avatar_15.png', '13800138015', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 1, 0.00, NULL, 0, '2026-03-15 17:00:00', '2026-03-28 11:30:00'),
(NULL, '2240807010016', '徐鹏', '鹏鹏', '20260403/avatar_16.png', '13800138016', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 2, 220.00, NULL, 1, '2026-03-20 10:30:00', '2026-03-29 14:20:00'),
(NULL, '2240807010017', '马芸', '芸芸', '20260403/avatar_17.png', '13800138017', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 2, 530.00, NULL, 1, '2026-03-22 13:15:00', '2026-03-30 08:00:00'),
(NULL, '2240807010018', '高远', '远方的你', '20260403/avatar_18.png', '13800138018', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 2, 100.00, NULL, 1, '2026-03-25 09:40:00', '2026-03-31 16:50:00'),
(NULL, '2240807010019', '谢飞', '飞飞', '20260403/avatar_19.png', '13800138019', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 1, 0.00, NULL, 1, '2026-03-28 15:00:00', '2026-03-28 15:00:00'),
(NULL, '2240807010020', '韩冰', '冰冰', '20260403/avatar_20.png', '13800138020', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 2, 170.00, NULL, 1, '2026-03-30 07:30:00', '2026-03-31 18:00:00');

-- 商品分类数据
INSERT INTO goods_categories (name, parent_id, sort_order, status, create_time) VALUES
('书籍教材', 0, 1, 1, '2025-12-01 09:00:00'),
('电子产品', 0, 2, 1, '2025-12-01 09:00:00'),
('生活用品', 0, 3, 1, '2025-12-01 09:00:00'),
('体育器材', 0, 4, 1, '2025-12-01 09:00:00'),
('服饰鞋包', 0, 5, 1, '2025-12-01 09:00:00'),
('美妆护肤', 0, 6, 1, '2025-12-01 09:00:00'),
('其他', 0, 7, 1, '2025-12-01 09:00:00');

-- 商品数据（分布在不同日期，不同用户发布）
INSERT INTO goods (user_id, category_id, title, price, original_price, content, images, trade_type, trade_location, status, view_count, create_time, update_time) VALUES
(1, 1, '高等数学同济第七版上下册', 25.00, 89.00, '正版教材，使用一学期，无笔记无划痕，保存完好。上下册一起出，不单卖。', '20260403/product_1_1.png,20260403/product_1_2.png', '当面交易', '图书馆一楼大厅', 1, 156, '2025-12-20 10:30:00', '2026-03-01 10:00:00'),
(2, 2, '苹果iPad Air 5 64G WiFi版', 2800.00, 4399.00, '2023年购入，使用约一年半，9成新，屏幕无刮痕，配原装充电器和保护壳。电池健康度92%。', '20260403/product_2_1.png,20260403/product_2_2.png', '当面交易', '校门口快递站', 1, 342, '2025-12-28 14:00:00', '2026-02-20 16:30:00'),
(3, 3, '小米台灯Pro 护眼灯', 45.00, 169.00, '大一买的，用了两年，功能完好，灯光柔和不刺眼，非常适合考研复习。', '20260403/product_3_1.png,20260403/product_3_2.png', '自提', '6号宿舍楼', 1, 89, '2026-01-05 09:20:00', '2026-03-05 11:45:00'),
(4, 1, '考研英语真题全解2024版', 15.00, 59.80, '今年考完了用不上了，里面有一些笔记和标注，不影响阅读。', '20260403/product_4_1.png,20260403/product_4_2.png', '当面交易', '教学楼A栋', 1, 67, '2026-01-12 16:10:00', '2026-02-15 09:20:00'),
(5, 2, '罗技MX Master 3鼠标', 350.00, 699.00, '买了半年，在学校用几成新，手感非常好，适合设计专业的同学。配原装接收器和充电线。', '20260403/product_5_1.png,20260403/product_5_2.png', '当面交易', '计算机学院门口', 1, 210, '2026-01-20 11:30:00', '2026-03-10 14:00:00'),
(6, 5, '优衣库黑色羽绒服M码', 120.00, 499.00, '去年冬天买的，只穿了几次，没有破损和污渍。不喜欢这个款式了，便宜出。', '20260403/product_6_1.png,20260403/product_6_2.png', '当面交易', '食堂门口', 1, 45, '2026-01-28 15:40:00', '2026-03-15 08:30:00'),
(7, 4, '李宁篮球鞋 闪击8 42码', 180.00, 559.00, '穿了不到一个月，鞋底磨损很小，缓震效果非常好。因脚型不合适才出。', '20260403/product_7_1.png,20260403/product_7_2.png', '当面交易', '体育馆门口', 1, 134, '2026-02-05 10:15:00', '2026-03-18 17:00:00'),
(1, 1, '线性代数教材+习题册', 18.00, 65.00, '课程已结束不需要了，书本保护得比较好。', '20260403/product_8_1.png,20260403/product_8_2.png', '当面交易', '图书馆一楼大厅', 1, 38, '2026-02-10 08:45:00', '2026-03-01 10:00:00'),
(9, 2, '小米充电宝20000mAh', 55.00, 129.00, '用了大半年，功能正常，充电速度快。因为又买了新的所以出掉。', '20260403/product_9_1.png,20260403/product_9_2.png', '自提', '3号宿舍楼', 1, 92, '2026-02-18 13:30:00', '2026-03-20 12:30:00'),
(10, 3, '宜家学习用台灯+收纳盒', 30.00, 88.00, '毕业清仓一起打包出，台灯和收纳盒都是在宜家买的，质量有保证。', '20260403/product_10_1.png,20260403/product_10_2.png', '当面交易', '南门快递站', 1, 28, '2026-02-25 17:20:00', '2026-03-22 15:10:00'),
(12, 2, '二手ThinkPad X1 Carbon笔记本', 3500.00, 8999.00, 'i7-10710U/16G/512G SSD，办公学习利器。使用两年，无维修记录。配原装充电器。', '20260403/product_11_1.png,20260403/product_11_2.png', '当面交易', '计算机学院门口', 1, 445, '2026-03-01 09:00:00', '2026-03-25 10:00:00'),
(13, 6, '兰蔻小黑瓶精华液30ml', 150.00, 560.00, '朋友送的，用了一点点就过敏了。剩余约85%。保质期到2027年。', '20260403/product_12_1.png,20260403/product_12_2.png', '当面交易', '女生宿舍楼下', 1, 76, '2026-03-05 14:30:00', '2026-03-28 16:45:00'),
(14, 4, '迪卡侬山地自行车 21速', 450.00, 1299.00, '骑了一年多，正常使用痕迹，变速器功能正常，刹车灵敏。毕业带不走了。', '20260403/product_13_1.png,20260403/product_13_2.png', '当面交易', '校门口', 1, 267, '2026-03-08 10:45:00', '2026-03-30 09:15:00'),
(16, 1, 'CPA注册会计师全套教材2025版', 80.00, 320.00, '六科全套+轻一配套，今年考过了不需要了，书本9成新。', '20260403/product_14_1.png,20260403/product_14_2.png', '当面交易', '商学院门口', 1, 123, '2026-03-12 11:20:00', '2026-03-29 14:20:00'),
(17, 2, '索尼WH-1000XM4降噪耳机', 800.00, 2099.00, '性能完美，降噪效果很好，在图书馆学习太香了。只因换了新款才出售。', '20260403/product_15_1.png,20260403/product_15_2.png', '当面交易', '图书馆二楼', 1, 198, '2026-03-15 08:30:00', '2026-03-30 08:00:00'),
(18, 3, '电热水壶+暖手宝套装', 25.00, 99.00, '宿舍用品打包出，都是正常使用的，功能完好。', '20260403/product_16_1.png,20260403/product_16_2.png', '自提', '7号宿舍楼', 1, 32, '2026-03-18 16:00:00', '2026-03-31 16:50:00'),
(20, 5, 'Nike Air Max 270 40码 白色', 220.00, 899.00, '穿了三个月，鞋面有轻微使用痕迹，鞋底完好。喜欢的同学可以来看看。', '20260403/product_17_1.png,20260403/product_17_2.png', '当面交易', '体育馆附近', 1, 86, '2026-03-22 09:10:00', '2026-03-31 18:00:00'),
(1, 7, '吉他入门级 41寸民谣吉他', 200.00, 599.00, '大一学吉他买的，后来没坚持。音色不错，附赠琴包、变调夹、拨片。', '20260403/product_18_1.png,20260403/product_18_2.png', '当面交易', '艺术楼门口', 1, 154, '2026-03-25 13:00:00', '2026-03-31 10:00:00'),
(3, 2, '机械键盘 红轴 Cherry MX Board', 150.00, 399.00, '码字手感一流，87键紧凑设计。无故障，含原装键帽拔取器。', '20260403/product_19_1.png,20260403/product_19_2.png', '当面交易', '计算机学院门口', 1, 112, '2026-03-28 10:30:00', '2026-03-31 15:00:00'),
(5, 1, '大学物理实验教材+报告册', 10.00, 35.00, '课程结束清理，报告册空白未使用。', '20260403/product_20_1.png,20260403/product_20_2.png', '自提', '理学院一楼', 2, 15, '2026-03-30 08:00:00', '2026-03-31 12:00:00');

-- 交易记录数据（分布在不同日期）
-- status: 0=待付款, 1=已付款, 2=已完成, 3=已取消, 4=卖家拒绝
INSERT INTO transactions (goods_id, seller_id, buyer_id, transaction_price, status, pay_time, remarks, create_time, update_time) VALUES
(1, 1, 3, 23.00, 2, '2026-01-15 14:10:00', '面交顺利', '2026-01-15 14:00:00', '2026-01-15 14:30:00'),
(4, 4, 6, 13.00, 2, '2026-02-01 10:10:00', '书况不错', '2026-02-01 10:00:00', '2026-02-01 10:45:00'),
(3, 3, 9, 40.00, 2, '2026-02-10 16:05:00', '台灯完好', '2026-02-10 16:00:00', '2026-02-10 16:20:00'),
(20, 5, 7, 10.00, 2, '2026-03-30 12:05:00', '送的', '2026-03-30 12:00:00', '2026-03-30 12:30:00'),
(2, 2, 10, 2700.00, 0, NULL, '约好明天面交', '2026-03-28 18:00:00', '2026-03-28 18:00:00'),
(5, 5, 12, 330.00, 2, '2026-02-20 14:35:00', '鼠标很新', '2026-02-20 14:30:00', '2026-02-20 15:00:00'),
(7, 7, 14, 170.00, 2, '2026-03-01 11:05:00', '鞋子合脚', '2026-03-01 11:00:00', '2026-03-01 11:30:00'),
(9, 9, 1, 50.00, 3, NULL, '买家取消', '2026-03-10 09:00:00', '2026-03-10 09:30:00'),
(11, 12, 16, 3300.00, 2, '2026-03-15 15:10:00', '电脑状况良好', '2026-03-15 15:00:00', '2026-03-15 15:45:00'),
(13, 14, 17, 420.00, 1, '2026-03-20 10:05:00', '买家已付款，约好周末看车', '2026-03-20 10:00:00', '2026-03-20 10:00:00'),
(15, 17, 13, 750.00, 2, '2026-03-25 11:05:00', '耳机音质完美', '2026-03-25 11:00:00', '2026-03-25 11:30:00'),
(18, 1, 20, 180.00, 2, '2026-03-28 14:05:00', '吉他不错', '2026-03-28 14:00:00', '2026-03-28 14:30:00');

-- 评价数据
INSERT INTO reviews (transaction_id, buyer_id, seller_id, reviewer_id, rating, content, create_time) VALUES
(1, 3, 1, 3, 5, '书本保存得很好，卖家人也很好，交易愉快！', '2026-01-15 15:00:00'),
(1, 3, 1, 1, 5, '买家面交准时，付款痛快！', '2026-01-15 16:00:00'),
(2, 6, 4, 6, 4, '书有一些笔记，不过不影响使用，价格合适。', '2026-02-01 11:00:00'),
(3, 9, 3, 9, 5, '台灯完好无损，卖家很守时。', '2026-02-10 17:00:00'),
(4, 7, 5, 7, 5, '物美价廉，好人一生平安！', '2026-03-30 13:00:00'),
(6, 12, 5, 12, 5, '鼠标手感很好，跟描述一致，推荐！', '2026-02-20 16:00:00'),
(7, 14, 7, 14, 4, '鞋子质量不错，就是比想象中旧了一点点。', '2026-03-01 12:00:00'),
(9, 16, 12, 16, 5, '笔记本电脑非常好，性能强劲，满意！', '2026-03-15 16:00:00'),
(11, 13, 17, 13, 5, '耳机降噪效果太好了，学习利器。', '2026-03-25 12:00:00'),
(12, 20, 1, 20, 5, '吉他音色好，配件齐全，超值！', '2026-03-28 15:00:00');

-- 收藏数据
INSERT INTO favorites (user_id, goods_id, create_time) VALUES
(3, 2, '2026-01-10 10:00:00'),
(6, 5, '2026-02-05 14:00:00'),
(9, 11, '2026-03-02 09:30:00'),
(10, 15, '2026-03-16 11:00:00'),
(1, 13, '2026-03-10 08:00:00'),
(14, 2, '2026-03-12 16:00:00'),
(17, 18, '2026-03-26 10:30:00'),
(20, 19, '2026-03-29 14:00:00');

-- 公告数据
INSERT INTO announcements (title, content, admin_id, status, create_time, update_time) VALUES
('欢迎使用校园二手交易平台', '各位同学大家好！校园二手物品交易平台正式上线啦！大家可以在平台上发布闲置物品，也可以淘到心仪的二手好物。交易过程中请注意安全，建议在校园内公共区域完成面交。', 1, 1, '2025-12-15 09:00:00', '2025-12-15 09:00:00'),
('关于规范商品发布的通知', '近期发现部分用户发布的商品信息不够完善，请大家在发布商品时务必上传清晰的商品图片、填写详细的商品描述和合理的价格。不符合规范的商品将被下架处理。', 1, 1, '2026-01-10 14:00:00', '2026-01-10 14:00:00'),
('春季学期交易安全提醒', '新学期开始了，提醒大家在交易过程中注意个人财产安全：1.建议在校内公共场所面交；2.大额交易建议双方当面验货；3.保留好交易凭证；4.遇到可疑情况请及时联系平台管理员。', 2, 1, '2026-02-20 10:00:00', '2026-02-20 10:00:00'),
('平台功能升级公告', '为了给大家提供更好的使用体验，平台近期进行了以下升级：1.新增商品收藏功能；2.优化搜索算法；3.加强安全防护。如有任何问题请通过意见反馈功能告知我们。', 1, 1, '2026-03-10 16:00:00', '2026-03-10 16:00:00'),
('毕业季闲置物品处理指南', '各位即将毕业的同学，建议大家尽早整理闲置物品并在平台上发布。毕业离校前请确保所有交易已完成。平台将在毕业季推出专项活动，敬请关注。', 2, 1, '2026-03-25 09:00:00', '2026-03-25 09:00:00');

-- 意见反馈数据
INSERT INTO feedbacks (user_id, content, images, reply, status, create_time, reply_time) VALUES
(1, '建议增加商品视频展示功能，图片有时候看不清商品的实际状况。', NULL, '感谢您的建议，我们已纳入后续版本的开发计划中。', 1, '2026-01-20 10:30:00', '2026-01-22 14:00:00'),
(3, '搜索功能希望能支持按学院筛选，方便找到同学院的卖家面交。', NULL, '好建议！我们会在下一次更新中考虑加入学院筛选功能。', 1, '2026-02-15 16:00:00', '2026-02-18 09:30:00'),
(5, '页面加载有时候比较慢，特别是商品图片多的时候。', NULL, '我们正在优化图片加载策略，预计下周更新后会有明显改善。', 1, '2026-03-01 11:20:00', '2026-03-03 10:00:00'),
(9, '发现一个bug：编辑商品信息后，图片顺序会被打乱。', NULL, NULL, 0, '2026-03-15 09:00:00', NULL),
(12, '希望能增加站内消息功能，现在只能通过联系方式沟通不太方便。', NULL, NULL, 0, '2026-03-22 14:30:00', NULL),
(14, '平台做得不错，交易体验很好，感谢开发团队！', NULL, '谢谢您的认可，我们会继续努力提升平台体验！', 1, '2026-03-28 10:00:00', '2026-03-28 15:00:00');

-- 收货地址数据
INSERT INTO addresses (user_id, name, phone, address, is_default, create_time) VALUES
(1, '曹峰', '13800138001', '6号宿舍楼305室', 1, '2025-12-10 10:00:00'),
(1, '曹峰', '13800138001', '图书馆一楼大厅', 0, '2026-01-05 14:00:00'),
(2, '李明', '13800138002', '3号宿舍楼208室', 1, '2025-12-15 16:00:00'),
(3, '王芳', '13800138003', '女生宿舍2号楼506室', 1, '2025-12-20 09:00:00'),
(5, '刘洋', '13800138005', '计算机学院实验室', 1, '2026-01-10 11:00:00'),
(9, '周杰', '13800138009', '3号宿舍楼112室', 1, '2026-02-05 10:00:00'),
(10, '吴梅', '13800138010', '南门快递站', 1, '2026-02-15 13:00:00'),
(12, '黄磊', '13800138012', '5号宿舍楼401室', 1, '2026-03-01 08:00:00');

-- ============================================
-- 余额流水数据
-- ============================================
-- type: 1=充值, 2=消费, 3=退款, 4=卖出收入
-- direction: 1=收入, 2=支出
INSERT INTO balance_logs (user_id, type, amount, direction, balance_after, related_transaction_id, description, create_time) VALUES
(1, 1, 500.00, 1, 500.00, NULL, '账户充值', '2026-01-10 10:00:00'),
(3, 1, 200.00, 1, 200.00, NULL, '账户充值', '2026-01-14 09:00:00'),
(3, 2, 23.00, 2, 177.00, 1, '购买商品: 高等数学同济第七版上下册', '2026-01-15 14:10:00'),
(1, 4, 23.00, 1, 523.00, 1, '卖出商品收入: 高等数学同济第七版上下册', '2026-01-15 14:30:00'),
(6, 1, 100.00, 1, 100.00, NULL, '账户充值', '2026-01-30 08:00:00'),
(6, 2, 13.00, 2, 87.00, 2, '购买商品: 考研英语真题全解2024版', '2026-02-01 10:10:00'),
(4, 4, 13.00, 1, 113.00, 2, '卖出商品收入: 考研英语真题全解2024版', '2026-02-01 10:45:00'),
(9, 1, 300.00, 1, 300.00, NULL, '账户充值', '2026-02-08 09:00:00'),
(9, 2, 40.00, 2, 260.00, 3, '购买商品: 小米台灯Pro 护眼灯', '2026-02-10 16:05:00'),
(3, 4, 40.00, 1, 217.00, 3, '卖出商品收入: 小米台灯Pro 护眼灯', '2026-02-10 16:20:00'),
(12, 1, 400.00, 1, 400.00, NULL, '账户充值', '2026-02-18 10:00:00'),
(12, 2, 330.00, 2, 70.00, 6, '购买商品: 罗技MX Master 3鼠标', '2026-02-20 14:35:00'),
(5, 4, 330.00, 1, 830.00, 6, '卖出商品收入: 罗技MX Master 3鼠标', '2026-02-20 15:00:00'),
(14, 1, 500.00, 1, 500.00, NULL, '账户充值', '2026-02-25 08:00:00'),
(14, 2, 170.00, 2, 330.00, 7, '购买商品: 李宁篮球鞋 闪击8 42码', '2026-03-01 11:05:00'),
(7, 4, 170.00, 1, 420.00, 7, '卖出商品收入: 李宁篮球鞋 闪击8 42码', '2026-03-01 11:30:00'),
(1, 3, 50.00, 1, 573.00, 8, '交易取消退款: 小米充电宝20000mAh', '2026-03-10 09:30:00'),
(16, 1, 3500.00, 1, 3720.00, NULL, '账户充值', '2026-03-14 08:00:00'),
(16, 2, 3300.00, 2, 420.00, 9, '购买商品: 二手ThinkPad X1 Carbon笔记本', '2026-03-15 15:10:00'),
(12, 4, 3300.00, 1, 3370.00, 9, '卖出商品收入: 二手ThinkPad X1 Carbon笔记本', '2026-03-15 15:45:00'),
(17, 2, 420.00, 2, 110.00, 10, '购买商品: 迪卡侬山地自行车 21速', '2026-03-20 10:05:00'),
(13, 1, 800.00, 1, 980.00, NULL, '账户充值', '2026-03-24 09:00:00'),
(13, 2, 750.00, 2, 230.00, 11, '购买商品: 索尼WH-1000XM4降噪耳机', '2026-03-25 11:05:00'),
(17, 4, 750.00, 1, 860.00, 11, '卖出商品收入: 索尼WH-1000XM4降噪耳机', '2026-03-25 11:30:00'),
(20, 1, 200.00, 1, 200.00, NULL, '账户充值', '2026-03-27 08:00:00'),
(20, 2, 180.00, 2, 20.00, 12, '购买商品: 吉他入门级 41寸民谣吉他', '2026-03-28 14:05:00'),
(1, 4, 180.00, 1, 753.00, 12, '卖出商品收入: 吉他入门级 41寸民谣吉他', '2026-03-28 14:30:00'),
(2, 1, 300.00, 1, 300.00, NULL, '账户充值', '2026-02-15 10:00:00'),
(7, 1, 250.00, 1, 250.00, NULL, '账户充值', '2026-01-05 09:00:00'),
(10, 1, 600.00, 1, 600.00, NULL, '账户充值', '2026-02-10 08:00:00');
