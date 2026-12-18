from fastapi import APIRouter, HTTPException
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel, EmailStr, field_validator
from pymongo.errors import DuplicateKeyError

from database import users_collection
from utils.security import hash_password, verify_password, create_access_token

router = APIRouter()

BCRYPT_MAX_BYTES = 72  # bcrypt silently ignores anything after 72 bytes


def _normalize_email(value: str) -> str:
    return value.strip().lower()


class RegisterUser(BaseModel):
    name: str
    email: EmailStr
    password: str

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        value = value.strip()
        if not 1 <= len(value) <= 100:
            raise ValueError("Name must be 1-100 characters")
        return value

    @field_validator("email")
    @classmethod
    def clean_email(cls, value: str) -> str:
        return _normalize_email(value)

    @field_validator("password")
    @classmethod
    def check_password(cls, value: str) -> str:
        if len(value) < 8:
            raise ValueError("Password must be at least 8 characters")
        if len(value.encode("utf-8")) > BCRYPT_MAX_BYTES:
            raise ValueError("Password is too long")
        return value


class LoginUser(BaseModel):
    email: EmailStr
    password: str

    @field_validator("email")
    @classmethod
    def clean_email(cls, value: str) -> str:
        return _normalize_email(value)

    @field_validator("password")
    @classmethod
    def check_password(cls, value: str) -> str:
        if len(value.encode("utf-8")) > BCRYPT_MAX_BYTES:
            raise ValueError("Invalid password")
        return value


@router.post("/register")
async def register(user: RegisterUser):
    if await users_collection.find_one({"email": user.email}):
        raise HTTPException(status_code=400, detail="Email already registered")

    # bcrypt is CPU-heavy; keep it off the event loop
    hashed_password = await run_in_threadpool(hash_password, user.password)

    try:
        await users_collection.insert_one({
            "name": user.name,
            "email": user.email,
            "password": hashed_password,
        })
    except DuplicateKeyError:
        # Two registrations with the same email at the same time
        raise HTTPException(status_code=400, detail="Email already registered")

    return {"message": "User registered successfully"}


@router.post("/login")
async def login(user: LoginUser):
    existing_user = await users_collection.find_one({"email": user.email})

    invalid = HTTPException(status_code=401, detail="Invalid email or password")

    if not existing_user:
        raise invalid

    valid = await run_in_threadpool(
        verify_password, user.password, existing_user["password"]
    )
    if not valid:
        raise invalid

    access_token = create_access_token({
        "user_id": str(existing_user["_id"]),
        "email": existing_user["email"],
    })

    return {"access_token": access_token, "token_type": "bearer"}
