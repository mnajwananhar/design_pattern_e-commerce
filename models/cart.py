"""
Shopping Cart Model for E-Commerce Design Pattern Implementation
"""
from dataclasses import dataclass, field
from typing import List, Dict, Optional
from datetime import datetime
from .product import Product


@dataclass
class CartItem:
    """Single item in shopping cart"""
    product: Product
    quantity: int
    added_at: datetime = field(default_factory=datetime.now)
    
    @property
    def subtotal(self) -> float:
        return self.product.price * self.quantity
    
    def update_quantity(self, new_quantity: int):
        """Update item quantity"""
        if new_quantity > 0:
            self.quantity = new_quantity


@dataclass
class ShoppingCart:
    """Shopping cart class"""
    user_id: str
    items: Dict[str, CartItem] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    
    def add_item(self, product: Product, quantity: int = 1):
        """Add item to cart"""
        if product.id in self.items:
            self.items[product.id].quantity += quantity
        else:
            self.items[product.id] = CartItem(product=product, quantity=quantity)
        self.updated_at = datetime.now()
    
    def remove_item(self, product_id: str):
        """Remove item from cart"""
        if product_id in self.items:
            del self.items[product_id]
            self.updated_at = datetime.now()
    
    def update_quantity(self, product_id: str, quantity: int):
        """Update item quantity"""
        if product_id in self.items:
            if quantity <= 0:
                self.remove_item(product_id)
            else:
                self.items[product_id].update_quantity(quantity)
                self.updated_at = datetime.now()
    
    def clear(self):
        """Clear all items from cart"""
        self.items.clear()
        self.updated_at = datetime.now()
    
    @property
    def total_items(self) -> int:
        """Get total number of items"""
        return sum(item.quantity for item in self.items.values())
    
    @property
    def subtotal(self) -> float:
        """Get cart subtotal"""
        return sum(item.subtotal for item in self.items.values())
    
    def get_summary(self) -> str:
        """Get cart summary"""
        lines = ["Shopping Cart"]
        lines.append("=" * 40)
        for item in self.items.values():
            lines.append(f"{item.product.name} x{item.quantity} = Rp{item.subtotal:,.0f}")
        lines.append("-" * 40)
        lines.append(f"Total Items: {self.total_items}")
        lines.append(f"Subtotal: Rp{self.subtotal:,.0f}")
        return "\n".join(lines)
