"""
CSV数据迁移脚本 - 导入资产数据到数据库
"""
import os
import sys
import csv
import re
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from server_v2 import app, db
from models import Asset

def parse_location(address_str, dept=None):
    """
    从原始地址字符串解析出校区、楼宇、部门和房间
    复用 app.jsx 的逻辑
    """
    if not address_str or address_str.strip() == '':
        return {
            'campus': "未知校区",
            'building': "未知楼宇",
            'dept': dept or "未知部门",
            'room': "未知房间"
        }
    
    campus = "其他校区"
    building = "未知楼宇"
    room = "未指定房间"
    
    # 1. 提取校区
    if "华家池" in address_str:
        campus = "华家池校区"
    elif "西溪" in address_str:
        campus = "西溪校区"
    elif "紫金港" in address_str:
        campus = "紫金港校区"
    elif "玉泉" in address_str:
        campus = "玉泉校区"
    
    # 2. 提取楼宇
    building_keywords = ["东大楼", "西大楼", "中心南楼", "图书馆", "教学主楼", "行政楼", "南楼", "北楼", "实验楼"]
    for kw in building_keywords:
        if kw in address_str:
            building = kw
            break
    
    # 3. 提取房间号
    room_match = re.search(r'(\d+[^\s]*)', address_str)
    if room_match:
        room = room_match.group(1)
    else:
        campus_str = campus.replace("校区", "")
        remaining = address_str.replace(campus_str, "").replace("校区", "")
        remaining = remaining.replace(building, "").strip()
        if remaining:
            room = remaining
    
    return {
        'campus': campus,
        'building': building,
        'dept': dept or "未知部门",
        'room': room
    }

def clean_value(value_str):
    """清理数值字符串，转换为浮点数"""
    if not value_str or value_str.strip() == '':
        return 0.0
    try:
        # 移除逗号和其他非数字字符
        cleaned = re.sub(r'[,，]', '', value_str)
        return float(cleaned)
    except:
        return 0.0

def parse_date(date_str):
    """解析日期字符串"""
    if not date_str or date_str.strip() == '':
        return None
    
    # 尝试多种日期格式
    formats = ['%Y-%m-%d', '%Y/%m/%d', '%Y年%m月%d日', '%Y%m%d']
    for fmt in formats:
        try:
            return datetime.strptime(date_str.strip(), fmt).date()
        except:
            continue
    return None

def detect_encoding(file_path):
    """检测CSV文件编码"""
    encodings = ['utf-8-sig', 'utf-8', 'gbk', 'gb18030', 'big5']
    
    for encoding in encodings:
        try:
            with open(file_path, 'r', encoding=encoding) as f:
                f.read(1024)
            print(f"✓ 检测到文件编码: {encoding}")
            return encoding
        except:
            continue
    
    print("⚠ 无法检测编码，使用默认: utf-8-sig")
    return 'utf-8-sig'

def migrate_csv_data(csv_file='data/assets.csv'):
    """从CSV导入资产数据"""
    if not os.path.exists(csv_file):
        print(f"❌ CSV文件不存在: {csv_file}")
        return
    
    print(f"\n📂 开始导入CSV文件: {csv_file}")
    
    # 检测编码
    encoding = detect_encoding(csv_file)
    
    with app.app_context():
        # 清空现有资产数据
        print("🗑️  清空现有资产数据...")
        Asset.query.delete()
        db.session.commit()
        
        # 读取CSV
        with open(csv_file, 'r', encoding=encoding) as f:
            reader = csv.DictReader(f)
            
            # 打印CSV列名
            print(f"\n📋 CSV列名: {reader.fieldnames[:10]}...")
            
            imported_count = 0
            error_count = 0
            
            for idx, row in enumerate(reader, 1):
                try:
                    # 动态映射列名（处理可能的列名变化）
                    asset_number = row.get('资产编号') or row.get('编号') or row.get('asset_number') or f'UNKNOWN_{idx}'
                    name = row.get('资产名称') or row.get('名称') or row.get('name') or '未知资产'
                    
                    # 解析地址
                    address_raw = row.get('学院存放地') or row.get('存放地点') or row.get('地点') or row.get('location') or ''
                    user_dept = row.get('使用人部门') or row.get('部门') or row.get('department') or ''
                    
                    location_info = parse_location(address_raw, user_dept)
                    
                    # 创建资产对象
                    asset = Asset(
                        asset_number=asset_number,
                        category=row.get('资产小类') or row.get('类别') or '',
                        name=name,
                        model=row.get('规格型号') or row.get('型号') or '',
                        value=clean_value(row.get('原值') or row.get('价值') or '0'),
                        user_dept=user_dept,
                        user_name=row.get('使用人') or row.get('user_name') or '',
                        campus=location_info['campus'],
                        building=location_info['building'],
                        department=location_info['dept'],
                        room=location_info['room'],
                        location_raw=address_raw,
                        remaining_years=int(row.get('最低使用年限') or row.get('预计使用年限') or row.get('年限') or 0) if (row.get('最低使用年限') or row.get('预计使用年限') or row.get('年限') or '0').replace('.', '').isdigit() else 0,
                        purchase_date=parse_date(row.get('入库日期') or row.get('购入日期') or row.get('日期') or '')
                    )
                    
                    db.session.add(asset)
                    imported_count += 1
                    
                    # 每100条提交一次
                    if imported_count % 100 == 0:
                        db.session.commit()
                        print(f"  已导入 {imported_count} 条...")
                
                except Exception as e:
                    error_count += 1
                    if error_count <= 5:  # 只显示前5个错误
                        print(f"  ⚠ 第{idx}行出错: {str(e)}")
            
            # 最后提交
            db.session.commit()
            
            print(f"\n{'='*60}")
            print(f"✅ 数据导入完成!")
            print(f"  成功: {imported_count} 条")
            print(f"  失败: {error_count} 条")
            print(f"{'='*60}")
            
            # 显示统计信息
            print(f"\n📊 数据库统计:")
            total = Asset.query.count()
            print(f"  总资产数: {total}")
            
            # 按部门统计
            print(f"\n  按部门分布:")
            from sqlalchemy import func
            dept_stats = db.session.query(
                Asset.department,
                func.count(Asset.id).label('count')
            ).group_by(Asset.department).order_by(func.count(Asset.id).desc()).limit(10).all()
            
            for dept, count in dept_stats:
                print(f"    {dept}: {count} 件")
            
            # 按校区统计
            print(f"\n  按校区分布:")
            campus_stats = db.session.query(
                Asset.campus,
                func.count(Asset.id).label('count')
            ).group_by(Asset.campus).order_by(func.count(Asset.id).desc()).all()
            
            for campus, count in campus_stats:
                print(f"    {campus}: {count} 件")

if __name__ == '__main__':
    print("🚀 资产盘点系统 - CSV数据迁移")
    print("="*60)
    
    try:
        migrate_csv_data()
        print("\n✅ 迁移完成！现在可以重新测试API了。")
    except Exception as e:
        print(f"\n❌ 迁移失败: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
