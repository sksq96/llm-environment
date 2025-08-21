"""
Flask API for DoorDash Backend
Simple REST API using the existing DoorDash backend
"""

from flask import Flask, jsonify, request, render_template_string
from flask_cors import CORS
from doordash_backend import DoorDashBackend, DoorDashContext, PaymentMethod
import uuid

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend requests

# Initialize backend and sessions
backend = DoorDashBackend()
user_sessions = {}

# Simple HTML template
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>DoorDash - Order Food</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', system-ui, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 800px;
            margin: 0 auto;
            background: white;
            border-radius: 12px;
            box-shadow: 0 8px 32px rgba(0,0,0,0.1);
            overflow: hidden;
        }
        
        .header {
            background: linear-gradient(135deg, #ff416c, #ff4b2b);
            color: white;
            padding: 2rem;
            text-align: center;
        }
        
        .header h1 {
            font-size: 2.5rem;
            margin-bottom: 0.5rem;
        }
        
        .content {
            padding: 2rem;
        }
        
        .restaurant-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 1rem;
            margin: 1rem 0;
        }
        
        .restaurant-card {
            border: 2px solid #e0e0e0;
            border-radius: 8px;
            padding: 1.5rem;
            transition: all 0.2s ease;
            cursor: pointer;
        }
        
        .restaurant-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(0,0,0,0.1);
            border-color: #007bff;
        }
        
        .menu-item {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 1rem;
            margin: 0.5rem 0;
            border: 1px solid #ddd;
            border-radius: 6px;
            background: #f8f9fa;
        }
        
        .btn {
            padding: 0.7rem 1.5rem;
            border: none;
            border-radius: 6px;
            cursor: pointer;
            font-weight: 500;
            transition: all 0.2s ease;
            text-decoration: none;
            display: inline-block;
            margin: 0.2rem;
        }
        
        .btn-primary {
            background: #007bff;
            color: white;
        }
        
        .btn-primary:hover {
            background: #0056b3;
        }
        
        .btn-success {
            background: #28a745;
            color: white;
        }
        
        .btn-success:hover {
            background: #1e7e34;
        }
        
        .btn-back {
            background: #6c757d;
            color: white;
        }
        
        .btn-back:hover {
            background: #545b62;
        }
        
        .cart-summary {
            background: #e3f2fd;
            border: 2px solid #2196f3;
            border-radius: 8px;
            padding: 1rem;
            margin: 1rem 0;
        }
        
        .form-group {
            margin: 1rem 0;
        }
        
        .form-group label {
            display: block;
            margin-bottom: 0.5rem;
            font-weight: 500;
        }
        
        .form-group input {
            width: 100%;
            padding: 0.7rem;
            border: 2px solid #ddd;
            border-radius: 4px;
            font-size: 1rem;
        }
        
        .form-group input:focus {
            outline: none;
            border-color: #007bff;
        }
        
        .hidden {
            display: none;
        }
        
        .loading {
            text-align: center;
            padding: 2rem;
        }
        
        .price {
            font-weight: bold;
            color: #28a745;
            font-size: 1.1rem;
        }
        
        .cart-item {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 0.5rem;
            margin: 0.5rem 0;
            background: white;
            border-radius: 4px;
            border: 1px solid #ddd;
        }
        
        .alert {
            padding: 1rem;
            border-radius: 6px;
            margin: 1rem 0;
        }
        
        .alert-success {
            background: #d4edda;
            border: 1px solid #c3e6cb;
            color: #155724;
        }
        
        .alert-error {
            background: #f8d7da;
            border: 1px solid #f5c6cb;
            color: #721c24;
        }
        
        @media (max-width: 768px) {
            .restaurant-grid {
                grid-template-columns: 1fr;
            }
            
            .menu-item {
                flex-direction: column;
                text-align: center;
            }
            
            .menu-item > div {
                margin: 0.5rem 0;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🍔 DoorDash</h1>
            <p>Delicious food delivered to your door</p>
        </div>
        
        <div class="content">
            <!-- Home Page -->
            <div id="home-page">
                <h2>Available Restaurants</h2>
                <div id="restaurants-grid" class="restaurant-grid">
                    <div class="loading">Loading restaurants...</div>
                </div>
            </div>
            
            <!-- Menu Page -->
            <div id="menu-page" class="hidden">
                <button onclick="showHome()" class="btn btn-back">← Back to Restaurants</button>
                
                <div class="cart-summary">
                    <h3>🛒 Your Cart</h3>
                    <div id="cart-summary">0 items - $0.00</div>
                    <button onclick="showCart()" class="btn btn-primary" id="view-cart-btn" style="display: none">View Cart</button>
                </div>
                
                <h2 id="restaurant-name">Restaurant Menu</h2>
                <div id="menu-items">
                    <div class="loading">Loading menu...</div>
                </div>
            </div>
            
            <!-- Cart Page -->
            <div id="cart-page" class="hidden">
                <button onclick="showCurrentMenu()" class="btn btn-back">← Back to Menu</button>
                
                <h2>🛒 Your Cart</h2>
                <div id="cart-items"></div>
                <div id="cart-total"></div>
                <button onclick="showCheckout()" class="btn btn-success" id="checkout-btn">Proceed to Checkout</button>
            </div>
            
            <!-- Checkout Page -->
            <div id="checkout-page" class="hidden">
                <button onclick="showCart()" class="btn btn-back">← Back to Cart</button>
                
                <h2>💳 Checkout</h2>
                <form id="checkout-form">
                    <div class="form-group">
                        <label>Street Address</label>
                        <input type="text" id="street" required placeholder="123 Main St">
                    </div>
                    <div class="form-group">
                        <label>City</label>
                        <input type="text" id="city" required placeholder="San Francisco">
                    </div>
                    <div class="form-group">
                        <label>State</label>
                        <input type="text" id="state" required placeholder="CA">
                    </div>
                    <div class="form-group">
                        <label>ZIP Code</label>
                        <input type="text" id="zip" required placeholder="94102">
                    </div>
                    <button type="submit" class="btn btn-success">Place Order</button>
                </form>
            </div>
            
            <!-- Order Success Page -->
            <div id="success-page" class="hidden">
                <div class="alert alert-success">
                    <h2>🎉 Order Placed Successfully!</h2>
                    <div id="order-details"></div>
                    <button onclick="showHome()" class="btn btn-primary">Order Again</button>
                </div>
            </div>
        </div>
    </div>

    <script>
        let sessionId = '';
        let currentRestaurant = null;
        let cart = { items: [], item_count: 0, estimated_total: 0 };
        
        // Helper function to log API calls
        function logApiCall(method, url, requestData = null, response = null) {
            console.group(`🌐 API Call: ${method} ${url}`);
            if (requestData) {
                console.log('📤 Request Data:', requestData);
            }
            if (response) {
                console.log('📥 Response:', response);
            }
            console.log('⏰ Timestamp:', new Date().toLocaleTimeString());
            console.groupEnd();
        }
        
        // Initialize app
        async function init() {
            try {
                console.log('🚀 Initializing DoorDash App...');
                
                const response = await fetch('/api/session', { method: 'POST' });
                const data = await response.json();
                
                logApiCall('POST', '/api/session', null, data);
                
                sessionId = data.session_id;
                console.log('✅ Session created:', sessionId);
                
                loadRestaurants();
            } catch (error) {
                console.error('❌ Error initializing:', error);
            }
        }
        
        // Load restaurants
        async function loadRestaurants() {
            try {
                console.log('📋 Loading restaurants...');
                
                const response = await fetch('/api/restaurants');
                const restaurants = await response.json();
                
                logApiCall('GET', '/api/restaurants', null, restaurants);
                
                const grid = document.getElementById('restaurants-grid');
                grid.innerHTML = restaurants.map(restaurant => `
                    <div class="restaurant-card" onclick="showMenu('${restaurant.id}')">
                        <h3>${restaurant.name}</h3>
                        <p>🍽️ ${restaurant.cuisine_type} • ⭐ ${restaurant.rating}/5</p>
                        <p>🚚 ${restaurant.delivery_time_minutes} min • $${restaurant.delivery_fee} delivery</p>
                        <p>Minimum order: $${restaurant.minimum_order}</p>
                    </div>
                `).join('');
                
                console.log('✅ Loaded', restaurants.length, 'restaurants');
            } catch (error) {
                console.error('❌ Error loading restaurants:', error);
            }
        }
        
        // Show menu for restaurant
        async function showMenu(restaurantId) {
            try {
                console.log('🍽️ Loading menu for restaurant:', restaurantId);
                
                const url = `/api/menu/${restaurantId}?session=${sessionId}`;
                const response = await fetch(url);
                const data = await response.json();
                
                logApiCall('GET', url, { restaurantId, sessionId }, data);
                
                currentRestaurant = data.restaurant;
                document.getElementById('restaurant-name').textContent = data.restaurant.name;
                
                const menuDiv = document.getElementById('menu-items');
                const categories = {};
                
                // Group by category
                data.menu.forEach(item => {
                    if (!categories[item.category]) categories[item.category] = [];
                    categories[item.category].push(item);
                });
                
                menuDiv.innerHTML = Object.entries(categories).map(([category, items]) => `
                    <h3>📋 ${category}</h3>
                    ${items.map(item => `
                        <div class="menu-item">
                            <div>
                                <h4>${item.name}</h4>
                                <p style="color: #666; margin: 0.5rem 0">${item.description}</p>
                                <span class="price">$${item.price}</span>
                            </div>
                            <div>
                                <input type="number" value="1" min="1" id="qty-${item.id}" style="width: 60px; margin-right: 10px">
                                <button onclick="addToCart('${item.id}')" class="btn btn-success">Add to Cart</button>
                            </div>
                        </div>
                    `).join('')}
                `).join('');
                
                console.log('✅ Menu loaded with', data.menu.length, 'items');
                updateCartSummary();
                showPage('menu-page');
            } catch (error) {
                console.error('❌ Error loading menu:', error);
            }
        }
        
        // Add item to cart
        async function addToCart(itemId) {
            try {
                const quantity = parseInt(document.getElementById(`qty-${itemId}`).value);
                
                console.log('🛒 Adding item to cart:', itemId, 'quantity:', quantity);
                
                const requestData = {
                    session_id: sessionId,
                    item_id: itemId,
                    quantity: quantity
                };
                
                const response = await fetch('/api/cart/add', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(requestData)
                });
                
                const result = await response.json();
                
                logApiCall('POST', '/api/cart/add', requestData, result);
                
                if (result.success) {
                    console.log('✅ Item added successfully');
                    updateCartSummary();
                } else {
                    console.log('❌ Failed to add item:', result);
                }
            } catch (error) {
                console.error('❌ Error adding to cart:', error);
            }
        }
        
        // Update cart summary
        async function updateCartSummary() {
            try {
                console.log('📊 Updating cart summary...');
                
                const url = `/api/cart?session=${sessionId}`;
                const response = await fetch(url);
                cart = await response.json();
                
                logApiCall('GET', url, { sessionId }, cart);
                
                document.getElementById('cart-summary').textContent = 
                    `${cart.item_count} items - $${cart.estimated_total.toFixed(2)}`;
                
                const viewCartBtn = document.getElementById('view-cart-btn');
                if (cart.item_count > 0) {
                    viewCartBtn.style.display = 'inline-block';
                    console.log('✅ Cart updated:', cart.item_count, 'items, $', cart.estimated_total.toFixed(2));
                } else {
                    viewCartBtn.style.display = 'none';
                    console.log('✅ Cart is empty');
                }
            } catch (error) {
                console.error('❌ Error updating cart:', error);
            }
        }
        
        // Show cart
        function showCart() {
            const cartItems = document.getElementById('cart-items');
            
            if (cart.items.length === 0) {
                cartItems.innerHTML = '<p>Your cart is empty</p>';
                document.getElementById('checkout-btn').style.display = 'none';
            } else {
                cartItems.innerHTML = cart.items.map(item => `
                    <div class="cart-item">
                        <div>
                            <strong>${item.name}</strong> x${item.quantity}
                        </div>
                        <div class="price">$${item.subtotal.toFixed(2)}</div>
                    </div>
                `).join('');
                
                document.getElementById('cart-total').innerHTML = 
                    `<h3>Total: <span class="price">$${cart.estimated_total.toFixed(2)}</span></h3>`;
                
                document.getElementById('checkout-btn').style.display = 'inline-block';
            }
            
            showPage('cart-page');
        }
        
        // Show checkout
        function showCheckout() {
            showPage('checkout-page');
        }
        
        // Place order
        document.getElementById('checkout-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            
            try {
                console.log('💳 Placing order...');
                
                const orderData = {
                    session_id: sessionId,
                    street: document.getElementById('street').value,
                    city: document.getElementById('city').value,
                    state: document.getElementById('state').value,
                    zip_code: document.getElementById('zip').value
                };
                
                const response = await fetch('/api/order/place', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(orderData)
                });
                
                const order = await response.json();
                
                logApiCall('POST', '/api/order/place', orderData, order);
                
                if (order.success) {
                    console.log('✅ Order placed successfully:', order.order.id);
                    
                    document.getElementById('order-details').innerHTML = `
                        <p><strong>Order ID:</strong> ${order.order.id}</p>
                        <p><strong>Restaurant:</strong> ${order.order.restaurant.name}</p>
                        <p><strong>Total:</strong> $${order.order.total.toFixed(2)}</p>
                        <p><strong>Estimated Delivery:</strong> ${new Date(order.order.estimated_delivery).toLocaleTimeString()}</p>
                    `;
                    showPage('success-page');
                } else {
                    console.log('❌ Order failed:', order);
                }
            } catch (error) {
                console.error('❌ Error placing order:', error);
            }
        });
        
        // Navigation functions
        function showPage(pageId) {
            document.querySelectorAll('[id$="-page"]').forEach(page => {
                page.classList.add('hidden');
            });
            document.getElementById(pageId).classList.remove('hidden');
        }
        
        function showHome() {
            showPage('home-page');
            loadRestaurants();
        }
        
        function showCurrentMenu() {
            if (currentRestaurant) {
                showPage('menu-page');
            } else {
                showHome();
            }
        }
        
        // Start app
        init();
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    """Serve the main HTML page"""
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/session', methods=['POST'])
def create_session():
    """Create a new user session"""
    session_id = str(uuid.uuid4())
    user_sessions[session_id] = DoorDashContext(
        user_id=session_id,
        user_name=f"User_{session_id[:8]}"
    )
    return jsonify({"session_id": session_id})

@app.route('/api/restaurants')
def get_restaurants():
    """Get all restaurants"""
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
def get_menu(restaurant_id):
    """Get menu for a restaurant"""
    session_id = request.args.get('session')
    if session_id not in user_sessions:
        return jsonify({"error": "Invalid session"}), 400
    
    context = user_sessions[session_id]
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
            "category": item.category,
            "available": item.available
        } for item in menu]
    })

@app.route('/api/cart/add', methods=['POST'])
def add_to_cart():
    """Add item to cart"""
    data = request.json
    session_id = data.get('session_id')
    
    if session_id not in user_sessions:
        return jsonify({"error": "Invalid session"}), 400
    
    context = user_sessions[session_id]
    backend.add_to_cart(
        context,
        data.get('item_id'),
        data.get('quantity', 1)
    )
    
    return jsonify({"success": True})

@app.route('/api/cart')
def get_cart():
    """Get cart summary"""
    session_id = request.args.get('session')
    if session_id not in user_sessions:
        return jsonify({"error": "Invalid session"}), 400
    
    context = user_sessions[session_id]
    cart = backend.get_cart_summary(context)
    return jsonify(cart)

@app.route('/api/order/place', methods=['POST'])
def place_order():
    """Place an order"""
    data = request.json
    session_id = data.get('session_id')
    
    if session_id not in user_sessions:
        return jsonify({"error": "Invalid session"}), 400
    
    context = user_sessions[session_id]
    
    # Set delivery address
    backend.set_delivery_address(
        context,
        data.get('street'),
        data.get('city'),
        data.get('state'),
        data.get('zip_code')
    )
    
    # Set payment method
    backend.set_payment_method(context, PaymentMethod.CREDIT_CARD)
    
    # Place order
    order = backend.place_order(context)
    
    return jsonify({
        "success": True,
        "order": {
            "id": order.id,
            "restaurant": {
                "name": order.restaurant.name
            },
            "total": order.total,
            "estimated_delivery": order.estimated_delivery.isoformat()
        }
    })

if __name__ == '__main__':
    app.run(debug=True, port=5001)