from app import app, db, Order
from datetime import datetime

with app.app_context():
    # ✅ খালি created_at ফিক্স করুন
    orders = Order.query.filter(
        (Order.created_at == '') | (Order.created_at == None)
    ).all()
    
    for order in orders:
        order.created_at = datetime.utcnow()
        print(f"✅ Fixed order #{order.id}")
    
    db.session.commit()
    print(f"✅ Total fixed: {len(orders)} orders")