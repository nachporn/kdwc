"""
ประกอบโพสต์ฟีดข่าว 1080x1080
  เลเยอร์รูป   : Pillow (scale เต็มกว้าง + gradient + พื้นดำ) -> ไม่แตก
  เลเยอร์ข้อความ: HTML + Playwright + JS
                 เขียว = th_highlight (1 บรรทัด), ขาว = th_title (<=2 บรรทัด)
                 หา font size เดียวที่ใหญ่สุดที่เข้าเงื่อนไขทั้งคู่ -> ขนาดเท่ากัน, responsive, ไม่ล้น
  ประกบ       : Pillow alpha_composite (0,0)
"""
import base64, html, io, pathlib
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

CANVAS = 1080
SCALE_TEXT = 2
GRADIENT_H = 300
GREEN_LINES = 1     # เขียวไม่เกิน 1 บรรทัด
WHITE_LINES = 2     # ขาวไม่เกิน 2 บรรทัด
BASE_FONT = 68      # ขนาด max
MIN_SCALE = 0.5
HERE = pathlib.Path(__file__).parent
FONT = HERE / "fonts"

# หา font size เดียว (ใหญ่สุด) ที่ เขียว<=GL บรรทัด และ ขาว<=WL บรรทัด พร้อมกัน
FIT_JS = """
(cfg) => {
  const g = document.querySelector('.line1');
  const w = document.querySelector('.rest');
  const {B, R, MIN, GL, WL} = cfg;
  for (let s = 1.0; s >= MIN - 1e-9; s -= 0.02) {
    const size = Math.round(B * s), lh = Math.round(size * R);
    g.style.fontSize = size + 'px'; g.style.lineHeight = lh + 'px';
    w.style.fontSize = size + 'px'; w.style.lineHeight = lh + 'px';
    void g.offsetHeight;
    const gl = g.textContent ? Math.round(g.scrollHeight / lh) : 0;
    const wl = w.textContent ? Math.round(w.scrollHeight / lh) : 0;
    if (gl <= GL && wl <= WL) break;
  }
}
"""

# ---------- 1) เลเยอร์รูป ----------
def build_base(photo_path: str) -> Image.Image:
    canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 255))
    photo = Image.open(photo_path).convert("RGBA")
    w, h = photo.size
    new_h = round(h * CANVAS / w)
    photo = photo.resize((CANVAS, new_h), Image.LANCZOS)
    canvas.alpha_composite(photo, (0, 0))
    overlay = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    bottom = min(new_h, CANVAS)
    start = max(0, bottom - GRADIENT_H)
    for y in range(start, bottom):
        a = int(255 * (y - start) / (bottom - start))
        d.line([(0, y), (CANVAS, y)], fill=(0, 0, 0, a))
    return Image.alpha_composite(canvas, overlay)

# ---------- 2) เลเยอร์ข้อความ ----------
def _b64(p): return base64.b64encode((FONT / p).read_bytes()).decode()

def render_text(highlight: str, title: str, page: str) -> Image.Image:
    tpl = (HERE / "text_layer.html").read_text(encoding="utf-8")
    doc = (tpl.replace("__FONT_SEMI__",  _b64("Kanit-SemiBold.ttf"))
              .replace("__FONT_LIGHT__", _b64("Kanit-Light.ttf"))
              .replace("__HIGHLIGHT__", html.escape(highlight))
              .replace("__TITLE__", html.escape(title))
              .replace("__PAGE__",  html.escape(page)))
    cfg = {"B": BASE_FONT, "R": 1.176, "MIN": MIN_SCALE,
           "GL": GREEN_LINES, "WL": WHITE_LINES}
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": CANVAS, "height": CANVAS},
                        device_scale_factor=SCALE_TEXT)
        pg.set_content(doc, wait_until="networkidle")
        pg.evaluate(FIT_JS, cfg)
        png = pg.screenshot(omit_background=True)
        b.close()
    img = Image.open(io.BytesIO(png)).convert("RGBA")
    return img.resize((CANVAS, CANVAS), Image.LANCZOS)

# ---------- 3) ประกอบ ----------
def make_post(photo_path, highlight, title, page, out_path):
    base = build_base(photo_path)
    base.alpha_composite(render_text(highlight, title, page), (0, 0))
    base.convert("RGB").save(out_path, quality=92)
    return out_path

if __name__ == "__main__":
    make_post("source.jpg",
              "ต้นสังกัดของอีชางอุค",
              "ออกแถลงการณ์เกี่ยวกับการตรวจสอบภาษีและบทลงโทษของเขา",
              "เคแซ่บ", "post.jpg")
