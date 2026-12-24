import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer

TOKEN = os.environ["MOCK_CRM_TOKEN"]


class CRMHandler(BaseHTTPRequestHandler):

    def send_json(self, status, data):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def authenticated(self):
        return (
            self.headers.get("Authorization")
            == f"Bearer {TOKEN}"
        )

    def do_GET(self):
        if not self.authenticated():
            return self.send_json(401, {"error": "Unauthorized"})

        if self.path == "/contacts/1":
            return self.send_json(200, {
                "id": 1,
                "firstname": "Priya",
                "lastname": "Sharma",
                "email": "priya@example.com"
            })

        self.send_json(404, {"error": "Contact not found"})

    def do_POST(self):
        if not self.authenticated():
            return self.send_json(401, {"error": "Unauthorized"})

        if self.path != "/contacts":
            return self.send_json(404, {"error": "Not found"})

        try:
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length))
        except (ValueError, UnicodeDecodeError):
            return self.send_json(400, {"error": "Invalid JSON"})

        if not isinstance(body, dict):
            return self.send_json(400, {"error": "Invalid payload"})

        email = body.get("email")

        if not isinstance(email, str) or "@" not in email:
            return self.send_json(400, {"error": "Valid email required"})

        self.send_json(201, {**body, "id": 101})


if __name__ == "__main__":
    print("Mock CRM API running at http://127.0.0.1:8001")
    HTTPServer(("127.0.0.1", 8001), CRMHandler).serve_forever()