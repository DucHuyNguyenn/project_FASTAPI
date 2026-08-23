from pydantic import Field,BaseModel



class LoginForm(BaseModel):
    email:str = Field(min_length=10)
    password:str = Field(min_length=8)

class JWTRespone(BaseModel):
    token:str
    