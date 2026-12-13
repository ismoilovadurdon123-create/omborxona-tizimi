from flask import Flask, jsonify, request

app = Flask(__name__)

products = [
    {"id": 1, "name": "Un", "category": "Oziq-ovqat", "unit": "kg", "min_limit": 5},
    {"id": 2, "name": "Go'sht", "category": "Oziq-ovqat", "unit": "kg", "min_limit": 5}
]

@app.route('/api/products', methods=['GET'])
def get_products():
    return jsonify(products)

@app.route('/api/products', methods=['POST'])
def create_product():
    data = request.json
    new_item = {
        "id": len(products) + 1,
        "name": data["name"],
        "category": data.get("category", "Umumiy"),
        "unit": data.get("unit", "dona"),
        "min_limit": float(data.get("min_limit", 5))
    }
    products.append(new_item)
    return jsonify(new_item), 201

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001)
