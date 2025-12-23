"""
数据库初始化脚本 - 创建表和测试用户
"""
import os
import sys

# 确保当前目录在Python路径中
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from server_v2 import app, db
from models import User

def init_database():
    """初始化数据库表"""
    with app.app_context():
        print("🔧 正在创建数据库表...")
        db.create_all()
        print("✓ 数据库表创建成功")

def create_test_users():
    """创建测试用户"""
    with app.app_context():
        print("\n👥 正在创建测试用户...")
        
        users_data = [
            # 单位管理员
            {
                'employee_id': 'admin001',
                'password': 'admin123',
                'name': '系统管理员',
                'department': '管理部门',
                'role': 'admin'
            },
            
            # 信息技术中心（最大部门，2061件资产）
            {
                'employee_id': 'dept001',
                'password': 'dept123',
                'name': '张部长',
                'department': '信息技术中心',
                'role': 'dept_admin'
            },
            {
                'employee_id': 'user001',
                'password': 'user123',
                'name': '李技术员',
                'department': '信息技术中心',
                'role': 'user'
            },
            {
                'employee_id': 'user002',
                'password': 'user123',
                'name': '王工程师',
                'department': '信息技术中心',
                'role': 'user'
            },
            
            # 后勤办公室（103件资产）
            {
                'employee_id': 'dept002',
                'password': 'dept123',
                'name': '刘主任',
                'department': '后勤办公室',
                'role': 'dept_admin'
            },
            {
                'employee_id': 'user003',
                'password': 'user123',
                'name': '陈后勤',
                'department': '后勤办公室',
                'role': 'user'
            },
            
            # 学务部（102件资产）
            {
                'employee_id': 'dept003',
                'password': 'dept123',
                'name': '赵主管',
                'department': '学务部',
                'role': 'dept_admin'
            },
            {
                'employee_id': 'user004',
                'password': 'user123',
                'name': '孙老师',
                'department': '学务部',
                'role': 'user'
            },
        ]
        
        created_count = 0
        for user_data in users_data:
            existing_user = User.query.filter_by(employee_id=user_data['employee_id']).first()
            if not existing_user:
                user = User(
                    employee_id=user_data['employee_id'],
                    name=user_data['name'],
                    department=user_data['department'],
                    role=user_data['role']
                )
                user.set_password(user_data['password'])
                db.session.add(user)
                created_count += 1
                print(f"  ✓ 创建用户: {user_data['employee_id']} ({user_data['name']}) - {user_data['role']}")
            else:
                print(f"  - 用户已存在: {user_data['employee_id']}")
        
        db.session.commit()
        print(f"\n✓ 成功创建 {created_count} 个测试用户")
        
        print("\n" + "="*60)
        print("📋 测试账号清单:")
        print("="*60)
        print("【单位管理员】")
        print("  工号: admin001  密码: admin123  (可查看所有资产)")
        print("\n【部门管理员】")
        print("  工号: dept001   密码: dept123   (信息技术中心, 2061件)")
        print("  工号: dept002   密码: dept123   (后勤办公室, 103件)")
        print("  工号: dept003   密码: dept123   (学务部, 102件)")
        print("\n【普通用户】")
        print("  工号: user001   密码: user123   (信息技术中心)")
        print("  工号: user002   密码: user123   (信息技术中心)")
        print("  工号: user003   密码: user123   (后勤办公室)")
        print("  工号: user004   密码: user123   (学务部)")
        print("="*60)

if __name__ == '__main__':
    print("🚀 资产盘点系统 - 数据库初始化")
    print("="*60)
    
    try:
        init_database()
        create_test_users()
        print("\n✅ 初始化完成！现在可以启动服务器了。")
        print("   运行命令: python server_v2.py")
    except Exception as e:
        print(f"\n❌ 初始化失败: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
