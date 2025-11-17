import requests
import time
import json

API_URL = "http://127.0.0.1:8000/predict"

def stream_transactions():
    with open("api/transactions.json", "r") as f:
        data = json.load(f)
    for txn in data:
        response = requests.post(API_URL, json=txn)
        print(response.json())
        time.sleep(2)  # simulate live incoming transactions

if __name__ == "__main__":
    stream_transactions()
