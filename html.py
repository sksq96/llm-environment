
# HTML Frontend
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>DoorDash Simple</title>
    <style>
        body { font-family: system-ui; background: linear-gradient(135deg, #667eea, #764ba2); margin: 0; padding: 20px; }
        .container { max-width: 800px; margin: 0 auto; background: white; border-radius: 12px; box-shadow: 0 8px 32px rgba(0,0,0,0.1); overflow: hidden; }
        .header { background: linear-gradient(135deg, #ff416c, #ff4b2b); color: white; padding: 2rem; text-align: center; }
        .content { padding: 2rem; }
        .restaurant { border: 1px solid #ddd; border-radius: 8px; padding: 1.5rem; margin: 1rem 0; cursor: pointer; transition: all 0.2s; }
        .restaurant:hover { transform: translateY(-2px); box-shadow: 0 4px 12px rgba(0,0,0,0.1); }
        .menu-item { display: flex; justify-content: space-between; align-items: center; padding: 1rem; margin: 0.5rem 0; border: 1px solid #ddd; border-radius: 6px; }
        .btn { padding: 0.7rem 1.5rem; border: none; border-radius: 6px; cursor: pointer; margin: 0.2rem; text-decoration: none; display: inline-block; }
        .btn-primary { background: #007bff; color: white; }
        .btn-success { background: #28a745; color: white; }
        .btn-back { background: #6c757d; color: white; }
        .cart-summary { background: #e3f2fd; border: 2px solid #2196f3; border-radius: 8px; padding: 1rem; margin: 1rem 0; }
        .hidden { display: none; }
        input { padding: 0.5rem; border: 2px solid #ddd; border-radius: 4px; margin: 0.5rem; }
        .price { font-weight: bold; color: #28a745; font-size: 1.1rem; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🍔 DoorDash Simple</h1>
        </div>
        
        <div class="content">
            <div id="home-page">
                <h2>Restaurants</h2>
                <div id="restaurants"></div>
            </div>
            
            <div id="menu-page" class="hidden">
                <button onclick="showHome()" class="btn btn-back">← Back</button>
                <div class="cart-summary">
                    <h3>🛒 Cart: <span id="cart-info">0 items - $0.00</span></h3>
                    <button onclick="showCart()" class="btn btn-primary" id="cart-btn" style="display: none">View Cart</button>
                </div>
                <h2 id="restaurant-name"></h2>
                <div id="menu-items"></div>
            </div>
            
            <div id="cart-page" class="hidden">
                <button onclick="goBack()" class="btn btn-back">← Back</button>
                <h2>🛒 Cart</h2>
                <div id="cart-items"></div>
                <button onclick="showCheckout()" class="btn btn-success" id="checkout-btn">Checkout</button>
            </div>
            
            <div id="checkout-page" class="hidden">
                <button onclick="showCart()" class="btn btn-back">← Back</button>
                <h2>💳 Checkout</h2>
                <form onsubmit="placeOrder(event)">
                    <input type="text" id="street" placeholder="Street" required>
                    <input type="text" id="city" placeholder="City" required>
                    <input type="text" id="state" placeholder="State" required>
                    <input type="text" id="zip" placeholder="ZIP" required>
                    <button type="submit" class="btn btn-success">Place Order</button>
                </form>
            </div>
            
            <div id="success-page" class="hidden">
                <h2>🎉 Order Placed!</h2>
                <div id="order-info"></div>
                <button onclick="showHome()" class="btn btn-primary">Order Again</button>
            </div>
        </div>
    </div>

    <script>
        let currentPage = 'home';
        
        // Log all API calls
        async function apiCall(method, url, data = null) {
            console.group(`🌐 ${method} ${url}`);
            if (data) console.log('📤 Request:', data);
            
            try {
                const options = {
                    method,
                    headers: { 'Content-Type': 'application/json' }
                };
                if (data) options.body = JSON.stringify(data);
                
                const response = await fetch(url, options);
                const result = await response.json();
                
                console.log('📥 Response:', result);
                console.log('✅ Status:', response.status);
                console.groupEnd();
                
                return result;
            } catch (error) {
                console.error('❌ Error:', error);
                console.groupEnd();
                throw error;
            }
        }
        
        // Load restaurants
        async function loadRestaurants() {
            const restaurants = await apiCall('GET', '/api/restaurants');
            
            document.getElementById('restaurants').innerHTML = restaurants.map(r => `
                <div class="restaurant" onclick="loadMenu('${r.id}')">
                    <h3>${r.name}</h3>
                    <p>🍽️ ${r.cuisine_type} • ⭐ ${r.rating}/5</p>
                    <p>🚚 ${r.delivery_time_minutes} min • $${r.delivery_fee}</p>
                </div>
            `).join('');
        }
        
        // Load menu
        async function loadMenu(restaurantId) {
            const data = await apiCall('GET', `/api/menu/${restaurantId}`);
            
            document.getElementById('restaurant-name').textContent = data.restaurant.name;
            
            // Group by category
            const categories = {};
            data.menu.forEach(item => {
                if (!categories[item.category]) categories[item.category] = [];
                categories[item.category].push(item);
            });
            
            document.getElementById('menu-items').innerHTML = Object.entries(categories).map(([cat, items]) => `
                <h3>📋 ${cat}</h3>
                ${items.map(item => `
                    <div class="menu-item">
                        <div>
                            <h4>${item.name}</h4>
                            <p>${item.description}</p>
                            <span class="price">$${item.price}</span>
                        </div>
                        <div>
                            <input type="number" value="1" min="1" id="qty-${item.id}" style="width: 60px">
                            <button onclick="addToCart('${item.id}')" class="btn btn-success">Add</button>
                        </div>
                    </div>
                `).join('')}
            `).join('');
            
            updateCart();
            showPage('menu-page');
        }
        
        // Add to cart
        async function addToCart(itemId) {
            const quantity = parseInt(document.getElementById('qty-' + itemId).value);
            const result = await apiCall('POST', '/api/cart/add', { item_id: itemId, quantity });
            
            if (result.success) {
                updateCart();
            }
        }
        
        // Update cart display
        async function updateCart() {
            const cart = await apiCall('GET', '/api/cart');
            
            document.getElementById('cart-info').textContent = 
                `${cart.item_count} items - $${cart.estimated_total.toFixed(2)}`;
            
            const cartBtn = document.getElementById('cart-btn');
            cartBtn.style.display = cart.item_count > 0 ? 'inline-block' : 'none';
        }
        
        // Show cart
        async function showCart() {
            const cart = await apiCall('GET', '/api/cart');
            
            if (cart.items.length === 0) {
                document.getElementById('cart-items').innerHTML = '<p>Cart is empty</p>';
                document.getElementById('checkout-btn').style.display = 'none';
            } else {
                document.getElementById('cart-items').innerHTML = 
                    cart.items.map(item => `
                        <div style="display: flex; justify-content: space-between; padding: 10px; border-bottom: 1px solid #eee">
                            <span>${item.name} x${item.quantity}</span>
                            <span class="price">$${item.subtotal.toFixed(2)}</span>
                        </div>
                    `).join('') + 
                    `<div style="text-align: right; padding: 10px; font-size: 1.2em">
                        <strong>Total: $${cart.estimated_total.toFixed(2)}</strong>
                    </div>`;
                
                document.getElementById('checkout-btn').style.display = 'inline-block';
            }
            
            showPage('cart-page');
        }
        
        // Place order
        async function placeOrder(event) {
            event.preventDefault();
            
            const orderData = {
                street: document.getElementById('street').value,
                city: document.getElementById('city').value,
                state: document.getElementById('state').value,
                zip_code: document.getElementById('zip').value
            };
            
            const result = await apiCall('POST', '/api/order', orderData);
            
            if (result.success) {
                document.getElementById('order-info').innerHTML = `
                    <p><strong>Order ID:</strong> ${result.order.id}</p>
                    <p><strong>Total:</strong> $${result.order.total.toFixed(2)}</p>
                    <p><strong>ETA:</strong> ${new Date(result.order.estimated_delivery).toLocaleTimeString()}</p>
                `;
                showPage('success-page');
            }
        }
        
        // Navigation
        function showPage(pageId) {
            document.querySelectorAll('[id$="-page"]').forEach(p => p.classList.add('hidden'));
            document.getElementById(pageId).classList.remove('hidden');
            currentPage = pageId.replace('-page', '');
        }
        
        function showHome() { 
            showPage('home-page'); 
            loadRestaurants(); 
        }
        
        function showCheckout() { 
            showPage('checkout-page'); 
        }
        
        function goBack() {
            if (currentPage === 'cart') showPage('menu-page');
            else showHome();
        }
        
        // Initialize
        loadRestaurants();
    </script>
</body>
</html>
"""
