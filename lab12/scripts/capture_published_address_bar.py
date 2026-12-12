"""Capture the real Chrome window, including the URL bar, without changing page output."""

import ctypes
import time
from pathlib import Path

import pygetwindow as gw
import win32gui
import win32ui
from PIL import Image
from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
URL = "https://zeleni-stezhky-karpat-c1c44e.netlify.app/lab12/#trip-calculator"
OUT = ROOT / "evidence/selfwork/published-address-bar.png"

with sync_playwright() as p:
    browser = p.chromium.launch(
        executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        headless=False,
        args=["--window-size=1400,780", "--window-position=0,0", "--disable-infobars", "--disable-gpu"],
    )
    context = browser.new_context(no_viewport=True)
    page = context.new_page()
    response = page.goto(URL, wait_until="networkidle", timeout=30000)
    total = " ".join(page.locator("#trip-total").inner_text().replace("\xa0", " ").split())
    assert response.status == 200 and total.startswith("2 200,00"), (response.status, total)
    page.evaluate("window.scrollTo(0, document.querySelector('#trip-calculator').offsetTop)")
    page.bring_to_front()
    time.sleep(1)

    title_start = page.title()[:10]
    windows = [w for w in gw.getAllWindows() if title_start in w.title and w.width > 1000 and w.left >= -10]
    assert windows, "Chrome window for the published Lab 12 site was not found"
    hwnd = windows[-1]._hWnd
    left, top, right, bottom = win32gui.GetWindowRect(hwnd)
    width, height = right - left, bottom - top
    dc = win32gui.GetWindowDC(hwnd)
    mfc = win32ui.CreateDCFromHandle(dc)
    saved = mfc.CreateCompatibleDC()
    bitmap = win32ui.CreateBitmap()
    bitmap.CreateCompatibleBitmap(mfc, width, height)
    saved.SelectObject(bitmap)
    try:
        assert ctypes.windll.user32.PrintWindow(hwnd, saved.GetSafeHdc(), 3), "PrintWindow failed"
        Image.frombuffer("RGB", (width, height), bitmap.GetBitmapBits(True), "raw", "BGRX", 0, 1).save(OUT)
    finally:
        win32gui.DeleteObject(bitmap.GetHandle())
        saved.DeleteDC()
        mfc.DeleteDC()
        win32gui.ReleaseDC(hwnd, dc)
        browser.close()

print(OUT)
