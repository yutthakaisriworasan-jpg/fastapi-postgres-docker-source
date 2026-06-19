from fastapi import FastAPI, Depends
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from sqlalchemy.sql import func
from pydantic import BaseModel
import os
import time  # 1. เพิ่มไลบรารีเกี่ยวกับเวลาเข้ามาช่วย

# =====================================================================
# 1. การตั้งค่าเชื่อมต่อฐานข้อมูล (Database Connection - แบบป้องกันระบบพัง)
# =====================================================================
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://de_user:de_password@db:5432/ecommerce_db")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# วนลูปพยายามเชื่อมต่อฐานข้อมูล 5 ครั้ง ถ้าฐานข้อมูลยังเปิดไม่เสร็จ ให้รอรอบละ 3 วินาที
for i in range(5):
    try:
        print(f"กำลังพยายามเชื่อมต่อฐานข้อมูลครั้งที่ {i+1}...")
        # ทดลองเชื่อมต่อจริง
        connection = engine.connect()
        connection.close()
        print("เชื่อมต่อฐานข้อมูลสำเร็จเรียบร้อยแล้ว!")
        break
    except Exception as e:
        if i == 4: # ถ้าครบ 5 ครั้งแล้วยังไม่ได้ ให้พังจริง
            raise e
        print("ฐานข้อมูลยังไม่พร้อม... จะลองใหม่อีกครั้งใน 3 วินาที")
        time.sleep(3)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# =====================================================================
# ส่วนที่ 2, 3, 4 ด้านล่างคงเดิมไว้ได้เลยครับ ไม่ต้องแก้ไขอะไร
# =====================================================================

# =====================================================================
# 2. การออกแบบโครงสร้างตาราง (Database Model / OLTP Schema)
# =====================================================================
# นี่คือส่วนที่ Data Engineer ควรรู้ ตารางนี้จำลองข้อมูลการสั่งซื้อสินค้า (Orders)
class Order(Base):
    __tablename__ = "orders"
    
    id = Column(Integer, primary_key=True, index=True)   # ไอดีธุรกรรม (รันอัตโนมัติ)
    customer_id = Column(Integer, index=True)            # ไอดีลูกค้า
    product_name = Column(String)                        # ชื่อสินค้า
    price = Column(Float)                                # ราคาสินค้า
    quantity = Column(Integer)                           # จำนวนที่สั่งซื้อ
    created_at = Column(DateTime(timezone=True), server_default=func.now()) # เวลาที่เกิดธุรกรรม

# สั่งให้ระบบสร้างตาราง "orders" ใน PostgreSQL ทันทีที่แอปพลิเคชันเริ่มทำงาน
Base.metadata.create_all(bind=engine)

# =====================================================================
# 3. กำหนดรูปแบบการรับข้อมูล (Pydantic Schema)
# =====================================================================
# ทำหน้าที่เป็นกรองและตรวจชนิดข้อมูล (Data Validation) ก่อนจะยอมให้บันทึกลงฐานข้อมูล
class OrderCreate(BaseModel):
    customer_id: int
    product_name: str
    price: float
    quantity: int

# =====================================================================
# 4. สร้างช่องทางเชื่อมต่อ API (FastAPI Routes)
# =====================================================================
app = FastAPI(
    title="E-commerce Transactional Data Source",
    description="ระบบจำลองแหล่งข้อมูลธุรกรรมต้นน้ำสำหรับโปรเจกต์ Data Engineering"
)

# ช่องทางที่ 1: รับข้อมูลการสั่งซื้อใหม่เข้ามา แล้วบันทึกลงตาราง (POST method)
@app.post("/orders/", summary="สร้างข้อมูลการสั่งซื้อใหม่ (จำลองธุรกรรม)")
def create_order(order: OrderCreate, db: Session = Depends(get_db)):
    db_order = Order(
        customer_id=order.customer_id,
        product_name=order.product_name,
        price=order.price,
        quantity=order.quantity
    )
    db.add(db_order)
    db.commit()          # บันทึกข้อมูลลงฐานข้อมูลจริง
    db.refresh(db_order) # อัปเดตข้อมูลล่าสุดกลับมาแสดงผล
    return db_order

# ช่องทางที่ 2: ดึงข้อมูลการสั่งซื้อทั้งหมดออกมาดู (GET method)
@app.get("/orders/", summary="ดึงข้อมูลธุรกรรมทั้งหมด (สำหรับทำ Data Pipeline)")
def read_orders(db: Session = Depends(get_db)):
    return db.query(Order).all()