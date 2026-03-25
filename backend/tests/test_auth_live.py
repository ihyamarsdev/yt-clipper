import requests
import json
import uuid

API_URL = "http://localhost:8000"
email = f"test_{uuid.uuid4().hex[:6]}@example.com"
password = "password123"

# 1. Register
print(f"Registering user: {email}")
resp = requests.post(
    f"{API_URL}/auth/register",
    json={"email": email, "password": password, "name": "Test User"}
)
print("Register response:", resp.status_code, resp.text)
if resp.status_code != 201:
    print("FAILED TO REGISTER")
    exit(1)

# 2. Login
print(f"Logging in user: {email}")
resp_login = requests.post(
    f"{API_URL}/auth/jwt/login",
    data={"username": email, "password": password}
)
print("Login response:", resp_login.status_code, resp_login.text)
if resp_login.status_code != 200:
    print("FAILED TO LOGIN")
    exit(1)

print("SUCCESS")
