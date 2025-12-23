"""
一键启动脚本 - 资产盘点管理系统
"""
import subprocess
import sys
import os
import time

def check_dependencies():
    """检查依赖是否安装"""
    print("🔍 检查依赖...")
    required = ['flask', 'flask_sqlalchemy', 'flask_jwt_extended', 'flask_cors']
    
    missing = []
    for pkg in required:
        try:
            __import__(pkg)
        except ImportError:
            missing.append(pkg.replace('_', '-'))
    
    if missing:
        print(f"\n⚠️  缺少依赖包: {', '.join(missing)}")
        print("正在安装...")
        subprocess.run([sys.executable, '-m', 'pip', 'install'] + missing)
        print("✓ 依赖安装完成")
    else:
        print("✓ 所有依赖已安装")

def check_database():
    """检查数据库是否存在"""
    print("\n🔍 检查数据库...")
    
    if not os.path.exists('asset_inventory.db'):
        print("⚠️  数据库不存在，正在初始化...")
        subprocess.run([sys.executable, 'init_db.py'])
        
        print("\n正在导入资产数据...")
        subprocess.run([sys.executable, 'migrate_data.py'])
    else:
        from server_v2 import app, db
        from models import User, Asset
        with app.app_context():
            user_count = User.query.count()
            asset_count = Asset.query.count()
        
        print(f"✓ 数据库已存在")
        print(f"  - 用户数: {user_count}")
        print(f"  - 资产数: {asset_count}")

def start_server():
    """启动Flask服务器"""
    print("\n🚀 启动服务器...")
    print("="*60)
    print("访问地址: http://localhost:5000")
    print("按 Ctrl+C 停止服务器")
    print("="*60)
    print()
    
    try:
        subprocess.run([sys.executable, 'server_v2.py'])
    except KeyboardInterrupt:
        print("\n\n👋 服务器已停止")

def main():
    print("="*60)
    print("  资产盘点管理系统 - 一键启动")
    print("="*60)
    
    try:
        check_dependencies()
        check_database()
        
        # 等待2秒后启动
        print("\n准备启动服务器...")
        time.sleep(2)
        
        start_server()
        
    except Exception as e:
        print(f"\n❌ 启动失败: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == '__main__':
    main()
