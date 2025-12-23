import os
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from werkzeug.utils import secure_filename
from config import Config
from models import db, User, Asset, InventoryRecord
from datetime import datetime

app = Flask(__name__)
app.config.from_object(Config)

CORS(app)
db.init_app(app)
jwt = JWTManager(app)

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']


@app.route('/api/auth/login', methods=['POST'])
def login():
    """用户登录"""
    data = request.get_json()
    employee_id = data.get('employee_id')
    password = data.get('password')
    
    if not employee_id or not password:
        return jsonify({'error': '工号和密码不能为空'}), 400
    
    user = User.query.filter_by(employee_id=employee_id).first()
    
    if not user or not user.check_password(password):
        return jsonify({'error': '工号或密码错误'}), 401
    
    access_token = create_access_token(identity=str(user.id))
    
    return jsonify({
        'token': access_token,
        'user': user.to_dict()
    }), 200


@app.route('/api/auth/me', methods=['GET'])
@jwt_required()
def get_current_user():
    """获取当前用户信息"""
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    return jsonify(user.to_dict()), 200


@app.route('/api/assets', methods=['GET'])
@jwt_required()
def get_assets():
    """获取资产列表（根据角色权限过滤）"""
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    if user.role == 'admin':
        assets = Asset.query.all()
    elif user.role == 'dept_admin':
        assets = Asset.query.filter_by(department=user.department).all()
    else:
        assets = Asset.query.filter_by(department=user.department).all()
    
    return jsonify([asset.to_dict() for asset in assets]), 200


@app.route('/api/inventory/upload', methods=['POST'])
@jwt_required()
def upload_inventory_photo():
    """上传盘点照片"""
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    
    if user.role not in ['dept_admin', 'admin']:
        return jsonify({'error': '权限不足'}), 403
    
    if 'file' not in request.files:
        return jsonify({'error': '没有文件'}), 400
    
    file = request.files['file']
    if file.filename == '' or not allowed_file(file.filename):
        return jsonify({'error': '文件无效'}), 400
    
    filename = secure_filename(f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file.filename}")
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)
    
    return jsonify({
        'message': '文件上传成功',
        'filename': filename,
        'filepath': f'/uploads/{filename}'
    }), 200


@app.route('/api/inventory/recognize', methods=['POST'])
@jwt_required()
def save_inventory_record():
    """保存识别结果"""
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    
    if user.role not in ['dept_admin', 'admin']:
        return jsonify({'error': '权限不足'}), 403
    
    data = request.get_json()
    recognized_number = data.get('recognized_number')
    photo_url = data.get('photo_url')
    
    if not recognized_number:
        return jsonify({'error': '识别结果不能为空'}), 400
    
    asset = Asset.query.filter_by(asset_number=recognized_number).first()
    
    if asset:
        if user.role == 'dept_admin' and asset.department != user.department:
            return jsonify({'error': '无权盘点其他部门资产'}), 403
        
        record = InventoryRecord(
            asset_id=asset.id,
            user_id=user.id,
            photo_url=photo_url,
            recognized_number=recognized_number,
            is_matched=True,
            status='confirmed'
        )
        
        asset.last_inventory_date = datetime.utcnow()
        
        db.session.add(record)
        db.session.commit()
        
        return jsonify({
            'message': '盘点成功',
            'record': record.to_dict(),
            'asset': asset.to_dict()
        }), 200
    else:
        record = InventoryRecord(
            user_id=user.id,
            photo_url=photo_url,
            recognized_number=recognized_number,
            is_matched=False,
            status='failed',
            notes='未找到匹配的资产编号'
        )
        db.session.add(record)
        db.session.commit()
        
        return jsonify({
            'message': '未找到匹配的资产',
            'record': record.to_dict()
        }), 404


@app.route('/api/inventory/records', methods=['GET'])
@jwt_required()
def get_inventory_records():
    """获取盘点记录"""
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    
    if user.role == 'admin':
        records = InventoryRecord.query.order_by(InventoryRecord.created_at.desc()).all()
    elif user.role == 'dept_admin':
        records = InventoryRecord.query.join(Asset).filter(
            Asset.department == user.department
        ).order_by(InventoryRecord.created_at.desc()).all()
    else:
        records = InventoryRecord.query.filter_by(user_id=user.id).order_by(
            InventoryRecord.created_at.desc()
        ).all()
    
    return jsonify([record.to_dict() for record in records]), 200


@app.route('/api/stats/overview', methods=['GET'])
@jwt_required()
def get_stats_overview():
    """获取统计概览"""
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    
    if user.role == 'admin':
        total_assets = Asset.query.count()
        inventoried_assets = Asset.query.filter(Asset.last_inventory_date.isnot(None)).count()
    else:
        total_assets = Asset.query.filter_by(department=user.department).count()
        inventoried_assets = Asset.query.filter(
            Asset.department == user.department,
            Asset.last_inventory_date.isnot(None)
        ).count()
    
    completion_rate = (inventoried_assets / total_assets * 100) if total_assets > 0 else 0
    
    return jsonify({
        'total_assets': total_assets,
        'inventoried_assets': inventoried_assets,
        'pending_assets': total_assets - inventoried_assets,
        'completion_rate': round(completion_rate, 2)
    }), 200


@app.route('/uploads/<filename>')
def serve_upload(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)


@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    """提供静态文件"""
    return send_from_directory('.', path)


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        print("✓ 数据库表创建成功")
    print(f"✓ 服务器启动: http://localhost:5000")
    print(f"✓ 上传目录: {os.path.abspath(app.config['UPLOAD_FOLDER'])}")
    app.run(debug=True, port=5000)