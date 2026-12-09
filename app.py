from flask import Flask, render_template, request, jsonify
import json
import os
from datetime import datetime

app = Flask(__name__)
DATA_FILE = 'data.json'

# Инициализация файла данных
def init_data():
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump({"items": []}, f, ensure_ascii=False, indent=2)

def read_data():
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def write_data(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

init_data()

@app.route('/')
def index():
    return render_template('index.html')

# GET — получить все записи
@app.route('/api/items', methods=['GET'])
def get_items():
    data = read_data()
    return jsonify(data['items'])

# POST — добавить запись
@app.route('/api/items', methods=['POST'])
def add_item():
    payload = request.get_json()
    if not payload or 'name' not in payload:
        return jsonify({"error": "Поле 'name' обязательно"}), 400
    
    data = read_data()
    new_item = {
        "id": int(datetime.now().timestamp() * 1000),
        "name": payload['name'],
        "description": payload.get('description', ''),
        "created_at": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }
    data['items'].append(new_item)
    write_data(data)
    return jsonify(new_item), 201

# PUT — обновить запись
@app.route('/api/items/<int:item_id>', methods=['PUT'])
def update_item(item_id):
    payload = request.get_json()
    data = read_data()
    for item in data['items']:
        if item['id'] == item_id:
            item['name'] = payload.get('name', item['name'])
            item['description'] = payload.get('description', item['description'])
            write_data(data)
            return jsonify(item)
    return jsonify({"error": "Запись не найдена"}), 404

# DELETE — удалить запись
@app.route('/api/items/<int:item_id>', methods=['DELETE'])
def delete_item(item_id):
    data = read_data()
    new_items = [i for i in data['items'] if i['id'] != item_id]
    if len(new_items) == len(data['items']):
        return jsonify({"error": "Запись не найдена"}), 404
    data['items'] = new_items
    write_data(data)
    return jsonify({"message": "Удалено"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)