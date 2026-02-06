"""
Facade Pattern - Checkout Facade
Domain: E-Commerce
"""
from typing import Dict, Any, Optional, List
from datetime import datetime
from dataclasses import dataclass
import uuid
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from models.order import Order, OrderItem, OrderStatus
from models.user import User, Address, MembershipLevel
from models.payment import Payment, PaymentStatus, PaymentMethod
from models.cart import ShoppingCart


class InventoryService:
    
    def __init__(self):
        self._stock: Dict[str, int] = {}
    
    def set_stock(self, product_id: str, quantity: int):
        self._stock[product_id] = quantity
    
    def check_availability(self, product_id: str, quantity: int) -> bool:
        return self._stock.get(product_id, 0) >= quantity
    
    def reserve_stock(self, product_id: str, quantity: int) -> bool:
        if self.check_availability(product_id, quantity):
            self._stock[product_id] -= quantity
            print(f"  [Inventory] Reserved {quantity}x {product_id}")
            return True
        return False
    
    def release_stock(self, product_id: str, quantity: int):
        self._stock[product_id] = self._stock.get(product_id, 0) + quantity


class PaymentService:
    
    def __init__(self):
        self._payments: Dict[str, Payment] = {}
    
    def process_payment(self, order_id: str, amount: float, method: PaymentMethod) -> Payment:
        payment = Payment(
            id=str(uuid.uuid4())[:8].upper(),
            order_id=order_id,
            amount=amount,
            method=method,
            status=PaymentStatus.SUCCESS,
            transaction_id=f"TXN-{uuid.uuid4().hex[:10].upper()}",
            paid_at=datetime.now()
        )
        self._payments[payment.id] = payment
        print(f"  [Payment] Rp{amount:,.0f} via {method.value}")
        return payment


class ShippingService:
    
    RATES = {
        'economy': {'name': 'Economy (5-7d)', 'base': 10000, 'per_kg': 2000},
        'regular': {'name': 'Regular (3-5d)', 'base': 15000, 'per_kg': 3000},
        'express': {'name': 'Express (1-2d)', 'base': 25000, 'per_kg': 5000},
    }
    
    def __init__(self):
        self._shipments: Dict[str, Dict] = {}
    
    def calculate_cost(self, method: str, weight_kg: float) -> float:
        rate = self.RATES.get(method, self.RATES['regular'])
        return rate['base'] + rate['per_kg'] * weight_kg
    
    def create_shipment(self, order_id: str, address: str, method: str) -> str:
        tracking = f"SHIP-{uuid.uuid4().hex[:10].upper()}"
        self._shipments[tracking] = {'order_id': order_id, 'address': address, 'method': method}
        print(f"  [Shipping] {tracking}")
        return tracking
    
    def get_available_methods(self) -> List[str]:
        return list(self.RATES.keys())


class NotificationService:
    
    def send_order_confirmation(self, email: str, order_id: str, total: float):
        print(f"  [Notification] Email to {email}")
    
    def send_sms(self, phone: str, message: str):
        print(f"  [Notification] SMS to {phone}")


class DiscountService:
    
    _vouchers = {
        'WELCOME10': {'type': 'percent', 'value': 10, 'min': 100000},
        'HEMAT50K': {'type': 'fixed', 'value': 50000, 'min': 500000},
    }
    
    def calculate_discount(self, code: str, subtotal: float) -> float:
        if code not in self._vouchers or subtotal < self._vouchers[code]['min']:
            return 0
        v = self._vouchers[code]
        return subtotal * v['value'] / 100 if v['type'] == 'percent' else min(v['value'], subtotal)
    
    def get_member_discount(self, membership: MembershipLevel, subtotal: float) -> float:
        rates = {MembershipLevel.BRONZE: 0, MembershipLevel.SILVER: 0.05, 
                 MembershipLevel.GOLD: 0.10, MembershipLevel.PLATINUM: 0.15}
        return subtotal * rates.get(membership, 0)


@dataclass
class CheckoutResult:
    success: bool
    order: Optional[Order]
    payment: Optional[Payment]
    tracking_number: Optional[str]
    message: str
    breakdown: Dict[str, float]


class CheckoutFacade:
    
    def __init__(self):
        self.inventory = InventoryService()
        self.payment = PaymentService()
        self.shipping = ShippingService()
        self.notification = NotificationService()
        self.discount = DiscountService()
    
    def checkout(
        self, cart: ShoppingCart, user: User,
        shipping_method: str = 'regular',
        payment_method: PaymentMethod = PaymentMethod.BANK_TRANSFER,
        voucher_code: str = "", notes: str = ""
    ) -> CheckoutResult:
        
        print("\n" + "=" * 50)
        print("CHECKOUT PROCESS")
        print("=" * 50)
        
        if not cart.items:
            return CheckoutResult(False, None, None, None, "Cart empty", {})
        
        print("\n[1] Checking inventory...")
        for pid, item in cart.items.items():
            if not self.inventory.check_availability(pid, item.quantity):
                return CheckoutResult(False, None, None, None, f"{item.product.name} out of stock", {})
        
        print("\n[2] Calculating price...")
        subtotal = cart.subtotal
        voucher_disc = self.discount.calculate_discount(voucher_code, subtotal) if voucher_code else 0
        member_disc = self.discount.get_member_discount(user.membership, subtotal)
        shipping_cost = self.shipping.calculate_cost(shipping_method, cart.total_items * 0.5)
        total = subtotal - voucher_disc - member_disc + shipping_cost
        
        print(f"  Subtotal: Rp{subtotal:,.0f} | Discount: -Rp{voucher_disc + member_disc:,.0f} | Ship: Rp{shipping_cost:,.0f}")
        print(f"  TOTAL: Rp{total:,.0f}")
        
        print("\n[3] Reserving inventory...")
        reserved = []
        for pid, item in cart.items.items():
            if self.inventory.reserve_stock(pid, item.quantity):
                reserved.append((pid, item.quantity))
            else:
                for r_pid, r_qty in reserved:
                    self.inventory.release_stock(r_pid, r_qty)
                return CheckoutResult(False, None, None, None, "Stock reservation failed", {})
        
        print("\n[4] Processing payment...")
        order_id = f"ORD-{uuid.uuid4().hex[:8].upper()}"
        payment_result = self.payment.process_payment(order_id, total, payment_method)
        
        if payment_result.status != PaymentStatus.SUCCESS:
            for r_pid, r_qty in reserved:
                self.inventory.release_stock(r_pid, r_qty)
            return CheckoutResult(False, None, payment_result, None, "Payment failed", {})
        
        print("\n[5] Creating order...")
        address = user.get_default_address()
        address_str = address.get_full_address() if address else "No address"
        
        order = Order(
            id=order_id, user_id=user.id,
            items=[OrderItem(product_id=i.product.id, product_name=i.product.name, 
                            quantity=i.quantity, unit_price=i.product.price) for i in cart.items.values()],
            status=OrderStatus.PAID, shipping_address=address_str, shipping_method=shipping_method,
            payment_method=payment_method.value, discount_amount=voucher_disc + member_disc,
            shipping_cost=shipping_cost, notes=notes
        )
        
        print("\n[6] Creating shipment...")
        tracking = self.shipping.create_shipment(order_id, address_str, shipping_method)
        
        print("\n[7] Sending notifications...")
        self.notification.send_order_confirmation(user.email, order_id, total)
        if user.phone:
            self.notification.send_sms(user.phone, f"Order {order_id} confirmed!")
        
        cart.clear()
        print("\n" + "=" * 50 + "\nCHECKOUT COMPLETE!\n" + "=" * 50)
        
        return CheckoutResult(
            success=True, order=order, payment=payment_result, tracking_number=tracking,
            message="Success", breakdown={'subtotal': subtotal, 'discount': voucher_disc + member_disc,
                                          'shipping': shipping_cost, 'total': total}
        )
    
    def get_shipping_options(self, weight_kg: float = 1.0) -> Dict[str, Dict]:
        return {m: {'name': self.shipping.RATES[m]['name'], 
                    'cost': self.shipping.calculate_cost(m, weight_kg)} 
                for m in self.shipping.get_available_methods()}


def demo():
    print("=" * 60)
    print("FACADE PATTERN - Checkout Demo")
    print("=" * 60)
    
    from models.product import Electronics, Fashion
    
    facade = CheckoutFacade()
    facade.inventory.set_stock("E001", 50)
    facade.inventory.set_stock("E002", 100)
    
    laptop = Electronics(id="E001", name="Gaming Laptop", price=15000000, category="Electronics")
    mouse = Electronics(id="E002", name="Wireless Mouse", price=350000, category="Electronics")
    
    user = User(id="U001", email="john@example.com", name="John Doe", 
                phone="08123456789", membership=MembershipLevel.GOLD)
    user.add_address(Address(id="A001", label="Home", recipient_name="John", phone="08123456789",
                             street="Jl. Sudirman 123", city="Jakarta", province="DKI", 
                             postal_code="10110", is_default=True))
    
    cart = ShoppingCart(user_id=user.id)
    cart.add_item(laptop, 1)
    cart.add_item(mouse, 2)
    
    result = facade.checkout(cart, user, 'express', PaymentMethod.CREDIT_CARD, 'HEMAT50K')
    
    print(f"\nResult: {result.message}")
    if result.success:
        print(f"Order: {result.order.id} | Tracking: {result.tracking_number}")
    
    print("\n" + "=" * 60)


if __name__ == "__main__":
    demo()
