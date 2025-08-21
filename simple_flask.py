from flask import Flask, jsonify, request, render_template_string
from flask_cors import CORS
from doordash_backend import DoorDashBackend, DoorDashContext, PaymentMethod
import json
from datetime import datetime
import functools
from html import HTML_TEMPLATE

app = Flask(__name__)
CORS(app)

# Initialize backend with single global context
backend = DoorDashBackend()
context = DoorDashContext(user_id="global_user", user_name="User")

# Logging function
def log_api_call(method, endpoint, request_data, response_data):
    """Log API call to logs.jsonl file"""
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "method": method,
        "endpoint": endpoint,
        "request": request_data,
        "response": response_data
    }
    
    # Append to logs.jsonl file
    with open('logs.jsonl', 'a') as f:
        f.write(json.dumps(log_entry) + '\n')
    
    # Also print to console for debugging
    print(f"\n📝 API LOG: {method} {endpoint}")
    print(f"   Request: {request_data}")
    print(f"   Response: {response_data[:100] if isinstance(response_data, str) else response_data}")

def logged_route(func):
    """Decorator to log API calls"""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        # Get request data
        request_data = None
        if request.method == 'POST':
            request_data = request.json
        elif request.method == 'GET' and request.args:
            request_data = dict(request.args)
        
        # Call the actual function
        response = func(*args, **kwargs)
        
        # Get response data
        if hasattr(response, 'json'):
            response_data = response.json
        else:
            response_data = response
        
        # Log the call
        endpoint = request.path
        log_api_call(request.method, endpoint, request_data, response_data)
        
        return response
    
    return wrapper

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/restaurants')
@logged_route
def get_restaurants():
    restaurants = backend.search_restaurants()
    return jsonify([{
        "id": r.id,
        "name": r.name,
        "cuisine_type": r.cuisine_type,
        "rating": r.rating,
        "delivery_time_minutes": r.delivery_time_minutes,
        "delivery_fee": r.delivery_fee,
        "minimum_order": r.minimum_order
    } for r in restaurants])

@app.route('/api/menu/<restaurant_id>')
@logged_route
def get_menu(restaurant_id):
    backend.select_restaurant(context, restaurant_id)
    menu = backend.get_restaurant_menu(restaurant_id)
    
    return jsonify({
        "restaurant": {
            "id": context.selected_restaurant.id,
            "name": context.selected_restaurant.name,
            "cuisine_type": context.selected_restaurant.cuisine_type,
            "rating": context.selected_restaurant.rating
        },
        "menu": [{
            "id": item.id,
            "name": item.name,
            "description": item.description,
            "price": item.price,
            "category": item.category
        } for item in menu]
    })

@app.route('/api/cart/add', methods=['POST'])
@logged_route
def add_to_cart():
    data = request.json
    backend.add_to_cart(context, data['item_id'], data['quantity'])
    return jsonify({"success": True})

@app.route('/api/cart')
@logged_route
def get_cart():
    return jsonify(backend.get_cart_summary(context))

@app.route('/api/order', methods=['POST'])
@logged_route
def place_order():
    data = request.json
    
    backend.set_delivery_address(
        context, data['street'], data['city'], data['state'], data['zip_code']
    )
    backend.set_payment_method(context, PaymentMethod.CREDIT_CARD)
    order = backend.place_order(context)
    
    return jsonify({
        "success": True,
        "order": {
            "id": order.id,
            "total": order.total,
            "estimated_delivery": order.estimated_delivery.isoformat()
        }
    })

if __name__ == '__main__':
    app.run(debug=True, port=5001)