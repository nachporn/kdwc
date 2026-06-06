"""
ดึงโพสต์ที่แปลแล้วจาก MySQL -> โหลดรูปจาก raw_media -> ประกอบรูป -> เซฟไฟล์ตาม post_id
-> อัปเดต status เป็น 'READY'   *** ข้าม step ลง FB (ให้ n8n ทำ) ***
secret อ่านจาก environment variables
status flow: TRANSLATED --(สคริปต์นี้)--> READY --(n8n ลง FB)--> COMPLETED
"""
import os, re, tempfile, requests, pymysql
from make_post import make_post

PAGE_NAME = "เคแซ่บ"
DB = dict(host=os.environ["DB_HOST"], user=os.environ["DB_USER"],
          password=os.environ["DB_PASS"], database=os.environ["DB_NAME"],
          charset="utf8mb4")

def fetch_pending(conn, limit=20):
    with conn.cursor(pymysql.cursors.DictCursor) as cur:
        cur.execute("SELECT id, post_id, th_highlight, th_title, raw_media "
                    "FROM scraping WHERE status='TRANSLATED' ORDER BY id LIMIT %s", (limit,))
        return cur.fetchall()

def set_ready(conn, row_id):
    with conn.cursor() as cur:
        cur.execute("UPDATE scraping SET status='READY' WHERE id=%s", (row_id,))
    conn.commit()

def media_url(raw_media: str) -> str:
    return (raw_media or "").strip()   # raw_media เป็น URL ตรงๆ

def download(url, dst):
    r = requests.get(url, timeout=30, stream=True); r.raise_for_status()
    if "image" not in r.headers.get("content-type", ""):
        raise ValueError("URL ไม่ใช่รูปภาพ")
    with open(dst, "wb") as f:
        for chunk in r.iter_content(8192): f.write(chunk)
    return dst

def safe_name(post_id: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]", "_", str(post_id))   # กันอักขระแปลกในชื่อไฟล์

def run():
    conn = pymysql.connect(**DB)
    os.makedirs("output", exist_ok=True)
    for row in fetch_pending(conn):
        pid = row["post_id"]
        try:
            url = media_url(row["raw_media"])
            with tempfile.NamedTemporaryFile(suffix=".img", delete=False) as tf:
                src = download(url, tf.name)
            out = f"output/{safe_name(pid)}.jpg"          # ตั้งชื่อไฟล์ตาม post_id
            make_post(src, row.get("th_highlight") or "", row["th_title"] or "", PAGE_NAME, out)
            set_ready(conn, row["id"])                     # สำเร็จแล้วค่อยเลื่อนเป็น READY
            print("ok", pid, out)
        except Exception as e:
            # ปล่อยให้ status คง TRANSLATED ไว้ (รอบหน้าทำซ้ำได้ เพราะไม่มีค่า ERROR ใน enum)
            print("err", pid, e)
    conn.close()

if __name__ == "__main__":
    run()
