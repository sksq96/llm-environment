"""
DoorDash Backend Simulation for LLM Agents
Provides a fake DoorDash backend with methods for ordering food
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any
from enum import Enum
from datetime import datetime, timedelta


class OrderStatus(Enum):
    """Enum for order status tracking"""
    INITIATED = "initiated"
    RESTAURANT_CONFIRMED = "restaurant_confirmed"
    PREPARING = "preparing"
    READY_FOR_PICKUP = "ready_for_pickup"
    PICKED_UP = "picked_up"
    OUT_FOR_DELIVERY = "out_for_delivery"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


class PaymentMethod(Enum):
    """Available payment methods"""
    CREDIT_CARD = "credit_card"
    DEBIT_CARD = "debit_card"
    PAYPAL = "paypal"
    CASH = "cash"
    APPLE_PAY = "apple_pay"
    GOOGLE_PAY = "google_pay"


@dataclass
class Address:
    """Address information"""
    street: str
    city: str
    state: str
    zip_code: str
    apartment: Optional[str] = None
    instructions: Optional[str] = None


@dataclass
class MenuItem:
    """Individual menu item"""
    id: str
    name: str
    description: str
    price: float
    category: str
    available: bool = True
    customizations: List[Dict[str, Any]] = field(default_factory=list)


@dataclass
class Restaurant:
    """Restaurant information"""
    id: str
    name: str
    cuisine_type: str
    rating: float
    delivery_time_minutes: int
    delivery_fee: float
    minimum_order: float
    address: Address
    menu: List[MenuItem] = field(default_factory=list)
    hours: Dict[str, str] = field(default_factory=dict)


@dataclass
class CartItem:
    """Item in shopping cart"""
    menu_item: MenuItem
    quantity: int
    customizations: Dict[str, Any] = field(default_factory=dict)
    special_instructions: Optional[str] = None


@dataclass
class Order:
    """Order information"""
    id: str
    user_id: str
    restaurant: Restaurant
    items: List[CartItem]
    delivery_address: Address
    payment_method: PaymentMethod
    status: OrderStatus
    subtotal: float
    tax: float
    delivery_fee: float
    tip: float
    total: float
    created_at: datetime
    estimated_delivery: datetime
    dasher_name: Optional[str] = None
    dasher_phone: Optional[str] = None
    tracking_url: Optional[str] = None


@dataclass
class DoorDashContext:
    """Shared context for DoorDash operations - used by OpenAI agents"""
    user_id: str
    user_name: str
    current_cart: List[CartItem] = field(default_factory=list)
    selected_restaurant: Optional[Restaurant] = None
    delivery_address: Optional[Address] = None
    payment_method: Optional[PaymentMethod] = None
    active_orders: List[Order] = field(default_factory=list)
    order_history: List[Order] = field(default_factory=list)


class DoorDashBackend:
    """
    Fake DoorDash backend for LLM agents to interact with.
    Simulates food ordering operations.
    """
    
    def __init__(self):
        """Initialize the backend with fake data"""
        self.restaurants = self._initialize_restaurants()
        self.orders = {}
        self.users = {}
        self._order_counter = 1000
        
    def _initialize_restaurants(self) -> Dict[str, Restaurant]:
        """Create fake restaurant data"""
        restaurants = {}
        
        # Pizza Place
        pizza_place = Restaurant(
            id="rest_001",
            name="Tony's Pizza Palace",
            cuisine_type="Italian",
            rating=4.5,
            delivery_time_minutes=30,
            delivery_fee=3.99,
            minimum_order=15.00,
            address=Address("123 Main St", "San Francisco", "CA", "94102"),
            menu=[
                MenuItem("item_001", "Margherita Pizza", "Fresh mozzarella, basil, tomato sauce", 
                        16.99, "Pizza", True, 
                        [{"name": "size", "options": ["Small", "Medium", "Large"]}]),
                MenuItem("item_002", "Pepperoni Pizza", "Classic pepperoni with cheese", 
                        18.99, "Pizza", True),
                MenuItem("item_003", "Caesar Salad", "Romaine, parmesan, croutons", 
                        8.99, "Salads", True),
                MenuItem("item_004", "Garlic Bread", "Toasted with garlic butter", 
                        5.99, "Appetizers", True),
            ],
            hours={"monday-sunday": "11:00 AM - 11:00 PM"}
        )
        restaurants["rest_001"] = pizza_place
        
        # Burger Joint
        burger_joint = Restaurant(
            id="rest_002",
            name="Burger Haven",
            cuisine_type="American",
            rating=4.2,
            delivery_time_minutes=25,
            delivery_fee=2.99,
            minimum_order=12.00,
            address=Address("456 Oak Ave", "San Francisco", "CA", "94103"),
            menu=[
                MenuItem("item_005", "Classic Burger", "Beef patty, lettuce, tomato, onion", 
                        12.99, "Burgers", True,
                        [{"name": "cheese", "options": ["No Cheese", "Cheddar", "Swiss"]}]),
                MenuItem("item_006", "Bacon Cheeseburger", "Burger with bacon and cheese", 
                        14.99, "Burgers", True),
                MenuItem("item_007", "French Fries", "Crispy golden fries", 
                        4.99, "Sides", True),
                MenuItem("item_008", "Milkshake", "Vanilla, chocolate, or strawberry", 
                        6.99, "Beverages", True,
                        [{"name": "flavor", "options": ["Vanilla", "Chocolate", "Strawberry"]}]),
            ],
            hours={"monday-sunday": "10:00 AM - 12:00 AM"}
        )
        restaurants["rest_002"] = burger_joint
        
        # Sushi Restaurant
        sushi_place = Restaurant(
            id="rest_003",
            name="Sakura Sushi",
            cuisine_type="Japanese",
            rating=4.7,
            delivery_time_minutes=40,
            delivery_fee=4.99,
            minimum_order=25.00,
            address=Address("789 Pine St", "San Francisco", "CA", "94104"),
            menu=[
                MenuItem("item_009", "California Roll", "Crab, avocado, cucumber", 
                        8.99, "Rolls", True),
                MenuItem("item_010", "Salmon Sashimi", "Fresh salmon, 6 pieces", 
                        12.99, "Sashimi", True),
                MenuItem("item_011", "Tempura Udon", "Noodle soup with tempura", 
                        14.99, "Noodles", True),
                MenuItem("item_012", "Edamame", "Steamed soybeans", 
                        5.99, "Appetizers", True),
            ],
            hours={"monday-sunday": "12:00 PM - 10:00 PM"}
        )
        restaurants["rest_003"] = sushi_place
        
        return restaurants
    
    def search_restaurants(self, query: str = "", cuisine: Optional[str] = None) -> List[Restaurant]:
        """
        Search for restaurants by name or cuisine type
        
        Args:
            query: Search term for restaurant name
            cuisine: Filter by cuisine type
            
        Returns:
            List of matching restaurants
        """
        results = []
        for restaurant in self.restaurants.values():
            if query and query.lower() not in restaurant.name.lower():
                continue
            if cuisine and cuisine.lower() != restaurant.cuisine_type.lower():
                continue
            results.append(restaurant)
        return results
    
    def get_restaurant_menu(self, restaurant_id: str) -> List[MenuItem]:
        """
        Get menu for a specific restaurant
        
        Args:
            restaurant_id: ID of the restaurant
            
        Returns:
            List of menu items
        """
        if restaurant_id not in self.restaurants:
            raise ValueError(f"Restaurant {restaurant_id} not found")
        return self.restaurants[restaurant_id].menu
    
    def add_to_cart(self, context: DoorDashContext, item_id: str, quantity: int = 1,
                   customizations: Optional[Dict[str, Any]] = None,
                   special_instructions: Optional[str] = None) -> bool:
        """
        Add item to user's cart
        
        Args:
            context: Shared context containing cart and user info
            item_id: ID of the menu item
            quantity: Number of items
            customizations: Any customizations
            special_instructions: Special instructions
            
        Returns:
            Success status
        """
        if not context.selected_restaurant:
            raise ValueError("No restaurant selected")
        
        # Find the menu item
        menu_item = None
        for item in context.selected_restaurant.menu:
            if item.id == item_id:
                menu_item = item
                break
        
        if not menu_item:
            raise ValueError(f"Item {item_id} not found in menu")
        
        cart_item = CartItem(
            menu_item=menu_item,
            quantity=quantity,
            customizations=customizations or {},
            special_instructions=special_instructions
        )
        
        context.current_cart.append(cart_item)
        return True
    
    def update_cart_item(self, context: DoorDashContext, item_index: int, 
                        new_quantity: Optional[int] = None,
                        new_customizations: Optional[Dict[str, Any]] = None) -> bool:
        """
        Update item in cart
        
        Args:
            context: Shared context
            item_index: Index of item in cart
            new_quantity: New quantity (removes if 0)
            new_customizations: New customizations
            
        Returns:
            Success status
        """
        if item_index >= len(context.current_cart):
            raise ValueError(f"Invalid cart item index: {item_index}")
        
        if new_quantity is not None:
            if new_quantity == 0:
                context.current_cart.pop(item_index)
            else:
                context.current_cart[item_index].quantity = new_quantity
        
        if new_customizations is not None:
            context.current_cart[item_index].customizations = new_customizations
        
        return True
    
    def clear_cart(self, context: DoorDashContext) -> bool:
        """Clear all items from cart"""
        context.current_cart = []
        return True
    
    def calculate_order_total(self, context: DoorDashContext, tip_percentage: float = 0.15) -> Dict[str, float]:
        """
        Calculate order totals
        
        Args:
            context: Shared context with cart items
            tip_percentage: Tip as percentage of subtotal
            
        Returns:
            Dictionary with subtotal, tax, delivery_fee, tip, and total
        """
        if not context.current_cart:
            raise ValueError("Cart is empty")
        
        if not context.selected_restaurant:
            raise ValueError("No restaurant selected")
        
        subtotal = sum(item.menu_item.price * item.quantity for item in context.current_cart)
        tax = subtotal * 0.0875  # 8.75% tax
        delivery_fee = context.selected_restaurant.delivery_fee
        tip = subtotal * tip_percentage
        total = subtotal + tax + delivery_fee + tip
        
        return {
            "subtotal": round(subtotal, 2),
            "tax": round(tax, 2),
            "delivery_fee": round(delivery_fee, 2),
            "tip": round(tip, 2),
            "total": round(total, 2)
        }
    
    def place_order(self, context: DoorDashContext, tip_percentage: float = 0.15) -> Order:
        """
        Place an order with items in cart
        
        Args:
            context: Shared context with all order information
            tip_percentage: Tip percentage
            
        Returns:
            Created order object
        """
        if not context.current_cart:
            raise ValueError("Cart is empty")
        
        if not context.selected_restaurant:
            raise ValueError("No restaurant selected")
        
        if not context.delivery_address:
            raise ValueError("No delivery address set")
        
        if not context.payment_method:
            raise ValueError("No payment method selected")
        
        # Calculate totals
        totals = self.calculate_order_total(context, tip_percentage)
        
        # Create order
        order_id = f"order_{self._order_counter}"
        self._order_counter += 1
        
        now = datetime.now()
        estimated_delivery = now + timedelta(minutes=context.selected_restaurant.delivery_time_minutes)
        
        order = Order(
            id=order_id,
            user_id=context.user_id,
            restaurant=context.selected_restaurant,
            items=context.current_cart.copy(),
            delivery_address=context.delivery_address,
            payment_method=context.payment_method,
            status=OrderStatus.INITIATED,
            subtotal=totals["subtotal"],
            tax=totals["tax"],
            delivery_fee=totals["delivery_fee"],
            tip=totals["tip"],
            total=totals["total"],
            created_at=now,
            estimated_delivery=estimated_delivery,
            tracking_url=f"https://doordash.fake/track/{order_id}"
        )
        
        # Store order
        self.orders[order_id] = order
        context.active_orders.append(order)
        
        # Clear cart after placing order
        context.current_cart = []
        
        # Simulate order confirmation
        order.status = OrderStatus.RESTAURANT_CONFIRMED
        
        return order
    
    def get_order_status(self, order_id: str) -> Dict[str, Any]:
        """
        Get current status of an order
        
        Args:
            order_id: Order ID
            
        Returns:
            Order status information
        """
        if order_id not in self.orders:
            raise ValueError(f"Order {order_id} not found")
        
        order = self.orders[order_id]
        
        # Simulate order progression
        elapsed = (datetime.now() - order.created_at).total_seconds() / 60
        
        if elapsed > 5 and order.status == OrderStatus.RESTAURANT_CONFIRMED:
            order.status = OrderStatus.PREPARING
        elif elapsed > 15 and order.status == OrderStatus.PREPARING:
            order.status = OrderStatus.READY_FOR_PICKUP
            order.dasher_name = "John D."
            order.dasher_phone = "(555) 123-4567"
        elif elapsed > 20 and order.status == OrderStatus.READY_FOR_PICKUP:
            order.status = OrderStatus.PICKED_UP
        elif elapsed > 25 and order.status == OrderStatus.PICKED_UP:
            order.status = OrderStatus.OUT_FOR_DELIVERY
        elif elapsed > 35 and order.status == OrderStatus.OUT_FOR_DELIVERY:
            order.status = OrderStatus.DELIVERED
        
        return {
            "order_id": order.id,
            "status": order.status.value,
            "restaurant": order.restaurant.name,
            "estimated_delivery": order.estimated_delivery.isoformat(),
            "dasher_name": order.dasher_name,
            "dasher_phone": order.dasher_phone,
            "tracking_url": order.tracking_url
        }
    
    def cancel_order(self, order_id: str, reason: str = "User requested") -> bool:
        """
        Cancel an order
        
        Args:
            order_id: Order to cancel
            reason: Cancellation reason
            
        Returns:
            Success status
        """
        if order_id not in self.orders:
            raise ValueError(f"Order {order_id} not found")
        
        order = self.orders[order_id]
        
        # Can only cancel if not yet picked up
        if order.status in [OrderStatus.PICKED_UP, OrderStatus.OUT_FOR_DELIVERY, OrderStatus.DELIVERED]:
            raise ValueError("Cannot cancel order - already picked up by dasher")
        
        order.status = OrderStatus.CANCELLED
        return True
    
    def get_order_history(self, context: DoorDashContext, limit: int = 10) -> List[Order]:
        """
        Get user's order history
        
        Args:
            context: User context
            limit: Maximum number of orders to return
            
        Returns:
            List of past orders
        """
        all_orders = context.active_orders + context.order_history
        # Sort by created_at descending
        all_orders.sort(key=lambda x: x.created_at, reverse=True)
        return all_orders[:limit]
    
    def set_delivery_address(self, context: DoorDashContext, 
                           street: str, city: str, state: str, zip_code: str,
                           apartment: Optional[str] = None,
                           instructions: Optional[str] = None) -> bool:
        """
        Set delivery address for order
        
        Args:
            context: User context
            street: Street address
            city: City
            state: State
            zip_code: ZIP code
            apartment: Apartment/unit number
            instructions: Delivery instructions
            
        Returns:
            Success status
        """
        context.delivery_address = Address(
            street=street,
            city=city,
            state=state,
            zip_code=zip_code,
            apartment=apartment,
            instructions=instructions
        )
        return True
    
    def set_payment_method(self, context: DoorDashContext, 
                          payment_method: PaymentMethod) -> bool:
        """
        Set payment method for order
        
        Args:
            context: User context
            payment_method: Payment method to use
            
        Returns:
            Success status
        """
        context.payment_method = payment_method
        return True
    
    def select_restaurant(self, context: DoorDashContext, restaurant_id: str) -> bool:
        """
        Select a restaurant for ordering
        
        Args:
            context: User context
            restaurant_id: Restaurant to select
            
        Returns:
            Success status
        """
        if restaurant_id not in self.restaurants:
            raise ValueError(f"Restaurant {restaurant_id} not found")
        
        context.selected_restaurant = self.restaurants[restaurant_id]
        # Clear cart when switching restaurants
        context.current_cart = []
        return True
    
    def get_cart_summary(self, context: DoorDashContext) -> Dict[str, Any]:
        """
        Get summary of current cart
        
        Args:
            context: User context
            
        Returns:
            Cart summary with items and totals
        """
        if not context.current_cart:
            return {"items": [], "item_count": 0, "estimated_total": 0}
        
        items_summary = []
        for item in context.current_cart:
            items_summary.append({
                "name": item.menu_item.name,
                "quantity": item.quantity,
                "price": item.menu_item.price,
                "subtotal": item.menu_item.price * item.quantity,
                "customizations": item.customizations,
                "special_instructions": item.special_instructions
            })
        
        try:
            totals = self.calculate_order_total(context)
            estimated_total = totals["total"]
        except:
            # If we can't calculate full total, just sum items
            estimated_total = sum(item.menu_item.price * item.quantity 
                                 for item in context.current_cart)
        
        return {
            "restaurant": context.selected_restaurant.name if context.selected_restaurant else None,
            "items": items_summary,
            "item_count": sum(item.quantity for item in context.current_cart),
            "estimated_total": estimated_total
        }