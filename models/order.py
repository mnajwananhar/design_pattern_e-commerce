"""
Order Model for E-Commerce Design Pattern Implementation
"""
from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime
from enum import Enum


class OrderStatus(Enum):
    """Order status enumeration"""
    PENDING = "pending"
    PAID = "paid"
    PROCESSING = "processing"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


@dataclass
class OrderItem:
    """Single item in an order"""
    product_id: str
    product_name: str
    quantity: int
    unit_price: float
    
    @property
    def subtotal(self) -> float:
        return self.quantity * self.unit_price


@dataclass
class Order:
    """Order class"""
    id: str
    user_id: str
    items: List[OrderItem] = field(default_factory=list)
    status: OrderStatus = OrderStatus.PENDING
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    shipping_address: str = ""
    shipping_method: str = ""
    payment_method: str = ""
    discount_amount: float = 0.0
    shipping_cost: float = 0.0
    notes: str = ""
    
    @property
    def subtotal(self) -> float:
        """Calculate subtotal before discount and shipping"""
        return sum(item.subtotal for item in self.items)
    
    @property
    def total(self) -> float:
        """Calculate total amount"""
        return self.subtotal - self.discount_amount + self.shipping_cost
    
    def add_item(self, item: OrderItem):
        """Add item to order"""
        self.items.append(item)
        self.updated_at = datetime.now()
    
    def remove_item(self, product_id: str):
        """Remove item from order"""
        self.items = [item for item in self.items if item.product_id != product_id]
        self.updated_at = datetime.now()
    
    def update_status(self, new_status: OrderStatus):
        """Update order status"""
        self.status = new_status
        self.updated_at = datetime.now()
    
    def get_summary(self) -> str:
        """Get order summary"""
        lines = [f"Order #{self.id}"]
        lines.append(f"Status: {self.status.value}")
        lines.append("-" * 40)
        for item in self.items:
            lines.append(f"  {item.product_name} x{item.quantity} = Rp{item.subtotal:,.0f}")
        lines.append("-" * 40)
        lines.append(f"Subtotal: Rp{self.subtotal:,.0f}")
        if self.discount_amount > 0:
            lines.append(f"Discount: -Rp{self.discount_amount:,.0f}")
        lines.append(f"Shipping: Rp{self.shipping_cost:,.0f}")
        lines.append(f"TOTAL: Rp{self.total:,.0f}")
        return "\n".join(lines)
