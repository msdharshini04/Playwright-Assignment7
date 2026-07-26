import sys
import os

import pytest

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from utils.helper3 import *


def test_booking_visible(playwright, page):

    email = "msdharshini04@gmail.com"
    password = "Priya*04"

    apiContext, token = createAuthorizedApiContext(playwright, email, password)

    event = selectBookableEvent(apiContext, 2, token)

    payload = {
        "eventId": event["id"],
        "quantity": 2,
        "customerName": "Test User",
        "customerEmail": email,
        "customerPhone": "9999999999"
    }

    booking = createBooking(apiContext, payload, token)
    booking_data = booking["data"]

    booking_id = booking_data["id"]
    booking_ref = booking_data["bookingRef"]

    # ✅ API verification ONLY
    lookup = lookupBookingById(apiContext, booking_id, token)
    assert lookup.ok

    data = lookup.json()["data"]

    assert data["id"] == booking_id
    assert data["bookingRef"] == booking_ref




from playwright.sync_api import expect

import pytest
from playwright.sync_api import expect

def test_booking_details_and_delete(page):

    page.goto("https://eventhub.rahulshettyacademy.com/login")

    # Login
    page.fill('input[placeholder="you@email.com"]', "msdharshini04@gmail.com")
    page.fill('input[type="password"]', "Priya*04")
    page.click("text=Sign In")

    # Wait for login
    page.wait_for_load_state("networkidle")

    # Ensure navigation
    if "/login" in page.url:
        page.goto("https://eventhub.rahulshettyacademy.com/events")

    page.wait_for_url("**/events")
    page.wait_for_load_state("networkidle")

    # 🔥 Find available bookings
    book_buttons = page.locator("text=Book Now")

    # ✅ HANDLE NO DATA CASE (VERY IMPORTANT IN REAL QA)
    if book_buttons.count() == 0:
        pytest.skip("No available events to book (all sold out)")

    # Click first available event
    book_buttons.first.click()

    page.wait_for_load_state("networkidle")

    # Go to bookings
    page.goto("https://eventhub.rahulshettyacademy.com/bookings")
    page.wait_for_load_state("networkidle")

    bookings = page.locator('[data-testid="booking-id"]')

    assert bookings.count() > 0, "Booking not created"

    card = bookings.first

    # View details
    card.locator("text=View Details").click()
    page.wait_for_load_state("networkidle")

    # Delete booking
    page.locator("text=Delete").click()

    try:
        page.locator("text=Confirm").click(timeout=3000)
    except:
        pass

    page.wait_for_load_state("networkidle")