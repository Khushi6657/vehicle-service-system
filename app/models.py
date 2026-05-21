# app/models.py
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# User model
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)

# Vehicle model
class Vehicle(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    vehicle_number = db.Column(db.String(100), unique=True)
    vehicle_type = db.Column(db.String(100))
    vehicle_model = db.Column(db.String(100))

def add_vehicle(user_id, number, v_type, v_model):
    vehicle = Vehicle(user_id=user_id, vehicle_number=number, vehicle_type=v_type, vehicle_model=v_model)
    db.session.add(vehicle)
    db.session.commit()

class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    vehicle_id = db.Column(db.Integer, db.ForeignKey('vehicle.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    service_type = db.Column(db.Integer, db.ForeignKey('service_type.id'))
    preferred_date = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(50), default='Pending')

    vehicle = db.relationship('Vehicle', backref='bookings')
    user = db.relationship('User', backref='bookings')  
    service_type_obj = db.relationship('ServiceType', backref='bookings')
    
# Complaint model
class Complaint(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    vehicle_number = db.Column(db.String(50), nullable=False)
    subject = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    date = db.Column(db.String(50))
    status = db.Column(db.String(50), default='Open')

# Bill model
class Bill(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey('booking.id'), nullable=False)
    total_cost = db.Column(db.Float, nullable=False)
    payment_status = db.Column(db.String(50), default='Unpaid')


# Utility functions (optional and used in routes)
def get_user_by_email(email):
    return User.query.filter_by(email=email).first()

def add_user(name, email, password):
    new_user = User(name=name, email=email, password=password)
    db.session.add(new_user)
    db.session.commit()
    return new_user


# Admin panel
class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(128), nullable=False)

    def __repr__(self):
        return f'<Admin {self.email}>'


class ServiceType(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    price = db.Column(db.Float, nullable=False)

    def __repr__(self):
        return f"<ServiceType {self.name} - ₹{self.price}>"
