from flask import Flask, jsonify, request
from flask_cors import CORS
import pandas as pd

app = Flask(__name__)
CORS(app)

prices_df = pd.read_csv("../../data/raw/BrentOilPrices.csv")
prices_df["Date"] = pd.to_datetime(prices_df["Date"], format="mixed", dayfirst=False)
events_df = pd.read_csv("../../data/processed/key_events.csv", parse_dates=["date"])

# Replace with your actual PyMC posterior results
change_points = [
    {"date": "2014-11-27", "before_mean": 105.2, "after_mean": 61.4, "pct_change": -41.6}
]

@app.route("/api/prices")
def get_prices():
    start = request.args.get("start")
    end = request.args.get("end")
    data = prices_df
    if start:
        data = data[data["Date"] >= start]
    if end:
        data = data[data["Date"] <= end]
    return jsonify(data.to_dict(orient="records"))

@app.route("/api/events")
def get_events():
    return jsonify(events_df.to_dict(orient="records"))

@app.route("/api/changepoints")
def get_changepoints():
    return jsonify(change_points)

if __name__ == "__main__":
    app.run(debug=True, port=5000)