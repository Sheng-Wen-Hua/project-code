# 社团活动管理系统 - 项目部署说明

## 环境要求
- Python 3.8.8
- Node.js 18+ 或 20+（推荐 v24.15.0）
- MySQL 8.0

## 后端启动
1. 进入 backend 目录
2. 创建虚拟环境: `python -m venv venv`
3. 激活虚拟环境: `venv\Scripts\activate` (Windows) 或 `source venv/bin/activate` (Mac/Linux)
4. 安装依赖: `pip install -r requirements.txt`
5. 修改 `club_system/settings.py` 中的数据库密码
6. 执行 `python manage.py runserver`

## 前端启动
1. 进入 frontend 目录
2. 安装依赖: `npm install`
3. 启动: `npm run serve`

## 数据库初始化
- 执行 `database/init.sql` 建表
- 可选：执行 `database/test_data.sql` 插入测试数据

## 测试账号
- 管理员: username=admin, password=admin123
- 社长: username=zhang_president, password=123456
- 学生: username=wang_student, password=123456