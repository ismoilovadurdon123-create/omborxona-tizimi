from flask import Flask, jsonify, request

app = Flask(__name__)

stock = {1: 97.0, 2: 100.0}
transactions = []

@app.route('/api/stock/<int:product_id>', methods=['GET'])
def get_stock(product_id):
    qty = stock.get(product_id, 0)
    return jsonify({"product_id": product_id, "quantity": qty})

@app.route('/api/transaction', methods=['POST'])
def record_transaction():
    data = request.json
    pid = int(data["product_id"])
    t_type = data["type"]
    amount = float(data["amount"])
    current = stock.get(pid, 0)

    if t_type == "kirim":
        stock[pid] = current + amount
    elif t_type == "chiqim":
        if current < amount:
            return jsonify({"error": "Omborda yetarli mahsulot yo'q"}), 400
        stock[pid] = current - amount

    tx = {"product_id": pid, "type": t_type, "amount": amount, "balance": stock[pid]}
    transactions.append(tx)
    return jsonify(tx), 201

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5002)
