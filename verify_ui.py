import asyncio
from playwright.async_api import async_playwright
import os
import subprocess
import time

async def run_verification():
    # Start Streamlit in the background
    proc = subprocess.Popen(
        ["uv", "run", "streamlit", "run", "app.py", "--server.port", "8501", "--server.headless", "true"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )

    # Wait for Streamlit to start
    time.sleep(15)

    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch()
            page = await browser.new_page()

            # 1. Verify Dashboard and Promo Cards
            print("Checking Dashboard...")
            await page.goto("http://localhost:8501")
            await page.wait_for_selector("text=Dashboard", timeout=20000)

            # Check Hero Card
            hero_card = page.locator(".hero-card")
            await hero_card.wait_for()
            print("Hero card found.")

            # Check ARIA attributes
            role = await hero_card.get_attribute("role")
            aria_label = await hero_card.get_attribute("aria-label")
            print(f"Hero card role: {role}, aria-label: {aria_label}")

            # Take screenshot of Dashboard
            await page.screenshot(path="dashboard_verification.png")
            print("Dashboard screenshot saved.")

            # 2. Navigate to Main Owner page DIRECTLY to ensure it works
            print("Navigating to Main Owner page via URL...")
            await page.goto("http://localhost:8501/?page=Main+Owner")
            await page.wait_for_selector("text=Main Owner Setup", timeout=20000)
            print("Main Owner page loaded via URL.")

            # Verify Value Proposition (partial match)
            # Use inner_text to verify
            content = await page.content()
            if "Take command of your AI workforce" in content:
                print("Value proposition found in page content.")
            else:
                print("Value proposition NOT found in page content.")
                # Print some content for debugging
                # print(content[:1000])

            # Verify 3-Step Guide
            if "Access Settings" in content:
                print("Step 1 found.")
            if "Designate Identity" in content:
                print("Step 2 found.")
            if "Confirm & Lock" in content:
                print("Step 3 found.")

            # Take screenshot of Main Owner page
            await page.screenshot(path="main_owner_verification.png")
            print("Main Owner page screenshot saved.")

            # 3. Check FAQ
            if "What is a Main Owner?" in content:
                print("FAQ found.")

            # 4. Check Finalize Setup button
            finalize_btn = page.locator("button:has-text('Finalize Setup')")
            btn_count = await finalize_btn.count()
            if btn_count > 0:
                print(f"Finalize Setup button found ({btn_count}).")
            else:
                print("Finalize Setup button NOT found.")

            await browser.close()
            print("Verification completed.")

    except Exception as e:
        print(f"Error during verification: {e}")
    finally:
        proc.terminate()

if __name__ == "__main__":
    asyncio.run(run_verification())
