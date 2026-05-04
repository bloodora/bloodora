from app import app, db
from sqlalchemy import text

with app.app_context():
    db.session.execute(text("""
        UPDATE "order"
        SET
            created_at = NULLIF(created_at, ''),
            updated_at = NULLIF(updated_at, ''),
            payment_method = NULLIF(payment_method, ''),
            payment_status = NULLIF(payment_status, ''),
            delivery_address = NULLIF(delivery_address, ''),
            delivery_division = NULLIF(delivery_division, ''),
            delivery_district = NULLIF(delivery_district, ''),
            delivery_upazila = NULLIF(delivery_upazila, ''),
            status = NULLIF(status, ''),
            transaction_id = NULLIF(transaction_id, '')
    """))

    db.session.commit()
    print("Database fully cleaned ✅")