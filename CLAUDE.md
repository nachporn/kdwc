# โปรเจกต์: ตัวสร้างรูปฟีดข่าว (Soompi -> Facebook)

สร้างรูปโพสต์ 1080x1080 จากข่าวที่แปลไทยแล้วในตาราง MySQL `scraping`

## รันงาน
```
python run_batch.py
```
ดึง row ที่ `status='TRANSLATED'` -> โหลดรูปจาก `raw_media` (URL) -> ประกอบรูปด้วย
`make_post()` -> เซฟ `output/{post_id}.jpg` -> อัปเดต `status='READY'`
(ไม่ลง Facebook ในนี้ — ให้ n8n ทำต่อ)

## ไฟล์หลัก
- `make_post.py`   : ประกอบรูป (Pillow เลเยอร์รูป + Playwright/Chromium เลเยอร์ข้อความ)
- `text_layer.html`: template ข้อความ (เขียว=th_highlight 1 บรรทัด, ขาว=th_title <=2 บรรทัด)
- `run_batch.py`   : ตัวรันจริง อ่าน MySQL
- `test_local.py`  : ทดสอบบนเครื่อง ไม่ต้องต่อ DB

## secret (อ่านจาก env เท่านั้น ห้าม commit)
DB_HOST, DB_USER, DB_PASS, DB_NAME

## ต้องมีตอนรัน
- ฟอนต์ใน `fonts/` (Kanit-SemiBold, Kanit-Light)
- Chromium ของ Playwright: `playwright install --with-deps chromium`
- network เข้าถึง: host ของ MySQL, `*.soompi.io` (โหลดรูป)
