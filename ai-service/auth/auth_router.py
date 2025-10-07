from fastapi import APIRouter, HTTPException, Depends, Request
from models.user import UserSignup, UserLogin
from db.mongo import user_collection
from auth.utils import hash_password, verify_password
from auth.jwt_handler import create_access_token, decode_access_token
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi import Depends, HTTPException, status

router = APIRouter()
security = HTTPBearer()

# @router.post("/signup")
# def signup(user: UserSignup):
#     if user_collection.find_one({"email": user.email}):
#         raise HTTPException(status_code=400, detail="User already exists")
#     hashed_pwd = hash_password(user.password)
#     user_collection.insert_one({"email": user.email, "password": hashed_pwd})
#     return {"msg": "User created successfully"}

# @router.post("/login")
# def login(user: UserLogin):
#     db_user = user_collection.find_one({"email": user.email})
#     if not db_user or not verify_password(user.password, db_user["password"]):
#         raise HTTPException(status_code=401, detail="Invalid credentials")
#     token = create_access_token({"sub": db_user["email"]})
#     return {"access_token": token}

# def get_current_user(request: Request):
#     token = request.headers.get("Authorization")
#     if not token or not token.startswith("Bearer "):
#         raise HTTPException(status_code=401, detail="Missing token")
#     payload = decode_access_token(token.split(" ")[1])
#     if not payload:
#         raise HTTPException(status_code=401, detail="Invalid or expired token")
#     return payload["sub"]

@router.post("/signup")
def signup(user: UserSignup):
    print("Signup data received:", user.dict())
    if user_collection.find_one({"email": user.email}):
        raise HTTPException(status_code=400, detail="User already exists")

    hashed_pwd = hash_password(user.password)

    # ✅ Insert user with name
    user_collection.insert_one({
        "name": user.name,
        "email": user.email,
        "password": hashed_pwd,
        "role": "user"  # ✅ Default role
    })

    return {"msg": "User created successfully"}


# @router.post("/login")
# def login(user: UserLogin):
#     db_user = user_collection.find_one({"email": user.email})
    
#     if not db_user or not verify_password(user.password, db_user["password"]):
#         raise HTTPException(status_code=401, detail="Invalid credentials")
    
#     # token = create_access_token({"sub": db_user["email"]})
#     token = create_access_token({"sub": db_user["email"], "role": db_user.get("role", "user")})
    
#     return {
#         "access_token": token,
#         "name": db_user.get("name", "")
#     }

@router.post("/login")
def login(user: UserLogin):
    db_user = user_collection.find_one({"email": user.email})
    # print("User found:", db_user)
    
    if not db_user or not verify_password(user.password, db_user["password"]):
        print("Password mismatch or user not found")
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token = create_access_token({
    "sub": str(db_user["_id"]),        # 🆕 Use user_id instead of email
    "email": db_user["email"],
    "role": db_user.get("role", "user")
})
    return {"access_token": token}


# def get_current_user(request: Request):
#     token = request.headers.get("Authorization")
#     if not token or not token.startswith("Bearer "):
#         raise HTTPException(status_code=401, detail="Missing token")

#     payload = decode_access_token(token.split(" ")[1])
#     if not payload:
#         raise HTTPException(status_code=401, detail="Invalid or expired token")

#     return payload  # 🔁 returns full user info (id, email, role)
def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    if not token:
        raise HTTPException(status_code=401, detail="Missing token")

    payload = decode_access_token(token)

    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    return payload  # or payload["sub"]