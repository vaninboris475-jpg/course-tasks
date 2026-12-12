import requests
from flask import Flask

app = Flask(__name__)


@app.route("/cat_get")
def get_cat():
    response = requests.get(
        "https://api.thecatapi.com/v1/images/search",
        timeout=10,
    )
    response.raise_for_status()
    cats = response.json()
    return cats[0].get("url", "") if cats else ""


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=3001)
