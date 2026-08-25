from pydantic import Field,BaseModel



class LoginForm(BaseModel):
    email: str = Field(min_length=10, description="Email đăng nhập")
    password: str = Field(min_length=8, description="Mật khẩu")

class JWTRespone(BaseModel):
    token: str = Field(description="JWT token")
    