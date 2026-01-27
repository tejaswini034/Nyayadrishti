from app.core.database import SessionLocal
from app.core.security import get_password_hash
from app.models.database_models import User

db = SessionLocal()

users = db.query(User).all()

for user in users:
    if user.password_hash in ("judge123", "lawyer123", "admin123"):
        user.password_hash = get_password_hash(user.password_hash)
        user.is_first_login = True

db.commit()
db.close()
