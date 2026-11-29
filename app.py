import json
import os
from http.client import HTTPException
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from flask import Flask, render_template, request

API_BASE_URL = os.environ.get("API_BASE_URL", "http://localhost:8080/api/device")

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/device/<path:path>", methods=["GET", "POST"])
def proxy(path):
    url = f"{API_BASE_URL}/{path}"
    if request.query_string:
        url += "?" + request.query_string.decode()

    body = request.get_data() if request.method == "POST" else None
    headers = {"Content-Type": "application/json"} if body else {}
    api_request = Request(url, data=body, method=request.method, headers=headers)

    try:
        with urlopen(api_request, timeout=5) as response:
            return response.read(), response.status, {"Content-Type": "application/json"}
    except HTTPError as error:
        return error.read(), error.code, {"Content-Type": "application/json"}
    except (OSError, HTTPException):
        return json.dumps({"error": "API unavailable"}), 502, {"Content-Type": "application/json"}
