from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

import models, schemas, crud
from database import get_db
from security import get_current_user, RoleChecker

router = APIRouter(prefix="/users", tags=["Users Departmanı"])



@router.post("/register",response_model=schemas.UserOut)
def register_user(user_in: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_email(db, email=user_in.email)
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Bu e-posta adresi sistemde zaten kayıtlı!"
        )
    return crud.create_user(db, user=user_in)


@router.get("/me",response_model=schemas.UserOut)
def read_user_me(current_user: models.User = Depends(get_current_user)):
    return current_user


@router.get("/",response_model=List[schemas.UserOut])
def read_all_users(
    skip: int=0,
    limit: int=100,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(RoleChecker(["Admin"]))):
    return crud.get_users(db, skip=skip, limit=limit)


@router.delete("/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(RoleChecker(["Admin"])) # 🔒 ASMA KİLİT!
):
    user = crud.get_user(db, user_id=user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Kullanıcı bulunamadı!")
    
    db.delete(user)
    db.commit()
    return {"mesaj": f"{user.email} sistemden başarıyla silindi."}
    