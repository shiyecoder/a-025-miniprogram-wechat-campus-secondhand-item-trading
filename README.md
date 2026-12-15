# 基于Flask+微信小程序的校园二手物品交易Web小程序设计与实现

**项目编号** `A-025`  
**技术栈** Flask

需要源码、SQL 或配套资料，请通过[领取说明](https://github.com/shiyecoder/project-showcase/blob/main/GET-PROJECT.md)里的微信或抖音联系，发送「领取项目 A-025，基于Flask+微信小程序的校园二手物品交易Web小程序设计与实现」。具体材料以回复为准。

## 项目简介

高校学生群体中大量闲置物品（书籍、电子产品、生活用品等）需要流转，传统线下交易存在信息不透明、效率低、信任缺失等问题。本系统利用微信小程序便捷性与Python后端技术成熟性，为校园二手交易提供规范化、数字化解决方案。

**功能范围覆盖**　微信授权登录、闲置物品发布、分类与关键词检索、商品详情与收藏、买卖双方沟通、交易评价。

#### 适用角色

- **学生（普通用户）**　通过微信小程序使用系统，进行商品发布、浏览、交易等操作。
- **系统管理员**　通过Web后台管理系统，进行用户管理、商品审核、数据统计等操作。
- 菜单根据角色权限动态获取。

#### 核心功能

基于Python的校园二手物品交易Web小程序设计与实现。

**注册与登录**

微信授权快速登录，获取openid。绑定13位学号完成实名认证。支持登录密码设置与密码找回。学号格式正则校验（13位纯数字）。未实名认证限制核心功能使用。

**系统首页**

- 顶部搜索栏，支持关键词快速搜索。
- 商品分类导航区，点击进入分类浏览。
- 热门商品推荐区（按浏览量排序）。
- 最新发布商品列表（按时间倒序）。
- **商品卡片显示**　图片、标题、价格、发布者昵称、发布时间。

**商品发布**

填写商品标题（最大50字，实时提示剩余字数）。设置商品价格（仅允许数字和小数点）。编辑详细描述（多行输入，字数统计）。上传商品图片（最多5张，支持预览与删除）。设置交易方式（自提/当面交易）。

- **商品详情页**　图片轮播、标题、价格、卖家信息、描述、交易方式、地点、时间。

**交易沟通与管理**

查看卖家联系方式（匿名化处理）。交易状态管理（待确认/已完成/已取消）。

**评价功能**

交易完成后买家可评价卖家。评价展示在商品详情页和卖家个人主页。

**个人中心**

个人信息展示（昵称、头像、学号、认证状态）。编辑个人信息（昵称、头像上传、手机号）。我的发布（管理自己发布的商品）。

登录页面样式优化，符合主题。

**首页仪表盘**

- 近7天活跃用户统计（柱状图）。
- **关键数据卡片**　用户总数、商品总数、交易总数、今日新增。

查看用户详细信息与交易记录。

商品列表（分页、搜索、分类筛选）。

交易记录列表（分页、搜索、状态筛选）。

上传头像（上传后同步在右上角显示）。

**特殊要求**

图片使用上传组件，不使用URL。SQL包含充分测试数据，时间分散。菜单管理、角色管理及分配菜单功能。隐藏菜单管理和分配菜单中的菜单管理选项。个人信息管理（修改信息、密码、头像同步显示）。

- **展示列**　微信唯一标识 / 13位学号 / 真实姓名 / 昵称 / 头像路径 / 手机号码 / 加密密码 / 认证状态0未认证1待审核2已认证。

**性能优化**

- **索引**　主键与常用查询字段（如 roles、menus、role_menus）建立索引，14 张表带显式索引定义。
- **静态资源**　图片统一存放于 uploads / static 目录，由服务端直接返回，避免重复读写数据库。

#### 系统设计

- **小程序**　微信小程序原生语法。

采用前后端分离B/S架构，分为前端层、后端服务层、数据持久层、缓存层四部分。

请求自上而下穿过各层，返回值再自下而上封装。登录态校验通过装饰器注入到每个接口函数上。

## 界面截图

[![首页界面](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-025/01.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-025/01.jpg)
[![商品详情页面](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-025/02.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-025/02.jpg)

[![管理员后台首页](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-025/03.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-025/03.jpg)
[![演示视频 00:02](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-025/04.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-025/04.jpg)

[![项目界面 5](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-025/05.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-025/05.jpg)
[![项目界面 6](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-025/06.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-025/06.jpg)

[![项目界面 7](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-025/07.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-025/07.jpg)
[![项目界面 8](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-025/08.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-025/08.jpg)

[![项目界面 9](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-025/09.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-025/09.jpg)
[![项目界面 10](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-025/10.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/965c34cdbc9e1cb0724103329bc70dbc7bf74ff9/assets/project-details/a-025/10.jpg)

图片来自项目原始截图、演示视频截帧、项目文档中的界面图。

### 演示视频

原项目包含演示视频。联系时发送「领取项目 A-025」，可一并询问对应视频。

[返回项目总目录](https://github.com/shiyecoder/project-showcase)
