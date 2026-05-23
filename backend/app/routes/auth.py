from fastapi import APIRouter, HTTPException, Depends, status, Header
from app.services.auth import get_current_user, hash_password, create_access_token, verify_password
from app.models import User
from app.schemas import UserRegister, UserResponse, TokenResponse, UserLogin
from app.core.db import get_db
from app.core.logger import log_http
from sqlalchemy.orm import Session

auth_router = APIRouter(prefix='/auth', tags=['auth'])


@auth_router.post('/register', response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def registerUser(request: UserRegister, db: Session = Depends(get_db)) -> UserResponse:
    log_http(f"POST /auth/register - Email: {request.email}")
    try:
        existing_user = db.query(User).filter(User.email == request.email).first()
        if existing_user:
            log_http("POST /auth/register - CONFLICT: Email already registered")
            raise HTTPException(status_code=400, detail="Email already registered")

        hashed_password = hash_password(request.password)
        new_user = User(email=request.email, hashed_password=hashed_password, full_name=request.full_name)
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        log_http(f"POST /auth/register - SUCCESS: User created | ID: {new_user.id}")
        return UserResponse.model_validate(new_user)
    except Exception as e:
        log_http(f"POST /auth/register - ERROR: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@auth_router.post('/login', response_model=TokenResponse, status_code=status.HTTP_200_OK)
async def loginUser(request: UserLogin, db: Session = Depends(get_db)) -> TokenResponse:
    log_http(f"POST /auth/login - Email: {request.email}")
    try:
        user = db.query(User).filter(User.email == request.email).first()
        if not user or not verify_password(request.password, user.hashed_password):
            log_http("POST /auth/login - UNAUTHORIZED: Invalid credentials")
            raise HTTPException(status_code=401, detail="Invalid email or password")

        access_token = create_access_token(user_id=user.id, email=user.email)
        log_http(f"POST /auth/login - SUCCESS: User logged in | ID: {user.id}")
        return TokenResponse(access_token=access_token, user_id=user.id, email=user.email)
    except Exception as e:
        log_http(f"POST /auth/login - ERROR: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
    

@auth_router.post('/logout', status_code=status.HTTP_200_OK)
async def logoutUser(authorization: str = Header(None), db: Session = Depends(get_db)):
        log_http("POST /auth/logout")
        if not authorization:
          raise HTTPException(status_code=401, detail="Missing authorization header")
        try:
          token = authorization.split(" ")[1]
        except IndexError:
          raise HTTPException(status_code=401, detail="Invalid authorization header")
    
        log_http("POST /auth/logout - SUCCESS")
        return {"message": "Logout successful"}


@auth_router.post('/protected-test')
async def protectedTest(current_user: dict = Depends(get_current_user)):
    log_http(f"POST /auth/protected-test - User: {current_user['email']}")
    return {"message": f"Hello {current_user['email']}, you have accessed a protected route!"}