from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from app.models import Admin, User, Booking, Complaint, Bill, ServiceType
from app import db
from werkzeug.security import check_password_hash
from functools import wraps

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route('/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        admin = Admin.query.filter_by(email=email).first()
        if admin and check_password_hash(admin.password, password):
            session['admin_logged_in'] = True
            return redirect(url_for('admin.admin_dashboard'))
        else:
            return render_template('admin/admin_login.html', error='Invalid email or password')
    return render_template('admin/admin_login.html')


@admin_bp.route('/')
def admin_dashboard():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin.admin_login'))
    
    # Import models
    from app.models import User, Booking, Complaint, Vehicle

    total_users = User.query.count()
    total_vehicles = Vehicle.query.count()
    total_bookings = Booking.query.count()
    total_complaints = Complaint.query.count()

    return render_template(
        'admin/admin_dashboard.html',
        total_users=total_users,
        total_vehicles=total_vehicles,
        total_bookings=total_bookings,
        total_complaints=total_complaints
    )


@admin_bp.route('/logout')
def admin_logout():
    session.pop('admin_logged_in', None)
    return redirect(url_for('admin.admin_login'))


@admin_bp.route('/users')
def view_users():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin.admin_login'))
    
    users = User.query.all()
    return render_template('admin/view_users.html', users=users)

@admin_bp.route('/bookings')
def view_bookings():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin.admin_login'))

    from app.models import Booking, User

    bookings = Booking.query.all()
    return render_template('admin/view_bookings.html', bookings=bookings)

@admin_bp.route('/update_booking_status/<int:booking_id>', methods=['POST'])
def update_booking_status(booking_id):
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin.admin_login'))

    new_status = request.form['status']
    booking = Booking.query.get(booking_id)
    if booking:
        booking.status = new_status
        db.session.commit()
        flash('Booking status updated!', 'success')
    return redirect(url_for('admin.view_bookings'))

@admin_bp.route('/complaints')
def view_complaints():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin.admin_login'))
    complaints = Complaint.query.all()
    return render_template('admin/view_complaints.html', complaints=complaints)

@admin_bp.route('/complaint/update/<int:complaint_id>', methods=['POST'])
def update_complaint_status(complaint_id):
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin.admin_login'))
    
    new_status = request.form.get('status')
    complaint = Complaint.query.get(complaint_id)
    if complaint:
        complaint.status = new_status
        db.session.commit()
    return redirect(url_for('admin.view_complaints'))

def admin_login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('admin_logged_in'):
            flash("Please log in as admin to access this page.", "warning")
            return redirect(url_for('admin.admin_login'))
        return f(*args, **kwargs)
    return decorated_function

@admin_bp.route('/bills')
@admin_login_required
def view_bills():
    bills = Bill.query.all()
    return render_template('admin/view_bills.html', bills=bills)

@admin_bp.route('/update_bill_status/<int:bill_id>', methods=['POST'])
@admin_login_required
def update_bill_status(bill_id):
    bill = Bill.query.get_or_404(bill_id)
    new_status = request.form['payment_status']
    bill.payment_status = new_status
    db.session.commit()
    flash('Payment status updated successfully.', 'success')
    return redirect(url_for('admin.view_bills'))

@admin_bp.route('/completed_bookings')
def completed_bookings():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin.admin_login'))

    bookings = Booking.query.filter_by(status='Completed').all()
    return render_template('admin/completed_bookings.html', bookings=bookings)

@admin_bp.route('/generate_bill/<int:booking_id>', methods=['GET', 'POST'])
def generate_bill(booking_id):
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin.admin_login'))

    booking = Booking.query.get_or_404(booking_id)

    if request.method == 'POST':
        total_cost = request.form['total_cost']
        payment_status = request.form['payment_status']

        new_bill = Bill(
            booking_id=booking.id,
            total_cost=float(total_cost),
            payment_status=payment_status
        )
        db.session.add(new_bill)
        db.session.commit()
        return redirect(url_for('admin.view_bills'))

    return render_template('admin/generate_bill.html', booking=booking)

@admin_bp.route('/bills')
def admin_view_bills():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin.admin_login'))

    bills = Bill.query.all()
    return render_template('admin/view_bills.html', bills=bills)


# View all service types
@admin_bp.route('/admin/services')
def view_services():
    services = ServiceType.query.all()
    return render_template('admin/view_services.html', services=services)

# Add new service
@admin_bp.route('/admin/services/add', methods=['GET', 'POST'])
def add_service():
    if request.method == 'POST':
        name = request.form['name']
        price = float(request.form['price'])

        service = ServiceType(name=name, price=price)
        db.session.add(service)
        db.session.commit()
        flash('Service added successfully.', 'success')
        return redirect(url_for('admin.view_services'))

    return render_template('admin/add_service.html')

# Edit service
@admin_bp.route('/admin/services/edit/<int:id>', methods=['GET', 'POST'])
def edit_service(id):
    service = ServiceType.query.get_or_404(id)

    if request.method == 'POST':
        service.name = request.form['name']
        service.price = float(request.form['price'])
        db.session.commit()
        flash('Service updated successfully.', 'success')
        return redirect(url_for('admin.view_services'))

    return render_template('admin/edit_service.html', service=service)

# Delete service
@admin_bp.route('/admin/services/delete/<int:id>', methods=['POST'])
def delete_service(id):
    service = ServiceType.query.get_or_404(id)
    db.session.delete(service)
    db.session.commit()
    flash('Service deleted successfully.', 'success')
    return redirect(url_for('admin.view_services'))
