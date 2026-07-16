from fastapi import APIRouter, HTTPException
from auth_code.models import UserRegister, UserLogin
from auth_code.database import get_db
from auth_code.security import hash_password, verify_password, create_token

router = APIRouter()

# ---------------------------
# REGISTER
# ---------------------------
@router.post("/register")
def register(user: UserRegister):
    db = get_db()
    cursor = db.cursor(dictionary=True)

    # هل الإيميل موجود؟
    cursor.execute("SELECT * FROM User_Account WHERE Email=%s", (user.email,))
    existing = cursor.fetchone()

    if existing:
        raise HTTPException(status_code=400, detail="Email already exists")

    # إضافة المستخدم
    cursor.execute(
    "INSERT INTO User_Account (Name, Email, Password_Hash, Role, Is_Active) VALUES (%s, %s, %s, %s, %s)",
    (user.name, user.email, hash_password(user.password), "PATIENT", True)
)
    
    db.commit()

    cursor.close()
    db.close()

    return {"message": "User registered successfully"}


# ---------------------------
# LOGIN
# ---------------------------
@router.post("/login")
def login(user: UserLogin):
    db = get_db()
    cursor = db.cursor(dictionary=True)

    # جلب المستخدم
    cursor.execute("SELECT * FROM User_Account WHERE Email=%s", (user.email,))
    account = cursor.fetchone()

    if not account:
        raise HTTPException(status_code=401, detail="Invalid email or password")

    # التحقق من كلمة المرور
    if not verify_password(user.password, account["Password_Hash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    # إنشاء التوكن
    token = create_token({"email": account["Email"]})

    cursor.close()
    db.close()

    return {
        "access_token": token,
        "token_type": "bearer",
        "user_id": account["User_ID"],
        "role": account["Role"]
    }
