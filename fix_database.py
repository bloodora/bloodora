from app import app, db
from sqlalchemy import text

with app.app_context():
    db.session.execute(text('ALTER TABLE "order" ADD COLUMN subtotal_amount FLOAT DEFAULT 0.0'))
    db.session.execute(text('ALTER TABLE "order" ADD COLUMN delivery_charge FLOAT DEFAULT 0.0'))
    db.session.commit()
    print("✅ Database updated!")