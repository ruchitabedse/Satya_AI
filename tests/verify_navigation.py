from playwright.sync_api import sync_playwright
import os
import time

def run_navigation_verification(page):
    # Go directly to the URL with the query parameter
    print("Navigating to Main Owner Guide via URL...")
    page.goto("http://localhost:5000/?page=Main+Owner+Guide", wait_until="networkidle")
    page.wait_for_timeout(5000)

    # Take screenshot
    page.screenshot(path="/home/jules/verification/screenshots/main_owner_direct.png")

    # Verify we are on the right page by checking the header
    header = page.locator(".hero-header").inner_text()
    print(f"Current Page Header: {header}")

    if "Main Owner Setup" in header:
        print("SUCCESS: Navigated to Main Owner Setup page via URL parameter.")
    else:
        print(f"URL: {page.url}")
        print(f"FAILURE: Unexpected header: {header}")

if __name__ == "__main__":
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            record_video_dir="/home/jules/verification/videos"
        )
        page = context.new_page()
        try:
            run_navigation_verification(page)
        finally:
            context.close()
            browser.close()
