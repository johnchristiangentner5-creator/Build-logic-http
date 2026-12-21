import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

# Cache the item list once when the server starts so we don't spam the official API
ITEMS_URL = "https://tomtom.worldlite.ca/BuildLogic/GetItemsList.php"
items_cache = {}

def load_items():
    global items_cache
    try:
        resp = requests.get(ITEMS_URL, timeout=10)
        resp.raise_for_status()
        items_cache = resp.json()
    except Exception as e:
        print(f"Failed to load items: {e}")

load_items()

@app.route("/lookup", methods=["GET", "POST"])
def lookup_item():
    if not items_cache:
        load_items()

    # Build Logic sends parameters as {"value": "..."} via query string or form data
    item_id = request.values.get("value", "").strip()

    if not item_id:
        return jsonify({"value": "No ID provided"})

    item_data = items_cache.get(item_id)
    if item_data and "name" in item_data:
        return jsonify({"value": item_data["name"]})
    else:
        return jsonify({"value": "Not Found"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
