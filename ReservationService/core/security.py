import jwt

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from pathlib import Path
from jwt.exceptions import InvalidTokenError

from pwdlib import PasswordHash
from settings import get_settings
from schemas.users import UserTokenData, UserRole

password_hash = PasswordHash.recommended()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="http://localhost:8001/auth/login")
public_key = Path("keys/jwt-public.pem").read_text()

settings = get_settings()


def get_token_claims(token: str):
    try:
        return jwt.decode(
            token,
            public_key,
            algorithms=["RS256"],
            issuer="library-user-service",
            audience="library-platform",
        )
    except InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Недействительный или просроченный токен",
        )


def get_user_data(access_token: str = Depends(oauth2_scheme)) -> UserTokenData:
    claims = get_token_claims(access_token)
    if claims.get("token_type") != "access":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Требуется access-токен")
    user_role = claims.get("role")
    if user_role is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Отсутствует роль")
    user_public_id = claims.get("sub")
    if user_public_id is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Отсутствует ID пользователя")
    
    user_data = {
        "role": user_role,
        "user_public_id": user_public_id,
    }
    return UserTokenData(**user_data)


def get_current_user(require_role: UserRole):
    async def dependency(user: UserTokenData = Depends(get_user_data)) -> UserTokenData:
        if user.role != require_role:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Недостаточно прав для доступа к ресурсу")
        return user
    return dependency
