from bson import ObjectId
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt

from config import settings
from database import users_collection

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


async def get_current_user(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
    except JWTError:
        raise credentials_exception

    user_id = payload.get("user_id")
    # Invalid ids previously raised a 500 inside ObjectId()
    if not user_id or not ObjectId.is_valid(user_id):
        raise credentials_exception

    # Never load the password hash into request context
    user = await users_collection.find_one(
        {"_id": ObjectId(user_id)}, {"password": 0}
    )
    if user is None:
        raise credentials_exception

    return user
