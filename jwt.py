from jose import jwt , ExpiredSignatureError , JWTError
import os
from dotenv import load_dotenv
from datetime import timedelta , timezone , datetime
from fastapi import HTTPException , status

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")

if not SECRET_KEY or not ALGORITHM:
    raise ValueError("SECRET KEY or ALGORITHM not found!")

def encoded_token(user_data : dict , expire_time : timedelta = timedelta(minutes = 30)):
    payload = user_data.copy()  
    payload["exp"] = datetime.now(timezone.utc) + expire_time
     
    token = jwt.encode(payload , SECRET_KEY , algorithm = ALGORITHM)
    return{"Token Generated" : token}

def decoded_token(token : str):
    try:
        token = jwt.decode(token , SECRET_KEY , algorithms = [ALGORITHM])
        return token
    except ExpiredSignatureError:
        raise HTTPException(status_code = status.HTTP_401_UNAUTHORIZED , detail = "Token Expired")
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED , detail="Invalid Token")
    
