from pydantic import BaseModel, EmailStr

# class UserSignup(BaseModel):
#     email: str
#     password: str
    

# class UserLogin(BaseModel):
#     email: str
#     password: str

class UserSignup(BaseModel):
    name: str
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str
