import enum
from sqlalchemy import Column, Integer, String, Float, ForeignKey, Table, Enum, DECIMAL, DateTime
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime 

user_asset_association = Table(
    "user_asset",
    Base.metadata,
    Column("user_id", Integer, ForeignKey("users.id")),
    Column("asset_id", Integer, ForeignKey("assets.id"))
)

class UserRole(str, enum.Enum):
    User = "User"
    Manager = "Manager"
    Admin= "Admin"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    
    wallets = relationship("Wallet", back_populates="owner")
    pools = relationship("Pool", back_populates="manager")

    followed_assets = relationship("Asset", secondary=user_asset_association, back_populates="followers")
    role = Column(Enum(UserRole), default=UserRole.User)
    investments = relationship("PoolInvestment", back_populates="user")

class Wallet(Base):
    __tablename__ = "wallets"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True) # Örn: "Kripto Cüzdanım", "Borsa İstanbul"
    balance = Column(DECIMAL(20, 8), default=0)
    owner_id = Column(Integer, ForeignKey("users.id"), unique=True)
    
    owner = relationship("User", back_populates="wallets")
    transactions= relationship("Transaction", back_populates = "wallet")
    positions = relationship("Position", back_populates="wallet")

class Pool(Base):
    __tablename__ = "pools"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    manager_id = Column(Integer, ForeignKey("users.id"))
    balance = Column(DECIMAL(20,8), default=0)
    
    manager=relationship("User", back_populates="pools")
    transactions= relationship("Transaction", back_populates = "pool")
    positions = relationship("Position", back_populates="pool")
    investors = relationship("PoolInvestment", back_populates="pool")


class TransactionType(str, enum.Enum):
    Buy="Buy"
    Sell="Sell"

class Transaction(Base):
    __tablename__="transactions"
    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String, index =True)
    type = Column(Enum(TransactionType))
    amount = Column(DECIMAL(20,8))
    timestamp = Column(DateTime, default= datetime.now)
    price = Column(DECIMAL(20,8), nullable= False)

    wallet_id = Column(Integer, ForeignKey("wallets.id"), nullable=True)
    pool_id = Column(Integer, ForeignKey("pools.id"), nullable=True)
    wallet = relationship("Wallet", back_populates="transactions")
    pool = relationship("Pool", back_populates="transactions")



class Borsa(Base):
    __tablename__ = "borsalar"
    
    id = Column(Integer, primary_key=True, index=True)
    isim = Column(String, unique=True, nullable=False)
    api_key = Column(String, nullable=False)
    
    fiyatlar = relationship("FiyatKayit", back_populates="borsa")

class FiyatKayit(Base):
    __tablename__ = "fiyat_kayitlari"
    
    id = Column(Integer, primary_key=True, index=True)
    sembol = Column(String, nullable=False)
    fiyat = Column(Float, nullable=False)
    
    borsa_id = Column(Integer, ForeignKey("borsalar.id"))
    borsa = relationship("Borsa", back_populates="fiyatlar")



class Asset(Base):
    __tablename__ = "assets"

    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String, unique=True, index=True) 
    name = Column(String) 

    followers = relationship("User", secondary=user_asset_association, back_populates="followed_assets")
    positions = relationship("Position", back_populates="asset")


class Position(Base):
    __tablename__ = "positions"

    id = Column(Integer, primary_key=True, index=True)
    amount = Column(DECIMAL(20,8), default =0)
    pool_id = Column(Integer, ForeignKey("pools.id"), nullable = True)
    wallet_id = Column(Integer, ForeignKey("wallets.id"), nullable=True)
    asset_id = Column(Integer, ForeignKey("assets.id"), nullable = False)

    pool = relationship("Pool", back_populates="positions")
    asset = relationship("Asset", back_populates="positions")
    wallet = relationship("Wallet", back_populates ="positions")


class PoolInvestment(Base):
    __tablename__ = "pool_investments"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    pool_id = Column(Integer, ForeignKey("pools.id"), nullable=False)
    amount = Column(Float, nullable=False) 
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="investments")
    pool = relationship("Pool", back_populates="investors")