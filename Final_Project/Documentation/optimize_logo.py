"""Trim unused SVG viewBox whitespace without changing the path artwork."""
import base64
import re
from pathlib import Path
from playwright.sync_api import sync_playwright

logo = Path(__file__).resolve().parents[1] / "Website" / "assets" / "images" / "logo.svg"
svg = logo.read_text(encoding="utf-8")
uri = "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()
with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    page = browser.new_page()
    box = page.evaluate("""async uri => {
      const img = new Image(); img.src = uri; await img.decode();
      const c = document.createElement('canvas'); c.width=840; c.height=1188;
      const ctx=c.getContext('2d'); ctx.drawImage(img,0,0,840,1188);
      const data=ctx.getImageData(0,0,840,1188).data;
      let x0=840,y0=1188,x1=0,y1=0;
      for(let y=0;y<1188;y++)for(let x=0;x<840;x++)if(data[(y*840+x)*4+3]>8){x0=Math.min(x0,x);y0=Math.min(y0,y);x1=Math.max(x1,x);y1=Math.max(y1,y);}
      return [x0,y0,x1,y1];
    }""", uri)
    browser.close()
assert box[2] > box[0] and box[3] > box[1], box
x0,y0,x1,y1 = [v/4 for v in box]
side = max(x1-x0,y1-y0)+6
cx,cy = (x0+x1)/2,(y0+y1)/2
view = f"{cx-side/2:.2f} {cy-side/2:.2f} {side:.2f} {side:.2f}"
svg = re.sub(r'width="210mm" height="297mm" viewBox="0 0 210 297"', f'width="64" height="64" viewBox="{view}"', svg, count=1)
assert f'viewBox="{view}"' in svg
logo.write_text(svg, encoding="utf-8")
print("New viewBox:", view)
