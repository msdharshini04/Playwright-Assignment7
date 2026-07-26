from playwright.sync_api import Playwright



import json

def createAuthorizedApiContext(playwright, email, password):
    # Step 1: login
    request_context = playwright.request.new_context()

    response = request_context.post(
        "https://api.eventhub.rahulshettyacademy.com/api/auth/login",
        data=json.dumps({
            "email": email,
            "password": password
        }),
        headers={
            "Content-Type": "application/json",
            "Origin": "https://eventhub.rahulshettyacademy.com"   # ✅ IMPORTANT
        }
    )

    assert response.ok, f"Login failed: {response.status} {response.text()}"

    token = response.json()["token"]

    # Step 2: authenticated API context
    apiContext = playwright.request.new_context(
        base_url="https://api.eventhub.rahulshettyacademy.com/api",
        extra_http_headers={
            "authorization": token,
            "Content-Type": "application/json",
            "Origin": "https://eventhub.rahulshettyacademy.com"   # ✅ REQUIRED
        }
    )

    return apiContext, token


def selectBookableEvent(apiContext, minimumSeats: int, token):

    response = apiContext.get(
        "https://api.eventhub.rahulshettyacademy.com/api/events?page=1&limit=12",
        headers={
            "Authorization": f"Bearer {token}",   # ✅ FIXED
            "Content-Type": "application/json",
            "Origin": "https://eventhub.rahulshettyacademy.com"
        }
    )

    print("STATUS:", response.status)
    print("BODY:", response.text())

    assert response.ok, f"Events API failed: {response.status} {response.text()}"

    events = response.json()["data"]

    for event in events:
        if event["availableSeats"] >= minimumSeats:
            return event

    raise Exception("No suitable event found")


import json

import json

def createBooking(apiContext, payload, token):

    response = apiContext.post(
        "https://api.eventhub.rahulshettyacademy.com/api/bookings",
        data=json.dumps(payload),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Origin": "https://eventhub.rahulshettyacademy.com"
        }
    )

    print("BOOKING STATUS:", response.status)
    print("BOOKING BODY:", response.text())

    assert response.ok, f"Booking failed: {response.status} {response.text()}"

    return response.json()



def lookupBookingById(apiContext, booking_id, token):
    response = apiContext.get(
        f"https://api.eventhub.rahulshettyacademy.com/api/bookings/{booking_id}",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )
    return response

def injectTokenBeforeNavigation(page, token):

    # Step 1: go to domain FIRST
    page.goto("https://eventhub.rahulshettyacademy.com")

    # Step 2: set token
    page.evaluate(f"""() => {{
        localStorage.setItem('authToken', '{token}');
    }}""")




def findBookingCardById(page, booking_id):
    return page.locator(f"text=#{booking_id}").locator("..")

def parseCurrency(text: str) -> float:
        return float(text.replace("$", "").replace(",", "").strip())