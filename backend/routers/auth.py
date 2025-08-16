# backend/routers/auth.py
from fastapi import APIRouter, Depends, HTTPException, status
from typing import Annotated
from datetime import datetime
from models import UserCreate, UserInDB
from dependency import get_current_user_from_token, db, auth # Corrected import

router = APIRouter()
# ... (rest of your auth.py code) ...

router = APIRouter()

@router.post("/signup", status_code=status.HTTP_201_CREATED)
async def signup(user_data: UserCreate):
    """
    Registers a new user and creates a document in Firestore.
    """
    try:
        decoded_token = auth.verify_id_token(user_data.idToken)
        user_uid = decoded_token['uid']
        email = decoded_token['email']
        
        user_ref = db.collection('users').document(user_uid)
        
        if user_ref.get().exists:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User already exists")

        new_user = UserInDB(
            username=user_data.username,
            email=email,
            created_at=datetime.now(),
            role="student",
            submissions=[]
        )
        user_ref.set(new_user.model_dump(by_alias=True))
        
        return {"message": "User successfully registered.", "user_id": user_uid}

    except auth.InvalidIdTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Firebase ID token.",
            headers={"WWW-Authenticate": "Bearer"},
        )

@router.get("/profile")
async def get_user_profile(current_user: Annotated[dict, Depends(get_current_user_from_token)]):
    """
    Returns the profile of the currently authenticated user.
    """
    return current_user