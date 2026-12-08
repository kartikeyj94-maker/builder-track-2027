import requests

BASE_URL = "https://jsonplaceholder.typicode.com/users"


def fetch_user(user_id):
    url = f"{BASE_URL}/{user_id}"
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    return response.json()


if __name__ == "__main__":
    for user_id in [1, 999, 3]:
        try:
            user = fetch_user(user_id)
            print("Name:", user["name"])
            print("Email:", user["email"])
            print("Company:", user["company"]["name"])
            print()

        except requests.exceptions.HTTPError:
            print(f"Error: User {user_id} could not be retrieved.")

        except requests.exceptions.Timeout:
            print(f"Error: Request for user {user_id} timed out.")

        except requests.exceptions.JSONDecodeError:
            print(f"Error: Invalid JSON for user {user_id}.")

        except requests.exceptions.RequestException:
            print(f"Error: Network failure for user {user_id}.")