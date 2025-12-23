"""
系统完整性测试 - 验证所有功能
"""
import requests
import time

BASE_URL = "http://localhost:5000"
API_URL = f"{BASE_URL}/api"

def test_frontend():
    """测试前端页面是否可访问"""
    print("\n📱 测试前端页面...")
    try:
        response = requests.get(BASE_URL, timeout=5)
        if response.status_code == 200 and 'React' in response.text:
            print("✓ 前端页面正常")
            return True
        else:
            print("✗ 前端页面异常")
            return False
    except Exception as e:
        print(f"✗ 前端访问失败: {e}")
        return False

def test_login_and_auth():
    """测试登录和认证"""
    print("\n🔐 测试用户认证...")
    
    # 测试1: 管理员登录
    response = requests.post(f"{API_URL}/auth/login", json={
        "employee_id": "admin001",
        "password": "admin123"
    })
    
    if response.status_code != 200:
        print("✗ 管理员登录失败")
        return None, None
    
    admin_data = response.json()
    admin_token = admin_data['token']
    print(f"✓ 管理员登录成功 ({admin_data['user']['name']})")
    
    # 测试2: 部门管理员登录
    response = requests.post(f"{API_URL}/auth/login", json={
        "employee_id": "dept001",
        "password": "dept123"
    })
    
    if response.status_code != 200:
        print("✗ 部门管理员登录失败")
        return admin_token, None
    
    dept_data = response.json()
    dept_token = dept_data['token']
    print(f"✓ 部门管理员登录成功 ({dept_data['user']['name']})")
    
    # 测试3: 错误密码
    response = requests.post(f"{API_URL}/auth/login", json={
        "employee_id": "admin001",
        "password": "wrongpassword"
    })
    
    if response.status_code == 401:
        print("✓ 错误密码正确拦截")
    else:
        print("✗ 密码验证异常")
    
    return admin_token, dept_token

def test_permissions(admin_token, dept_token):
    """测试权限控制"""
    print("\n🛡️  测试权限控制...")
    
    # 管理员查看资产
    response = requests.get(f"{API_URL}/assets", headers={
        "Authorization": f"Bearer {admin_token}"
    })
    
    if response.status_code == 200:
        admin_assets = response.json()
        print(f"✓ 管理员可查看 {len(admin_assets)} 件资产")
    else:
        print("✗ 管理员资产查询失败")
        return False
    
    # 部门管理员查看资产
    response = requests.get(f"{API_URL}/assets", headers={
        "Authorization": f"Bearer {dept_token}"
    })
    
    if response.status_code == 200:
        dept_assets = response.json()
        print(f"✓ 部门管理员可查看 {len(dept_assets)} 件资产")
        
        if len(dept_assets) < len(admin_assets):
            print("✓ 权限过滤正常")
            return True
        else:
            print("✗ 权限过滤异常")
            return False
    else:
        print("✗ 部门资产查询失败")
        return False

def test_statistics(admin_token):
    """测试统计功能"""
    print("\n📊 测试统计功能...")
    
    response = requests.get(f"{API_URL}/stats/overview", headers={
        "Authorization": f"Bearer {admin_token}"
    })
    
    if response.status_code == 200:
        stats = response.json()
        print(f"✓ 统计数据获取成功")
        print(f"  - 总资产: {stats['total_assets']}")
        print(f"  - 已盘点: {stats['inventoried_assets']}")
        print(f"  - 完成率: {stats['completion_rate']}%")
        return True
    else:
        print("✗ 统计数据获取失败")
        return False

def test_upload(dept_token):
    """测试文件上传（权限）"""
    print("\n📤 测试文件上传...")
    
    # 创建假文件
    fake_file = ('test.jpg', b'fake image data', 'image/jpeg')
    
    response = requests.post(f"{API_URL}/inventory/upload", 
        headers={"Authorization": f"Bearer {dept_token}"},
        files={'file': fake_file}
    )
    
    if response.status_code == 200:
        print("✓ 文件上传接口正常")
        return True
    else:
        print(f"✗ 文件上传失败: {response.status_code}")
        return False

def main():
    print("="*60)
    print("  资产盘点管理系统 - 完整性测试")
    print("="*60)
    
    results = []
    
    # 等待服务器启动
    print("\n⏳ 等待服务器启动...")
    for i in range(5):
        try:
            requests.get(BASE_URL, timeout=1)
            print("✓ 服务器已就绪")
            break
        except:
            time.sleep(1)
    else:
        print("✗ 服务器未响应，请先启动: python server_v2.py")
        return
    
    # 执行测试
    results.append(("前端页面", test_frontend()))
    
    admin_token, dept_token = test_login_and_auth()
    results.append(("用户认证", admin_token is not None and dept_token is not None))
    
    if admin_token and dept_token:
        results.append(("权限控制", test_permissions(admin_token, dept_token)))
        results.append(("统计功能", test_statistics(admin_token)))
        results.append(("文件上传", test_upload(dept_token)))
    
    # 总结
    print("\n" + "="*60)
    print("  测试结果汇总")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ 通过" if result else "✗ 失败"
        print(f"{name:.<40} {status}")
    
    print("="*60)
    print(f"总计: {passed}/{total} 项测试通过")
    
    if passed == total:
        print("\n🎉 所有测试通过！系统运行正常")
        print("\n📝 下一步:")
        print("   1. 在浏览器打开: http://localhost:5000")
        print("   2. 使用测试账号登录 (admin001/admin123)")
        print("   3. 查看完整测试指南: TEST_GUIDE.md")
    else:
        print(f"\n⚠️  有 {total - passed} 项测试失败，请检查系统配置")

if __name__ == '__main__':
    main()
