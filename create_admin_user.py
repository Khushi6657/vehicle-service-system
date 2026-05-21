# create_admin_user.py

from app import create_app, db
from app.models import Admin
from werkzeug.security import generate_password_hash

app = create_app()

with app.app_context():
    email = "admin@gmail.com"
    password = "admin123"  # Change this to your desired password

    # Check if admin already exists
    existing_admin = Admin.query.filter_by(email=email).first()
    if existing_admin:
        print("❗ Admin already exists.")
    else:
        hashed_password = generate_password_hash(password)
        new_admin = Admin(email=email, password=hashed_password)
        db.session.add(new_admin)
        db.session.commit()
        print("✅ Admin user created successfully!")
