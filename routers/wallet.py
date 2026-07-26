from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

import models, schemas, crud
from database import get_db
from security import get_current_user


router = APIRouter(prefix="/wallets", tags=["Wallet Departmanı"])


@router.post("/", response_model=schemas.WalletOut)
def create_wallet(
    wallet_in: schemas.WalletCreate, 
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    return crud.create_user_wallet(db, wallet=wallet_in, user_id=current_user.id)

@router.get("/{wallet_id}", response_model=schemas.WalletOut)
def read_wallet_detail(
    wallet_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    db_wallet = crud.get_wallet(db, wallet_id=wallet_id)
    if not db_wallet:
        raise HTTPException(status_code=404, detail="Cüzdan bulunamadı!")
    

    if db_wallet.owner_id != current_user.id and current_user.role != "Admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Bu cüzdan verisi sizin kimlik sinyalinizle eşleşmiyor!"
        )
        
    return db_wallet


@router.post("/trade")
def trade_for_wallet(
    trade_request: schemas.TradeRequest, 
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user) 
):
    return crud.execute_wallet_trade(
        db=db, 
        user_id=current_user.id, 
        trade=trade_request
    )

