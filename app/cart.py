"""
Shopping Cart Management
Handles cart operations like add, remove, update quantities, and checkout
"""

from datetime import datetime
import json
from app.products import get_product_by_id

class ShoppingCart:
    def __init__(self):
        self.items = []
        self.created_at = datetime.now()
        self.updated_at = datetime.now()
    
    def add_item(self, product_id, quantity=1, size=None, color=None):
        """Add item to cart or update quantity if exists"""
        product = get_product_by_id(product_id)
        if not product:
            return False, "Product not found"
        
        if not product["availability"]:
            return False, "Product is out of stock"
        
        if product["stock_count"] < quantity:
            return False, f"Only {product['stock_count']} items available"
        
        # Check if item with same specifications already exists
        existing_item = self._find_existing_item(product_id, size, color)
        
        if existing_item:
            # Update quantity
            new_quantity = existing_item["quantity"] + quantity
            if product["stock_count"] < new_quantity:
                return False, f"Only {product['stock_count']} items available"
            
            existing_item["quantity"] = new_quantity
            existing_item["updated_at"] = datetime.now()
        else:
            # Add new item
            cart_item = {
                "id": len(self.items) + 1,
                "product_id": product_id,
                "product_name": product["name"],
                "brand": product["brand"],
                "price": product["price"],
                "original_price": product.get("original_price", product["price"]),
                "quantity": quantity,
                "size": size,
                "color": color,
                "image_url": f"/static/images/product_{product_id}.jpg",
                "added_at": datetime.now(),
                "updated_at": datetime.now()
            }
            self.items.append(cart_item)
        
        self.updated_at = datetime.now()
        return True, "Item added to cart successfully"
    
    def remove_item(self, cart_item_id):
        """Remove item from cart"""
        self.items = [item for item in self.items if item["id"] != cart_item_id]
        self.updated_at = datetime.now()
        return True, "Item removed from cart"
    
    def update_quantity(self, cart_item_id, new_quantity):
        """Update item quantity"""
        if new_quantity <= 0:
            return self.remove_item(cart_item_id)
        
        for item in self.items:
            if item["id"] == cart_item_id:
                product = get_product_by_id(item["product_id"])
                if product and product["stock_count"] < new_quantity:
                    return False, f"Only {product['stock_count']} items available"
                
                item["quantity"] = new_quantity
                item["updated_at"] = datetime.now()
                self.updated_at = datetime.now()
                return True, "Quantity updated successfully"
        
        return False, "Item not found in cart"
    
    def clear_cart(self):
        """Clear all items from cart"""
        self.items = []
        self.updated_at = datetime.now()
        return True, "Cart cleared successfully"
    
    def get_summary(self):
        """Get cart summary with totals"""
        if not self.items:
            return {
                "items": [],
                "item_count": 0,
                "subtotal": 0.0,
                "tax": 0.0,
                "shipping": 0.0,
                "discount": 0.0,
                "total": 0.0,
                "is_empty": True
            }
        
        # Calculate totals
        subtotal = sum(item["price"] * item["quantity"] for item in self.items)
        discount = sum((item["original_price"] - item["price"]) * item["quantity"] for item in self.items)
        
        # Calculate tax (8% for example)
        tax_rate = 0.08
        tax = subtotal * tax_rate
        
        # Calculate shipping (free over $100)
        shipping = 0.0 if subtotal >= 100 else 9.99
        
        total = subtotal + tax + shipping
        
        return {
            "items": self.items,
            "item_count": len(self.items),
            "total_quantity": sum(item["quantity"] for item in self.items),
            "subtotal": round(subtotal, 2),
            "tax": round(tax, 2),
            "shipping": round(shipping, 2),
            "discount": round(discount, 2),
            "total": round(total, 2),
            "is_empty": False,
            "free_shipping_eligible": subtotal >= 100,
            "free_shipping_remaining": max(0, 100 - subtotal) if subtotal < 100 else 0
        }
    
    def _find_existing_item(self, product_id, size=None, color=None):
        """Find existing item with same specifications"""
        for item in self.items:
            if (item["product_id"] == product_id and 
                item.get("size") == size and 
                item.get("color") == color):
                return item
        return None
    
    def get_item_count(self):
        """Get total number of items in cart"""
        return sum(item["quantity"] for item in self.items)
    
    def has_item(self, product_id):
        """Check if product is already in cart"""
        return any(item["product_id"] == product_id for item in self.items)
    
    def get_checkout_data(self):
        """Prepare data for checkout process"""
        summary = self.get_summary()
        if summary["is_empty"]:
            return None
        
        checkout_data = {
            "order_id": f"ORD-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "items": summary["items"],
            "pricing": {
                "subtotal": summary["subtotal"],
                "tax": summary["tax"],
                "shipping": summary["shipping"],
                "discount": summary["discount"],
                "total": summary["total"]
            },
            "item_count": summary["item_count"],
            "total_quantity": summary["total_quantity"],
            "created_at": datetime.now().isoformat()
        }
        
        return checkout_data
    
    def to_dict(self):
        """Convert cart to dictionary for serialization"""
        return {
            "items": self.items,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data):
        """Create cart from dictionary"""
        cart = cls()
        cart.items = data.get("items", [])
        if "created_at" in data:
            cart.created_at = datetime.fromisoformat(data["created_at"])
        if "updated_at" in data:
            cart.updated_at = datetime.fromisoformat(data["updated_at"])
        return cart
