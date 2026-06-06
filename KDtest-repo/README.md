# KDtest — News feed image generator

สร้างรูปโพสต์ฟีดข่าว 1080x1080 (รูป + พาดหัวไทย) จากตาราง MySQL `scraping`

## สถาปัตยกรรม
```
n8n (ทุก 10 นาที) -> Apify scrape Soompi -> upsert `scraping` (CREATED)
                  -> แปลไทย: เติม th_highlight, th_title -> status TRANSLATED
                  -> ยิง webhook /fire ไป Claude Routine
Routine -> python run_batch.py : สร้างรูป output/{post_id}.jpg -> status READY
n8n     -> หยิบ READY -> โพสต์ Facebook -> status COMPLETED
```

## โครงสร้างรูป (1080x1080)
- รูปต้นฉบับ scale เต็มกว้าง ชิดบน + gradient ขอบล่างกลืนพื้นดำ (ไม่ครอป/ไม่แตก)
- เขียว (`th_highlight`) 1 บรรทัด + ขาว (`th_title`) <=2 บรรทัด ขนาดเท่ากัน auto-fit ไม่ล้น
- ชื่อเพจ "เคแซ่บ" ตัวบางล่างสุด

## schema (เพิ่มคอลัมน์ th_highlight)
```sql
ALTER TABLE scraping ADD COLUMN th_highlight VARCHAR(255) NULL AFTER th_title;
```
status enum: CREATED -> TRANSLATED -> READY -> COMPLETED

## รัน local
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
python test_local.py          # ทดสอบด้วยรูป+ข้อความตัวอย่าง
```

## รันจริง (อ่าน MySQL)
```bash
export DB_HOST=... DB_USER=... DB_PASS=... DB_NAME=...
python run_batch.py
```

## ปรับแต่ง (ใน make_post.py)
- `BASE_FONT` ขนาด font สูงสุด, `MIN_SCALE` ขีดหดต่ำสุด
- `GREEN_LINES`/`WHITE_LINES` จำนวนบรรทัดสูงสุดของเขียว/ขาว
- `GRADIENT_H` ความสูงไล่เฉด
- ตำแหน่ง/กรอบข้อความ อยู่ใน text_layer.html (`top`, `width`)

## หมายเหตุ Routine
- สร้าง environment ก่อน (ตั้ง env vars + setup script + เปิด network) แล้วค่อยสร้าง routine
- ไฟล์ใน output/ หายเมื่อ session จบ — ถ้าให้ n8n โพสต์ต่อ ต้องอัปรูปขึ้น storage แล้วเก็บ URL
