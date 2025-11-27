AIE321 Mini Project — Real Estate Data Pipeline
📌 1. วิธีรันโปรเจค (Setup & Run)
1) Start PostgreSQL ด้วย Docker
docker-compose up -d

2) ลง dependencies
pip install -r requirements.txt

3) รัน ETL Pipeline

ลำดับการรัน:

python ingest.py
python transform.py
python publish.py


คำอธิบาย:

ingest.py → โหลดข้อมูลดิบจาก CSV → ลง PostgreSQL (raw_realtor)

transform.py → ทำความสะอาด & กรองข้อมูล → สร้างตาราง realtor_cleaned

publish.py → สร้างตารางสรุป KPI → ส่งขึ้น Google Sheets เพื่อใช้ใน Looker Studio

⚠️ ข้อห้ามสำคัญ: ห้าม commit ไฟล์ credentials.json เด็ดขาด
ให้ใส่ไว้ใน .gitignore เช่น:

credentials.json

📌 2. โครงสร้างไฟล์โปรเจค
ingest.py
transform.py
publish.py
run_pipeline.py   (optional)
docker-compose.yml
requirements.txt
README.md
.gitignore        (ต้องมี credentials.json อยู่ในนี้)

📌 3. วิธีเชื่อม Looker Studio

เปิด Google Sheets ที่ publish.py อัปโหลดข้อมูลไว้

กด Create → Report

เลือก Google Sheets เป็น Data Source

ตั้งสิทธิ์เป็น “Anyone with the link can view”

สร้าง Dashboard ตาม KPI ที่เตรียมไว้

📌 4. หมายเหตุ

Pipeline รองรับข้อมูลจำนวนมาก

ตัว Dashboard แสดงทั้งค่าเฉลี่ย (Average) และค่ามัธยฐาน (Median)

ใช้ Service Account ในการ push ข้อมูลขึ้น Google Sheets