import requests

url = "https://jsonplaceholder.typicode.com/users/1"

response = requests.get(url, timeout=10)

print(response.status_code)

data = response.json()

print("Name:", data["name"])
print("Email:", data["email"])
print("Company:", data["company"]["name"])