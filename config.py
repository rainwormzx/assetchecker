import os
from datetime import timedelta

class Config:
    # 数据库配置（开发环境使用SQLite）
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'sqlite:///asset_inventory.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # JWT配置
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'dev-secret-key-change-in-production')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=8)
    
    # 上传文件配置
    UPLOAD_FOLDER = 'data/uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}