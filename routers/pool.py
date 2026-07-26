from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

import models, schemas, crud
from database import get_db
from security import get_current_user, RoleChecker

router = APIRouter(prefix="/pools", tags=["Pool Departmanı"])

@router.post("/", response_model=schemas.PoolOut)
def create_new_pool(
    pool_in: schemas.PoolCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(RoleChecker(["Manager", "Admin"]))
):
    return crud.create_pool(db, pool=pool_in, manager_id=current_user.id)

@router.get("/", response_model=List[schemas.PoolOut])
def list_all_pools(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    return crud.get_pools(db, skip=skip, limit=limit)

@router.get("/{pool_id}", response_model=schemas.PoolOut)
def read_pool_detail(pool_id: int, db: Session = Depends(get_db)):
    db_pool = crud.get_pool_by_id(db, pool_id=pool_id)
    if not db_pool:
        raise HTTPException(status_code=404, detail="Yatırım havuzu bulunamadı!")
    return db_pool


@router.post("/{pool_id}/invest")
def invest_to_pool(
    pool_id: int, 
    amount: float, 
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    return crud.invest_in_pool(db, user_id=current_user.id, pool_id=pool_id, amount=amount)



@router.get("/{pool_id}/investors", response_model=List[schemas.InvestorOut])
def get_pool_investors(
    pool_id: int, 
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    # İsteğe bağlı: Burada sadece Havuzun Manager'ı veya Admin görsün kuralı koyabiliriz
    investments = db.query(models.PoolInvestment).filter(models.PoolInvestment.pool_id == pool_id).all()
    return investments


@router.post("/{pool_id}/trade")
def trade_for_pool(
    pool_id: int, 
    trade_request: schemas.TradeRequest, 
    db: Session = Depends(get_db),
    current_user: models.User = Depends(RoleChecker(["Manager", "Admin"]))
):
    return crud.execute_pool_trade(
        db=db, 
        pool_id=pool_id, 
        manager_id=current_user.id, 
        trade=trade_request
    )