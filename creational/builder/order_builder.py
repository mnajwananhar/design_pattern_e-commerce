"""
Builder Pattern - Order Builder
Domain: E-Commerce
"""
from abc import ABC, abstractmethod
from typing import List
from datetime import datetime
import uuid
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from models.order import Order, OrderItem, OrderStatus
from models.product import Product


class OrderBuilder(ABC):
    
    @abstractmethod
    def reset(self) -> 'OrderBuilder':
        pass
    
    @abstractmethod
    def set_customer(self, user_id: str) -> 'OrderBuilder':
        pass
    
    @abstractmethod
    def add_item(self, product: Product, quantity: int) -> 'OrderBuilder':
        pass
    
    @abstractmethod
    def set_shipping(self, address: str, method: str, cost: float) -> 'OrderBuilder':
        pass
    
    @abstractmethod
    def set_payment_method(self, method: str) -> 'OrderBuilder':
        pass
    
    @abstractmethod
    def apply_discount(self, amount: float) -> 'OrderBuilder':
        pass
    
    @abstractmethod
    def add_notes(self, notes: str) -> 'OrderBuilder':
        pass
    
    @abstractmethod
    def build(self) -> Order:
        pass


class StandardOrderBuilder(OrderBuilder):
    
    def __init__(self):
        self.reset()
    
    def reset(self) -> 'StandardOrderBuilder':
        self._order_id = str(uuid.uuid4())[:8].upper()
        self._user_id = ""
        self._items: List[OrderItem] = []
        self._shipping_address = ""
        self._shipping_method = ""
        self._shipping_cost = 0.0
        self._payment_method = ""
        self._discount_amount = 0.0
        self._notes = ""
        return self
    
    def set_customer(self, user_id: str) -> 'StandardOrderBuilder':
        self._user_id = user_id
        return self
    
    def add_item(self, product: Product, quantity: int) -> 'StandardOrderBuilder':
        item = OrderItem(
            product_id=product.id,
            product_name=product.name,
            quantity=quantity,
            unit_price=product.price
        )
        self._items.append(item)
        return self
    
    def set_shipping(self, address: str, method: str, cost: float) -> 'StandardOrderBuilder':
        self._shipping_address = address
        self._shipping_method = method
        self._shipping_cost = cost
        return self
    
    def set_payment_method(self, method: str) -> 'StandardOrderBuilder':
        self._payment_method = method
        return self
    
    def apply_discount(self, amount: float) -> 'StandardOrderBuilder':
        self._discount_amount = amount
        return self
    
    def add_notes(self, notes: str) -> 'StandardOrderBuilder':
        self._notes = notes
        return self
    
    def build(self) -> Order:
        order = Order(
            id=self._order_id,
            user_id=self._user_id,
            items=self._items.copy(),
            status=OrderStatus.PENDING,
            shipping_address=self._shipping_address,
            shipping_method=self._shipping_method,
            payment_method=self._payment_method,
            discount_amount=self._discount_amount,
            shipping_cost=self._shipping_cost,
            notes=self._notes
        )
        self.reset()
        return order


class ExpressOrderBuilder(OrderBuilder):
    
    EXPRESS_SHIPPING_FEE = 50000
    
    def __init__(self):
        self.reset()
    
    def reset(self) -> 'ExpressOrderBuilder':
        self._order_id = "EXP-" + str(uuid.uuid4())[:6].upper()
        self._user_id = ""
        self._items: List[OrderItem] = []
        self._shipping_address = ""
        self._shipping_method = "Express"
        self._shipping_cost = self.EXPRESS_SHIPPING_FEE
        self._payment_method = ""
        self._discount_amount = 0.0
        self._notes = "[EXPRESS ORDER] "
        return self
    
    def set_customer(self, user_id: str) -> 'ExpressOrderBuilder':
        self._user_id = user_id
        return self
    
    def add_item(self, product: Product, quantity: int) -> 'ExpressOrderBuilder':
        item = OrderItem(
            product_id=product.id,
            product_name=product.name,
            quantity=quantity,
            unit_price=product.price
        )
        self._items.append(item)
        return self
    
    def set_shipping(self, address: str, method: str, cost: float) -> 'ExpressOrderBuilder':
        self._shipping_address = address
        self._shipping_method = f"Express - {method}"
        self._shipping_cost = cost + self.EXPRESS_SHIPPING_FEE
        return self
    
    def set_payment_method(self, method: str) -> 'ExpressOrderBuilder':
        self._payment_method = method
        return self
    
    def apply_discount(self, amount: float) -> 'ExpressOrderBuilder':
        self._discount_amount = amount
        return self
    
    def add_notes(self, notes: str) -> 'ExpressOrderBuilder':
        self._notes += notes
        return self
    
    def build(self) -> Order:
        order = Order(
            id=self._order_id,
            user_id=self._user_id,
            items=self._items.copy(),
            status=OrderStatus.PENDING,
            shipping_address=self._shipping_address,
            shipping_method=self._shipping_method,
            payment_method=self._payment_method,
            discount_amount=self._discount_amount,
            shipping_cost=self._shipping_cost,
            notes=self._notes
        )
        self.reset()
        return order


class OrderDirector:
    
    def __init__(self, builder: OrderBuilder):
        self._builder = builder
    
    def set_builder(self, builder: OrderBuilder):
        self._builder = builder
    
    def build_minimal_order(self, user_id: str, product: Product, quantity: int) -> Order:
        return (self._builder
                .reset()
                .set_customer(user_id)
                .add_item(product, quantity)
                .set_payment_method("COD")
                .build())
    
    def build_full_order(
        self, user_id: str, products: List[tuple],
        shipping_address: str, shipping_method: str, shipping_cost: float,
        payment_method: str, discount: float = 0, notes: str = ""
    ) -> Order:
        self._builder.reset().set_customer(user_id)
        for product, qty in products:
            self._builder.add_item(product, qty)
        return (self._builder
                .set_shipping(shipping_address, shipping_method, shipping_cost)
                .set_payment_method(payment_method)
                .apply_discount(discount)
                .add_notes(notes)
                .build())


def demo():
    print("=" * 60)
    print("BUILDER PATTERN - Order Builder Demo")
    print("=" * 60)
    
    from models.product import Electronics, Fashion
    
    laptop = Electronics(id="ELEC-001", name="Gaming Laptop", price=15000000, category="Electronics")
    mouse = Electronics(id="ELEC-002", name="Wireless Mouse", price=350000, category="Electronics")
    shirt = Fashion(id="FASH-001", name="Cotton T-Shirt", price=150000, category="Fashion")
    
    print("\n--- Direct Builder Usage ---")
    builder = StandardOrderBuilder()
    order1 = (builder
              .set_customer("USER-001")
              .add_item(laptop, 1)
              .add_item(mouse, 2)
              .set_shipping("Jl. Sudirman No. 123, Jakarta", "JNE REG", 25000)
              .set_payment_method("Bank Transfer")
              .apply_discount(100000)
              .add_notes("Please pack carefully")
              .build())
    print(order1.get_summary())
    
    print("\n--- Express Order Builder ---")
    express_builder = ExpressOrderBuilder()
    order2 = (express_builder
              .set_customer("USER-002")
              .add_item(shirt, 3)
              .set_shipping("Jl. Gatot Subroto No. 456, Bandung", "Same Day", 30000)
              .set_payment_method("E-Wallet")
              .build())
    print(order2.get_summary())
    
    print("\n--- Using Director ---")
    director = OrderDirector(StandardOrderBuilder())
    order3 = director.build_minimal_order("USER-003", laptop, 1)
    print("Minimal Order:")
    print(order3.get_summary())
    
    print("\n" + "=" * 60)


if __name__ == "__main__":
    demo()
