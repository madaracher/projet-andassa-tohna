"""Small in-memory imitation of Supabase Auth, used only by the browser tests.

It lets the tests run without a real Supabase project, a real inbox or a Google account.
"""
import json
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlencode, urlparse


class State:
    def reset(self):
        self.users = {}      # email -> user
        self.passwords = {}  # email -> password
        self.confirmed = set()
        self.tokens = {}     # access token -> email
        self.links = {}      # email -> last link "sent" by email
        self.events = []
        self.google_refused = False

    __init__ = reset

    def add_user(self, email, password, name, confirmed=True, provider="email"):
        user = {
            "id": str(uuid.uuid4()),
            "email": email,
            "identities": [{"provider": provider}],
            "user_metadata": {"full_name": name},
            "app_metadata": {"provider": provider},
        }
        self.users[email] = user
        self.passwords[email] = password
        if confirmed:
            self.confirmed.add(email)
        return user

    def new_token(self, email):
        token = uuid.uuid4().hex
        self.tokens[token] = email
        return token


state = State()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send(self, status, data=None):
        body = b"" if data is None else json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def handle_request(self):
        url = urlparse(self.path)
        query = {k: v[0] for k, v in parse_qs(url.query).items()}
        length = int(self.headers.get("Content-Length") or 0)
        body = json.loads(self.rfile.read(length)) if length else {}
        token = self.headers.get("Authorization", "").replace("Bearer ", "")
        email = state.tokens.get(token)
        route = (self.command, url.path)

        if route == ("POST", "/auth/v1/signup"):
            if body["email"] in state.users:
                return self.send(200, {"id": "hidden", "identities": []})
            user = state.add_user(body["email"], body["password"], body["data"]["full_name"], confirmed=False)
            link = {"access_token": state.new_token(body["email"]), "type": "signup"}
            state.links[body["email"]] = query["redirect_to"] + "#" + urlencode(link)
            return self.send(200, user)

        if route == ("POST", "/auth/v1/token"):
            address = body["email"]
            if state.passwords.get(address) != body["password"]:
                return self.send(400, {"error_code": "invalid_credentials", "msg": "Invalid login credentials"})
            if address not in state.confirmed:
                return self.send(400, {"error_code": "email_not_confirmed", "msg": "Email not confirmed"})
            return self.send(200, {
                "access_token": state.new_token(address), "refresh_token": "r", "expires_in": 3600,
                "expires_at": int(time.time()) + 3600, "user": state.users[address],
            })

        if route == ("POST", "/auth/v1/recover"):
            if body["email"] in state.users:
                link = {"access_token": state.new_token(body["email"]), "type": "recovery"}
                state.links[body["email"]] = query["redirect_to"] + "#" + urlencode(link)
            return self.send(200, {})

        if route == ("GET", "/auth/v1/authorize"):
            if state.google_refused:
                result = {"error": "access_denied", "error_description": "User refused"}
            else:
                address = "google.user@example.com"
                if address not in state.users:
                    state.add_user(address, None, "Google User", provider="google")
                result = {"access_token": state.new_token(address), "refresh_token": "r", "expires_in": 3600}
            self.send_response(302)
            self.send_header("Location", query["redirect_to"] + "#" + urlencode(result))
            self.send_header("Content-Length", "0")
            return self.end_headers()

        if route == ("GET", "/rest/v1/profiles"):
            return self.send(200, [])
        if route == ("POST", "/rest/v1/auth_events"):
            state.events.append(body["event_type"])
            return self.send(201)

        # The routes below need a valid session
        if not email:
            return self.send(401, {"msg": "invalid JWT"})
        if route == ("GET", "/auth/v1/user"):
            return self.send(200, state.users[email])
        if route == ("PUT", "/auth/v1/user"):
            if state.passwords[email] == body["password"]:
                return self.send(422, {"error_code": "same_password", "msg": "same"})
            state.passwords[email] = body["password"]
            del state.tokens[token]  # single-use link
            return self.send(200, state.users[email])
        if route == ("POST", "/auth/v1/logout"):
            del state.tokens[token]
            return self.send(204)
        return self.send(404, {"msg": f"not imitated: {route}"})

    do_GET = do_POST = do_PUT = handle_request


def start(port):
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    return server
