from passlib.context import CryptContext
from jose import jwt
from datetime import datetime, timedelta

SECRET_KEY = "SUPER_SECRET_KEY_123" 
ALGORITHM = "HS256"

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# تشفير كلمة المرور
def hash_password(password: str):
    return pwd_context.hash(password)

# التحقق من كلمة المرور
def verify_password(password: str, hashed: str):
    return pwd_context.verify(password, hashed)

# إنشاء JWT Token
def create_token(data: dict):
    expire = datetime.utcnow() + timedelta(hours=24)
    payload = {**data, "exp": expire}
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return token