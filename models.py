from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.String(20), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    name = db.Column(db.String(50), nullable=False)
    department = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'user', 'dept_admin', 'admin'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'employee_id': self.employee_id,
            'name': self.name,
            'department': self.department,
            'role': self.role
        }


class Asset(db.Model):
    __tablename__ = 'assets'
    
    id = db.Column(db.Integer, primary_key=True)
    asset_number = db.Column(db.String(50), unique=True, nullable=False, index=True)
    category = db.Column(db.String(50))
    name = db.Column(db.String(100))
    model = db.Column(db.String(100))
    value = db.Column(db.Float)
    user_dept = db.Column(db.String(100))
    user_name = db.Column(db.String(50))
    campus = db.Column(db.String(50))
    building = db.Column(db.String(50))
    department = db.Column(db.String(100))
    room = db.Column(db.String(50))
    location_raw = db.Column(db.String(200))
    remaining_years = db.Column(db.Integer)
    purchase_date = db.Column(db.Date)
    last_inventory_date = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'asset_number': self.asset_number,
            'category': self.category,
            'name': self.name,
            'model': self.model,
            'value': self.value,
            'user_dept': self.user_dept,
            'user_name': self.user_name,
            'campus': self.campus,
            'building': self.building,
            'department': self.department,
            'room': self.room,
            'location_raw': self.location_raw,
            'remaining_years': self.remaining_years,
            'purchase_date': self.purchase_date.isoformat() if self.purchase_date else None,
            'last_inventory_date': self.last_inventory_date.isoformat() if self.last_inventory_date else None
        }


class InventoryRecord(db.Model):
    __tablename__ = 'inventory_records'
    
    id = db.Column(db.Integer, primary_key=True)
    asset_id = db.Column(db.Integer, db.ForeignKey('assets.id'))
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    photo_url = db.Column(db.String(500))
    recognized_number = db.Column(db.String(50))
    is_matched = db.Column(db.Boolean, default=False)
    status = db.Column(db.String(20), default='pending')
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    asset = db.relationship('Asset', backref='inventory_records')
    user = db.relationship('User', backref='inventory_records')
    
    def to_dict(self):
        return {
            'id': self.id,
            'asset_id': self.asset_id,
            'asset_number': self.asset.asset_number if self.asset else None,
            'asset_name': self.asset.name if self.asset else None,
            'user_id': self.user_id,
            'user_name': self.user.name if self.user else None,
            'photo_url': self.photo_url,
            'recognized_number': self.recognized_number,
            'is_matched': self.is_matched,
            'status': self.status,
            'notes': self.notes,
            'created_at': self.created_at.isoformat()
        }