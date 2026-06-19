# E-commerce Transactional Data Source Simulator

โปรเจกต์จำลองระบบธุรกรรมต้นน้ำ (Upstream Transactional System / OLTP) สำหรับงาน Data Engineering พัฒนาโดยใช้ **FastAPI**, **PostgreSQL** และควบคุมสภาพแวดล้อมทั้งหมดด้วย **Docker Compose**

## 🏗️ Architecture & Component
- **FastAPI:** ทำหน้าที่เป็น REST API รองรับการสร้างข้อมูลธุรกรรมและการเรียกดูข้อมูล (Data Ingestion Endpoint)
- **PostgreSQL:** เป็นฐานข้อมูลเชิงสัมพันธ์ (Relational Database) จำลองระบบจัดเก็บข้อมูลแบบธุรกรรม (OLTP System)
- **Docker Compose:** ช่วยสตรีมไลน์และควบคุมคอนเทนเนอร์ทั้งหมดให้ทำงานร่วมกันได้อย่างเป็นระบบ พร้อมทั้งมีระบบ Retry Logic ป้องกันปัญหา Connection Refused จากการเริ่มรันระบบฐานข้อมูล

## 📂 Project Structure
- **app/main.py:** รวมศูนย์การต่อ Database, Schema และ API Routes ไว้ในไฟล์เดียวเพื่อให้ไล่โค้ดได้ง่าย
- **Dockerfile:** พิมพ์เขียวสำหรับสร้างแอป Python/FastAPI บน Container
- **docker-compose.yml:** ตัวควบคุมตู้คอนเทนเนอร์ให้ทำงานร่วมกันแบบอัตโนมัติ

## 🚀 วิธีการใช้งาน (Getting Started)

1. ทำการ Clone repository นี้ลงเครื่องคอมพิวเตอร์ของคุณ
2. สั่งรันระบบทั้งหมดผ่านคำสั่งเดียว:
```bash
   docker compose up --build
