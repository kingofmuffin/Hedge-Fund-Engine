from datetime import timedelta
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

import models, schemas, crud, security
from database import engine, get_db

from routers import user,wallet, pool, transaction, market



app = FastAPI(
    title="Finans Motoru", 
    version="1.0.0",
)

app.include_router(user.router)
app.include_router(wallet.router)
app.include_router(pool.router)
app.include_router(transaction.router)
app.include_router(market.router)


@app.get("/", tags=["Sistem Kontrolü"])
def root():
    return {"durum": "çevrimiçi", "mesaj": "Finans Motoru Aktif!"}


@app.post("/login", response_model=schemas.Token, tags=["Kimlik Doğrulama"])
def login_for_access_token(
    # OAuth2PasswordRequestForm standart bir form yapısıdır. 
    # Formdan gelen e-posta bilgisini zorunlu olarak 'username' alanında taşır.
    form_data: OAuth2PasswordRequestForm = Depends(), 
    db: Session = Depends(get_db)
):
    # Aşama A: Kullanıcıyı e-posta (username) filtresiyle veritabanında ara
    db_user = crud.get_user_by_email(db, email=form_data.username)
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Hatalı e-posta veya şifre sinyali!",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Aşama B: Klavyeden girilen ham şifre ile diske kazınmış Bcrypt hash'ini doğrula
    # (Not: crud.py içinde şimdilik 'fake_hashed_password' bıraktığımız için login testinde 
    # şifrenin sonuna 'notsecure' ekleyerek doğrulayacaktır. Haftaya Bcrypt'i crud'a tam bağlayacağız!)
    if not security.verify_password(form_data.password, db_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Hatalı e-posta veya şifre sinyali!",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Aşama C: Sinyaller uyuştu! Kullanıcı ID'sini ve Rütbesini (Role) JWT içerisine göm
    access_token_expires = timedelta(minutes=security.ACCESS_TOKEN_EXPIRE_MINUTES)
    token_sinyali = security.create_access_token(
        data={"sub": str(db_user.id), "role": db_user.role}, 
        expires_delta=access_token_expires
    )

    return {"access_token": token_sinyali, "token_type": "bearer"}


if __name__ == "__main__":
    import uvicorn
    models.Base.metadata.create_all(bind=engine)
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)