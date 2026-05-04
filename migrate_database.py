python
>>> from app import app, db, Order
>>> with app.app_context():
...     from sqlalchemy import inspect
...     inspector = inspect(db.engine)
...     columns = [col['name'] for col in inspector.get_columns('order')]
...     print("Order table columns:", columns)
...     if 'subtotal_amount' in columns and 'delivery_charge' in columns:
...         print("✅ All columns exist!")