from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")

def hash_password(password: str):
    print("HASHING IN PROGRESS..")
    print(f"Original password: {password}")
    return pwd_context.hash(password)
