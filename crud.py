from sqlalchemy.orm import Session
import models, schemas, security
from fastapi import HTTPException


def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()


def get_user(db: Session, id: int):
    return db.query(models.User).filter(models.User.id == id).first()


def get_users(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.User).offset(skip).limit(limit).all()


def create_user(db: Session, user = schemas.UserCreate):
    hashed_password = security.hash_password(user.password)
    db_user = models.User(email=user.email, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user




def create_asset(db: Session, asset=schemas.AssetCreate):
    db_asset= models.Asset(name=asset.name, symbol=asset.symbol.upper())
    db.add(db_asset)
    db.commit()
    db.refresh(db_asset)
    return db_asset


def get_assets(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Asset).offset(skip).limit(limit).all()


def get_asset_by_symbol(db: Session, symbol: str):
    return db.query(models.Asset).filter(models.Asset.symbol == symbol.upper()).first()




def create_user_wallet(db: Session, wallet: schemas.WalletCreate, user_id: int):
    db_wallet = models.Wallet(title=wallet.title, balance=0.0, owner_id=user_id)
    db.add(db_wallet)
    db.commit()
    db.refresh(db_wallet)
    return db_wallet


def get_wallet(db: Session, wallet_id: int):
    return db.query(models.Wallet).filter(models.Wallet.id == wallet_id).first()



def create_pool(db: Session, pool: schemas.PoolCreate, manager_id: int):
    db_pool = models.Pool(name=pool.name, balance=0.0, manager_id=manager_id)
    db.add(db_pool)
    db.commit()
    db.refresh(db_pool)
    return db_pool


def get_pools(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Pool).offset(skip).limit(limit).all()


def get_pool_by_id(db: Session, pool_id: int):
    return db.query(models.Pool).filter(models.Pool.id == pool_id).first()




def create_transaction(db: Session, transaction: schemas.TransactionCreate):
    asset = get_asset_by_symbol(db, transaction.symbol)
    if not asset:
        raise ValueError("Bu kripto para katalogda tanımlı değil!")

    total_cost = transaction.amount * transaction.price
    if transaction.wallet_id:
        target = db.query(models.Wallet).filter(models.Wallet.id == transaction.wallet_id).first()
        position_filter = (models.Position.wallet_id == transaction.wallet_id)
        new_position_kwargs = {"wallet_id": transaction.wallet_id, "asset_id": asset.id}
    elif transaction.pool_id:
        target = db.query(models.Pool).filter(models.Pool.id == transaction.pool_id).first()
        position_filter = (models.Position.pool_id == transaction.pool_id)
        new_position_kwargs = {"pool_id": transaction.pool_id, "asset_id": asset.id}
    else:
        raise ValueError("İşlem için geçerli bir wallet_id veya pool_id verilmeli!")
    
    if not target:
        raise ValueError("Hedef cüzdan veya havuz bulunamadı!")

    try:
    
        if transaction.type == models.TransactionType.BUY:
            if target.balance < total_cost:
                raise ValueError("Yetersiz nakit bakiye (Usdt)!")
            target.balance -= total_cost
            amount_change = transaction.amount
        else:
            target.balance += total_cost
            amount_change = -transaction.amount

        position = db.query(models.Position).filter(position_filter, models.Position.asset_id == asset.id).first()

        if position:
            position.amount = float(position.amount) + amount_change
            if position.amount < 0:
                raise ValueError("Elinizde satacak kadar kripto varlık pozisyonu yok!")
        else:
            if amount_change < 0:
                raise ValueError("Elinizde olmayan bir varlığı satamazsınız!")
            position = models.Position(**new_position_kwargs, amount=amount_change)
            db.add(position)

        db_tx = models.Transaction(
            symbol=transaction.symbol.upper(),
            type=transaction.type,
            amount=transaction.amount,
            price=transaction.price,
            wallet_id=transaction.wallet_id,
            pool_id=transaction.pool_id
        )
        db.add(db_tx)
        db.commit()
        db.refresh(db_tx)
        return db_tx

    except Exception as e:
        db.rollback()
        raise e




def borsa_olustur(db: Session, borsa_istegi: schemas.BorsaOlustur):
    yeni_borsa = models.Borsa(
        isim=borsa_istegi.isim,
        api_key=borsa_istegi.api_key
    )
    db.add(yeni_borsa)
    db.commit()
    db.refresh(yeni_borsa)
    return yeni_borsa


def fiyat_olustur(db: Session, fiyat_istegi: schemas.FiyatOlustur):
    yeni_fiyat = models.FiyatKayit(
        sembol=fiyat_istegi.sembol,
        fiyat=fiyat_istegi.fiyat,
        borsa_id=fiyat_istegi.borsa_id
    )
    db.add(yeni_fiyat)
    db.commit()
    db.refresh(yeni_fiyat)
    return yeni_fiyat


def fiyatlari_getir(db: Session):
    return db.query(models.FiyatKayit).all()


def fiyat_guncelle(db: Session, kayit_id: int, guncelleme_verisi: schemas.FiyatGuncelleme):
    mevcut_kayit = db.query(models.FiyatKayit).filter(models.FiyatKayit.id == kayit_id).first()
    if mevcut_kayit:
        mevcut_kayit.fiyat = guncelleme_verisi.yeni_fiyat
        db.commit()
        db.refresh(mevcut_kayit)
    return mevcut_kayit


def fiyat_sil(db: Session, kayit_id: int):
    silinecek_kayit = db.query(models.FiyatKayit).filter(models.FiyatKayit.id == kayit_id).first()
    if silinecek_kayit:
        db.delete(silinecek_kayit)
        db.commit()
        return True
    return False


def invest_in_pool(db: Session, user_id: int, pool_id: int, amount: float):
    new_investment = models.PoolInvestment(
        user_id=user_id,
        pool_id=pool_id,
        amount=amount
    )
    db.add(new_investment)
    pool = db.query(models.Pool).filter(models.Pool.id == pool_id).first()
    if pool:
        pool.total_capital += amount
        
    db.commit()
    db.refresh(new_investment)
    return new_investment

def execute_pool_trade(db: Session, pool_id: int, manager_id: int, trade: schemas.TradeRequest):

    pool = db.query(models.Pool).filter(models.Pool.id == pool_id).first()
    if not pool or pool.manager_id != manager_id:
        raise HTTPException(status_code=403, detail="Bu havuzda işlem yapma yetkiniz yok!")
    total_value = trade.amount * trade.price
    position = db.query(models.Position).filter(
        models.Position.pool_id == pool_id, 
        models.Position.symbol == trade.symbol
    ).first()

    if trade.side == "BUY":
        if pool.total_capital < total_value:
            raise HTTPException(status_code=400, detail="Havuzda yeterli nakit (USDT) yok!")
        
        pool.total_capital -= total_value 
        
        if position:
            position.amount += trade.amount 
        else:
            new_position = models.Position(pool_id=pool.id, symbol=trade.symbol, amount=trade.amount)
            db.add(new_position)

    elif trade.side == "SELL":
        if not position or position.amount < trade.amount:
            raise HTTPException(status_code=400, detail="Havuzda satacak kadar coin yok!")
            
        position.amount -= trade.amount 
        pool.total_capital += total_value 

    else:
        raise HTTPException(status_code=400, detail="Geçersiz işlem yönü (Sadece BUY/SELL).")

    new_transaction = models.Transaction(
        pool_id=pool.id,
        symbol=trade.symbol,
        side=trade.side,
        amount=trade.amount,
        price=trade.price
    )
    db.add(new_transaction)
    db.commit()
    
    return {"message": f"{trade.side} işlemi başarıyla gerçekleşti!", "kalan_nakit": pool.total_capital}



def execute_wallet_trade(db: Session, user_id: int, trade: schemas.TradeRequest):
    wallet = db.query(models.Wallet).filter(models.Wallet.user_id == user_id).first()
    if not wallet:
        raise HTTPException(status_code=404, detail="Cüzdan bulunamadı!")

    total_value = trade.amount * trade.price

    position = db.query(models.Position).filter(
        models.Position.wallet_id == wallet.id, 
        models.Position.symbol == trade.symbol
    ).first()

    if trade.side == "BUY":
        if wallet.balance < total_value:
            raise HTTPException(status_code=400, detail="Cüzdanda yeterli bakiye yok!")
        wallet.balance -= total_value
        
        if position:
            position.amount += trade.amount
        else:
            new_position = models.Position(wallet_id=wallet.id, symbol=trade.symbol, amount=trade.amount)
            db.add(new_position)

    elif trade.side == "SELL":
        if not position or position.amount < trade.amount:
            raise HTTPException(status_code=400, detail="Satacak kadar coin yok!")
        position.amount -= trade.amount
        wallet.balance += total_value

    else:
        raise HTTPException(status_code=400, detail="Geçersiz işlem yönü.")

    new_transaction = models.Transaction(
        wallet_id=wallet.id,
        symbol=trade.symbol,
        side=trade.side,
        amount=trade.amount,
        price=trade.price
    )
    db.add(new_transaction)
    db.commit()
    
    return {"message": f"Bireysel {trade.side} işlemi başarılı!", "kalan_bakiye": wallet.balance}