from playwright.sync_api import sync_playwright, expect
import time

def verify_dashboard(page):
    # Go to the dashboard
    page.goto("http://localhost:5000")

    # Wait for the dashboard to load (Streamlit sometimes takes a moment)
    time.sleep(5)

    # Use a more specific locator to avoid strict mode violations
    expect(page.get_by_test_id("stMainBlockContainer").get_by_text("Dashboard", exact=True)).to_be_visible()

    # Take a screenshot
    page.screenshot(path="/home/jules/verification/dashboard.png", full_page=True)
    print("Dashboard screenshot saved.")

if __name__ == "__main__":
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        # Create a context with a large viewport to see more
        context = browser.new_context(viewport={'width': 1280, 'height': 1200})
        page = context.new_page()
        try:
            verify_dashboard(page)
        except Exception as e:
            print(f"Error: {e}")
            # Still take a screenshot if it fails to see what's wrong
            page.screenshot(path="/home/jules/verification/error.png")
        finally:
            browser.close()
