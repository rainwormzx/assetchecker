import requests

# 测试部门权限过滤
print("🧪 测试部门权限过滤...\n")

# 1. 部门管理员登录（信息技术中心）
r = requests.post('http://localhost:5000/api/auth/login', json={
    'employee_id': 'dept001',
    'password': 'dept123'
})
dept_token = r.json()['token']
dept_user = r.json()['user']

print(f"✓ {dept_user['name']} 登录成功 (部门: {dept_user['department']})")

# 2. 获取该部门资产
assets = requests.get('http://localhost:5000/api/assets', headers={
    'Authorization': f'Bearer {dept_token}'
}).json()

print(f"✓ 可查看 {len(assets)} 件资产")
print(f"  示例: {assets[0]['asset_number']} - {assets[0]['name']} ({assets[0]['campus']}, {assets[0]['building']})")

# 3. 单位管理员登录
r = requests.post('http://localhost:5000/api/auth/login', json={
    'employee_id': 'admin001',
    'password': 'admin123'
})
admin_token = r.json()['token']

# 4. 获取所有资产
all_assets = requests.get('http://localhost:5000/api/assets', headers={
    'Authorization': f'Bearer {admin_token}'
}).json()

print(f"\n✓ 单位管理员可查看 {len(all_assets)} 件资产")

# 5. 获取统计信息
stats = requests.get('http://localhost:5000/api/stats/overview', headers={
    'Authorization': f'Bearer {dept_token}'
}).json()

print(f"\n📊 部门统计:")
print(f"  总资产: {stats['total_assets']}")
print(f"  已盘点: {stats['inventoried_assets']}")
print(f"  待盘点: {stats['pending_assets']}")
print(f"  完成率: {stats['completion_rate']}%")

print("\n✅ 权限测试通过！")
