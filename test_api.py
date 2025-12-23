"""
API测试脚本 - 测试后端所有接口
"""
import requests
import json

BASE_URL = "http://localhost:5000"

def print_section(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print('='*60)

def test_login():
    """测试登录接口"""
    print_section("测试1: 用户登录")
    
    # 测试单位管理员登录
    print("\n1.1 单位管理员登录 (admin001)")
    response = requests.post(f"{BASE_URL}/api/auth/login", json={
        "employee_id": "admin001",
        "password": "admin123"
    })
    print(f"状态码: {response.status_code}")
    data = response.json()
    print(f"响应: {json.dumps(data, ensure_ascii=False, indent=2)}")
    
    if response.status_code == 200:
        admin_token = data['token']
        print(f"✓ 登录成功! Token: {admin_token[:30]}...")
        
        # 测试部门管理员登录
        print("\n1.2 部门管理员登录 (dept001)")
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "employee_id": "dept001",
            "password": "dept123"
        })
        print(f"状态码: {response.status_code}")
        data = response.json()
        print(f"响应: {json.dumps(data, ensure_ascii=False, indent=2)}")
        
        if response.status_code == 200:
            dept_token = data['token']
            print(f"✓ 登录成功! Token: {dept_token[:30]}...")
        
        # 测试错误密码
        print("\n1.3 错误密码测试")
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "employee_id": "admin001",
            "password": "wrongpassword"
        })
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
        
        return admin_token, dept_token
    else:
        print("❌ 登录失败!")
        return None, None

def test_get_current_user(token):
    """测试获取当前用户信息"""
    print_section("测试2: 获取当前用户信息")
    
    response = requests.get(f"{BASE_URL}/api/auth/me", headers={
        "Authorization": f"Bearer {token}"
    })
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
    
    if response.status_code == 200:
        print("✓ 获取用户信息成功!")
    else:
        print("❌ 获取用户信息失败!")

def test_get_assets(token, role_name):
    """测试获取资产列表"""
    print_section(f"测试3: 获取资产列表 ({role_name})")
    
    response = requests.get(f"{BASE_URL}/api/assets", headers={
        "Authorization": f"Bearer {token}"
    })
    print(f"状态码: {response.status_code}")
    
    if response.status_code == 200:
        assets = response.json()
        print(f"✓ 获取资产成功! 共 {len(assets)} 条记录")
        if len(assets) > 0:
            print("\n前3条资产预览:")
            for asset in assets[:3]:
                print(f"  - {asset['asset_number']}: {asset['name']} ({asset.get('department', 'N/A')})")
    else:
        print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
        print("❌ 获取资产失败!")

def test_stats(token, role_name):
    """测试统计接口"""
    print_section(f"测试4: 统计概览 ({role_name})")
    
    response = requests.get(f"{BASE_URL}/api/stats/overview", headers={
        "Authorization": f"Bearer {token}"
    })
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
    
    if response.status_code == 200:
        print("✓ 获取统计信息成功!")
    else:
        print("❌ 获取统计信息失败!")

def test_upload_without_permission():
    """测试无权限上传"""
    print_section("测试5: 权限控制 - 普通用户上传")
    
    # 使用普通用户登录
    response = requests.post(f"{BASE_URL}/api/auth/login", json={
        "employee_id": "user001",
        "password": "user123"
    })
    
    if response.status_code == 200:
        user_token = response.json()['token']
        
        # 尝试上传（应该被拒绝）
        print("\n普通用户尝试上传照片...")
        response = requests.post(f"{BASE_URL}/api/inventory/upload", 
            headers={"Authorization": f"Bearer {user_token}"},
            files={'file': ('test.jpg', b'fake image data', 'image/jpeg')}
        )
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
        
        if response.status_code == 403:
            print("✓ 权限控制正常! 普通用户无法上传")
        else:
            print("❌ 权限控制失败!")

def test_inventory_records(token):
    """测试获取盘点记录"""
    print_section("测试6: 获取盘点记录")
    
    response = requests.get(f"{BASE_URL}/api/inventory/records", headers={
        "Authorization": f"Bearer {token}"
    })
    print(f"状态码: {response.status_code}")
    
    if response.status_code == 200:
        records = response.json()
        print(f"✓ 获取盘点记录成功! 共 {len(records)} 条记录")
    else:
        print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")

def main():
    print("🧪 资产盘点系统 - API 测试")
    print(f"服务器地址: {BASE_URL}")
    
    try:
        # 测试1: 登录
        admin_token, dept_token = test_login()
        
        if not admin_token or not dept_token:
            print("\n❌ 登录测试失败，后续测试无法进行")
            return
        
        # 测试2: 获取用户信息
        test_get_current_user(admin_token)
        
        # 测试3: 获取资产（目前应该为空）
        test_get_assets(admin_token, "单位管理员")
        test_get_assets(dept_token, "部门管理员")
        
        # 测试4: 统计
        test_stats(admin_token, "单位管理员")
        test_stats(dept_token, "部门管理员")
        
        # 测试5: 权限控制
        test_upload_without_permission()
        
        # 测试6: 盘点记录
        test_inventory_records(admin_token)
        
        print_section("测试完成")
        print("\n✅ 所有API测试完成!")
        print("\n📝 下一步: 需要导入CSV资产数据到数据库")
        print("   当前资产数量为0，需要运行数据迁移脚本")
        
    except requests.exceptions.ConnectionError:
        print(f"\n❌ 无法连接到服务器 {BASE_URL}")
        print("   请确保服务器正在运行: python server_v2.py")
    except Exception as e:
        print(f"\n❌ 测试过程中出错: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()
