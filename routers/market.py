from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

import schemas, crud, models
from database import get_db
from security import RoleChecker

router = APIRouter(prefix="/market", tags=["Piyasa ve Veri Besleme"])


@router.post("/borsalar")
def create_exchange(
    borsa_istegi: schemas.BorsaOlustur, 
    db: Session = Depends(get_db),
    current_user: models.User = Depends(RoleChecker(["Admin"]))
):
    return crud.borsa_olustur(db, borsa_istegi)



@router.post("/fiyatlar")
def add_price_record(
    fiyat_istegi: schemas.FiyatOlustur,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(RoleChecker(["Admin", "Manager"]))
):
    return crud.fiyat_olustur(db, fiyat_istegi)



@router.get("/fiyatlar")
def get_market_prices(db: Session = Depends(get_db)):
    return crud.fiyatlari_getir(db)



@router.put("/fiyatlar/{kayit_id}")
def update_price(
    kayit_id: int,
    guncelleme_verisi: schemas.FiyatGuncelleme,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(RoleChecker(["Admin"]))
):
    kayit = crud.fiyat_guncelle(db, kayit_id, guncelleme_verisi)
    if not kayit:
        raise HTTPException(status_code=404, detail="Güncellenecek sinyal bulunamadı!")
    return kayit


@router.delete("/fiyatlar/{kayit_id}")
def delete_price(
    kayit_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(RoleChecker(["Admin"]))
):
    basarili_mi = crud.fiyat_sil(db, kayit_id)
    if not basarili_mi:
        raise HTTPException(status_code=404, detail="Silinecek kayıt bulunamadı!")
    return {"mesaj": f"{kayit_id} numaralı fiyat kaydı başarıyla imha edildi."}