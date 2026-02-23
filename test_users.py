import requests

response = requests.get("http://127.0.0.1:8000/api/v1/users/")
print(f"Status Code: {response.status_code}")
if response.status_code == 200:
    print("Users:", response.json())
else:
    print("Error:", response.text)
