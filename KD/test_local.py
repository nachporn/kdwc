"""
ทดสอบ make_post บนเครื่อง local (ไม่ต้องต่อ MySQL)
  python test_local.py
  python test_local.py "<img_url_or_path>" "<highlight เขียว>" "<title ขาว>"
ผลออกมาเป็น test_output.jpg
"""
import sys, tempfile, requests
from make_post import make_post

SAMPLE_URL   = "https://0.soompi.io/wp-content/uploads/2026/06/05194148/Kim-Chaewon.jpeg"
SAMPLE_HIGH  = "ต้นสังกัดของอีชางอุค"
SAMPLE_TITLE = "ออกแถลงการณ์เกี่ยวกับการตรวจสอบภาษีและบทลงโทษของเขา"

def get_image(arg):
    if arg and not arg.startswith("http"):
        return arg
    url = arg or SAMPLE_URL
    dst = tempfile.NamedTemporaryFile(suffix=".jpg", delete=False).name
    r = requests.get(url, timeout=30); r.raise_for_status()
    open(dst, "wb").write(r.content)
    return dst

if __name__ == "__main__":
    img   = get_image(sys.argv[1] if len(sys.argv) > 1 else None)
    high  = sys.argv[2] if len(sys.argv) > 2 else SAMPLE_HIGH
    title = sys.argv[3] if len(sys.argv) > 3 else SAMPLE_TITLE
    print("saved:", make_post(img, high, title, "เคแซ่บ", "test_output.jpg"))
