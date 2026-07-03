import pytest
from playwright.sync_api import Page, expect
import time
import os
import re

# Helper to wait for Streamlit to load
def wait_for_streamlit(page: Page):
    page.wait_for_selector('[data-testid="stAppViewContainer"]', timeout=20000)
    time.sleep(2) # Give it a bit more time for all components to render

def test_main_owner_onboarding_flow(page: Page):
    # 1. Dashboard - Check Hero and Compact Cards
    page.goto("http://localhost:5001")
    wait_for_streamlit(page)

    # Check Hero Card (Dashboard Top)
    hero_card = page.locator(".hero-card")
    expect(hero_card).to_be_visible()

    # Check Compact Card (Dashboard Sidebar)
    compact_card = page.locator(".compact-card")
    expect(compact_card).to_be_visible()

    # Check Mobile Tile (Sidebar)
    mobile_tile = page.locator(".mobile-tile")
    expect(mobile_tile).to_be_visible()

    # 2. Navigation - Use Sidebar Radio to navigate
    # Playwright's get_by_text for Streamlit radio buttons usually works
    page.get_by_text("Main Owner", exact=True).click()
    wait_for_streamlit(page)

    # Verify we are on the Main Owner page by looking for unique text
    expect(page.get_by_text("Main Owner Onboarding")).to_be_visible()

    # 3. Main Owner Page - Check Content
    expect(page.get_by_text("One-liner Value Prop")).to_be_visible()
    expect(page.get_by_text("3-Step Setup Guide")).to_be_visible()
    expect(page.get_by_text("Frequently Asked Questions")).to_be_visible()
    expect(page.get_by_text("What to Expect")).to_be_visible()

    # 4. Action - Finalize Setup
    finalize_btn = page.get_by_role("button", name="Finalize Setup")
    expect(finalize_btn).to_be_visible()
    finalize_btn.click()

    # Check success message
    expect(page.get_by_text("Main Owner setup finalized successfully!")).to_be_visible()

if __name__ == "__main__":
    # This is just for local debugging if needed
    pass
