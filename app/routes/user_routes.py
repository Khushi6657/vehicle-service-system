from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.models import get_user_by_email, add_vehicle, Booking, Vehicle, Complaint, Bill, ServiceType
from app import db
from datetime import datetime

user_bp = Blueprint('user', __name__)


@user_bp.route('/dashboard')
def user_dashboard():  # This name must match in url_for()
    if 'user_email' not in session:
        return redirect(url_for('auth.login'))
    
    user = get_user_by_email(session['user_email'])
    return render_template('user_dashboard.html', user=user)

@user_bp.route('/register-vehicle', methods=['GET', 'POST'])
def register_vehicle():
    if 'user_email' not in session:
        return redirect(url_for('auth.login'))

    user = get_user_by_email(session['user_email'])

    if request.method == 'POST':
        number = request.form['vehicle_number']
        vehicle_type = request.form['vehicle_type']
        vehicle_model = request.form['vehicle_model']

        add_vehicle(user.id, number, vehicle_type, vehicle_model)
        flash('Vehicle registered successfully! 🚗', 'success')
        return redirect(url_for('user.user_dashboard'))

    return render_template('register_vehicle.html')


@user_bp.route('/book_service', methods=['GET', 'POST'])
def book_service():
    if 'user_email' not in session:
        return redirect(url_for('auth.login'))
    
    user = get_user_by_email(session['user_email'])
    vehicles = Vehicle.query.filter_by(user_id=user.id).all()
    services = ServiceType.query.all()

    if request.method == 'POST':
        vehicle_id = request.form['vehicle_id']
        service_type_id = request.form['service_type_id']
        preferred_date = request.form['preferred_date']

        booking = Booking(
            vehicle_id=vehicle_id,
            user_id=user.id,
            service_type=service_type_id,
            preferred_date=preferred_date
        )
        db.session.add(booking)
        db.session.commit()
        flash('Service booked successfully!', 'success')
        return redirect(url_for('user.user_dashboard'))

    return render_template('book_service.html', user=user, vehicles=vehicles, services=services)

@user_bp.route('/service_history')
def service_history():
    if 'user_email' not in session:
        return redirect(url_for('auth.login'))

    user = get_user_by_email(session['user_email'])

    user_vehicles = Vehicle.query.filter_by(user_id=user.id).all()
    vehicle_ids = [v.id for v in user_vehicles]

    bookings = Booking.query.filter(Booking.vehicle_id.in_(vehicle_ids)).all()

    return render_template('service_history.html', bookings=bookings)

@user_bp.route('/complaint', methods=['GET', 'POST'])
def complaint():
    if 'user_email' not in session:
        return redirect(url_for('auth.login'))

    user = get_user_by_email(session['user_email'])

    if request.method == 'POST':
        vehicle_number = request.form.get('vehicle_number', '').strip()
        subject = request.form.get('subject', '').strip()
        description = request.form.get('description', '').strip()

        if not subject:
            flash("Subject is required!", "error")
            return redirect(url_for('user.complaint'))

        complaint = Complaint(
            user_id=user.id,
            vehicle_number=vehicle_number,
            subject=subject,
            description=description,
            date=datetime.now().date(),  # ensure this is set if your DB needs it
            status='Open'  # if required by your model
        )
        db.session.add(complaint)
        db.session.commit()
        flash("Complaint submitted successfully.", "success")
        return redirect(url_for('user.user_dashboard'))

    return render_template('complaint.html', user=user)



@user_bp.route('/complaint-history')
def complaint_history():
    if 'user_email' not in session:
        return redirect(url_for('auth.login'))

    user = get_user_by_email(session['user_email'])
    complaints = Complaint.query.filter_by(user_id=user.id).all()

    return render_template('complaint_history.html', complaints=complaints)

@user_bp.route('/my-bills')
def view_user_bills():
    if 'user_email' not in session:
        return redirect(url_for('auth.login'))

    user = get_user_by_email(session['user_email'])
    user_id = user.id

    # Get all bookings of this user that have a bill
    bills = Bill.query.join(Booking).filter(Booking.user_id == user_id).all()
    
    return render_template('view_bills.html', bills=bills)

