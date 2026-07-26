from pydantic import BaseModel, Field
from typing import List, Optional
from models import UserRole
from models import TransactionType
from datetime import datetime

class UserBase(BaseModel):
    email: str

class UserCreate(UserBase):
    password: str 

class UserOut(UserBase):
    id: int
    role : UserRole
    wallets: list["WalletOut"] = []
    followed_assets: List["AssetOut"] = []
    pools: List["PoolOut"] =[]

    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    email: str
    password: str




class WalletBase(BaseModel):
    title: str
    balance: int = 0

class WalletCreate(WalletBase):
    pass

class WalletOut(WalletBase):
    id: int
    owner_id: int 
    balance : float
    positions: List["PositionOut"] = []
    transactions : List["TransactionOut"] = []

    class Config:
        from_attributes = True 



class AssetBase(BaseModel):
    symbol: str  
    name: str

class AssetCreate(AssetBase):
    pass

class AssetOut(AssetBase):
    id: int

    class Config:
        from_attributes = True # SQLAlchemy objesini okuyabilmesi için!
       




class BorsaOlustur(BaseModel):
    isim: str
    api_key: str

class BorsaCikis(BaseModel):
    id: int
    isim: str

    class Config:
        from_attributes = True 




class FiyatOlustur(BaseModel):
    sembol: str
    fiyat: float
    borsa_id: int

class FiyatGuncelleme(BaseModel):
    yeni_fiyat: float

class FiyatCikis(BaseModel):
    id: int
    sembol: str
    fiyat: float
    borsa_id: int

    class Config:
        from_attributes = True



class PositionOut(BaseModel):
    id : int
    asset_id : int
    amount : float
    
    class Config:
        from_attributes = True
    
class TransactionBase(BaseModel):
    symbol : str
    type : TransactionType
    price : float
    amount: float

class TransactionCreate(TransactionBase):
    wallet_id : Optional[int] = None
    pool_id : Optional[int] = None

class TransactionOut(TransactionBase):
    id : int
    timestamp : datetime
    wallet_id : Optional[int] = None
    pool_id : Optional[int] = None

    class Config:
        from_attributes = True



class PoolBase(BaseModel):
    name : str

class PoolCreate(PoolBase):
    pass

class PoolOut(PoolBase):
    id : int
    manager_id :int
    balance: float
    positions: List[PositionOut] = []
    transactions: List[TransactionOut] = [] 

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str



class InvestorOut(BaseModel):
    id: int
    user_id: int
    amount: float
    created_at: datetime

    class Config:
        from_attributes = True

class PoolDetailOut(BaseModel):
    id: int
    name: str
    total_capital: float
    manager_id: int
    investors: List[InvestorOut] = []

    class Config:
        from_attributes = True



class TradeRequest(BaseModel):
    symbol: str = Field(..., example="BTC")
    side: str = Field(..., example="BUY")
    amount: float = Field(..., gt=0, example=0.5)
    price: float = Field(..., gt=0, example=65000.0)


UserOut.model_rebuild()
WalletOut.model_rebuild()
PoolOut.model_rebuild()