from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy import Column,Integer,String
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from fastapi import FastAPI, Depends,APIRouter
from pydantic import BaseModel
import asyncio


Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key= True, index=True)
    name = Column(String, index=True)
    email = Column(String, unique=True, index=True)

class UserBase(BaseModel):
    name : str 
    email : str 

class UserCreate(UserBase):
    pass

class UserRead(UserBase):
    id : int 
    class Config:
        orm_mode = True

DATABASE_URL = "sqlite+aiosqlite:///./test.db"
engine = create_async_engine(DATABASE_URL, echo = True)
async_session = sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit= True)


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

app = FastAPI()

@app.on_event("startup")
async def on_startup():
    await init_db()

async def get_db():
    async with async_session() as db:
        yield db
        
class MYFastAPI:
    def __init__(self):
        self.router = APIRouter()
        self.router.add_api_route("/users/", self.create_user, methods=["POST"], response_model=UserRead)

    async def create_user(self, user: UserCreate, db: AsyncSession = Depends(get_db)):
        db_user = User(name=user.name, email=user.email)
        db.add(db_user)
        await db.commit()
        await db.refresh(db_user)
        return db_user

my_fastapi = MYFastAPI()
app.include_router(my_fastapi.router)