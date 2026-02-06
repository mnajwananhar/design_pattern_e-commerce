"""
State Pattern - Order Status State Machine
Domain: E-Commerce
"""
from abc import ABC, abstractmethod
from typing import Optional, List, Dict
from datetime import datetime
from dataclasses import dataclass, field
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


class OrderState(ABC):
    
    @property
    @abstractmethod
    def name(self) -> str:
        pass
    
    @abstractmethod
    def can_cancel(self) -> bool:
        pass
    
    @abstractmethod
    def process_payment(self, context: 'OrderContext') -> bool:
        pass
    
    @abstractmethod
    def ship(self, context: 'OrderContext', tracking: str) -> bool:
        pass
    
    @abstractmethod
    def deliver(self, context: 'OrderContext') -> bool:
        pass
    
    @abstractmethod
    def cancel(self, context: 'OrderContext', reason: str) -> bool:
        pass
    
    @abstractmethod
    def refund(self, context: 'OrderContext') -> bool:
        pass


class PendingState(OrderState):
    
    @property
    def name(self) -> str:
        return "PENDING"
    
    def can_cancel(self) -> bool:
        return True
    
    def process_payment(self, context: 'OrderContext') -> bool:
        print(f"  [PENDING] Processing payment...")
        context.add_log("Payment received")
        context.set_state(PaidState())
        return True
    
    def ship(self, context, tracking) -> bool:
        print(f"  [PENDING] Cannot ship - not paid")
        return False
    
    def deliver(self, context) -> bool:
        return False
    
    def cancel(self, context, reason) -> bool:
        print(f"  [PENDING] Cancelling: {reason}")
        context.add_log(f"Cancelled: {reason}")
        context.set_state(CancelledState())
        return True
    
    def refund(self, context) -> bool:
        return False


class PaidState(OrderState):
    
    @property
    def name(self) -> str:
        return "PAID"
    
    def can_cancel(self) -> bool:
        return True
    
    def process_payment(self, context) -> bool:
        return False
    
    def ship(self, context, tracking) -> bool:
        print(f"  [PAID] Shipping with tracking: {tracking}")
        context.tracking_number = tracking
        context.add_log(f"Shipped - {tracking}")
        context.set_state(ShippedState())
        return True
    
    def deliver(self, context) -> bool:
        return False
    
    def cancel(self, context, reason) -> bool:
        print(f"  [PAID] Cancelling and refunding")
        context.add_log(f"Cancelled: {reason}")
        context.set_state(RefundedState())
        return True
    
    def refund(self, context) -> bool:
        context.add_log("Refund processed")
        context.set_state(RefundedState())
        return True


class ShippedState(OrderState):
    
    @property
    def name(self) -> str:
        return "SHIPPED"
    
    def can_cancel(self) -> bool:
        return False
    
    def process_payment(self, context) -> bool:
        return False
    
    def ship(self, context, tracking) -> bool:
        return False
    
    def deliver(self, context) -> bool:
        print(f"  [SHIPPED] Confirmed delivery")
        context.add_log("Delivered")
        context.set_state(DeliveredState())
        return True
    
    def cancel(self, context, reason) -> bool:
        print(f"  [SHIPPED] Cannot cancel - already shipped")
        return False
    
    def refund(self, context) -> bool:
        return False


class DeliveredState(OrderState):
    
    @property
    def name(self) -> str:
        return "DELIVERED"
    
    def can_cancel(self) -> bool:
        return False
    
    def process_payment(self, context) -> bool:
        return False
    
    def ship(self, context, tracking) -> bool:
        return False
    
    def deliver(self, context) -> bool:
        return False
    
    def cancel(self, context, reason) -> bool:
        return False
    
    def refund(self, context) -> bool:
        context.add_log("Return and refund")
        context.set_state(RefundedState())
        return True


class CancelledState(OrderState):
    
    @property
    def name(self) -> str:
        return "CANCELLED"
    
    def can_cancel(self) -> bool:
        return False
    
    def process_payment(self, context) -> bool:
        return False
    
    def ship(self, context, tracking) -> bool:
        return False
    
    def deliver(self, context) -> bool:
        return False
    
    def cancel(self, context, reason) -> bool:
        return False
    
    def refund(self, context) -> bool:
        return False


class RefundedState(OrderState):
    
    @property
    def name(self) -> str:
        return "REFUNDED"
    
    def can_cancel(self) -> bool:
        return False
    
    def process_payment(self, context) -> bool:
        return False
    
    def ship(self, context, tracking) -> bool:
        return False
    
    def deliver(self, context) -> bool:
        return False
    
    def cancel(self, context, reason) -> bool:
        return False
    
    def refund(self, context) -> bool:
        return False


@dataclass
class OrderLog:
    message: str
    timestamp: datetime = field(default_factory=datetime.now)
    state: str = ""


class OrderContext:
    
    def __init__(self, order_id: str):
        self._order_id = order_id
        self._state: OrderState = PendingState()
        self._tracking_number: str = ""
        self._logs: List[OrderLog] = []
        self.add_log("Order created")
    
    @property
    def order_id(self) -> str:
        return self._order_id
    
    @property
    def state_name(self) -> str:
        return self._state.name
    
    @property
    def tracking_number(self) -> str:
        return self._tracking_number
    
    @tracking_number.setter
    def tracking_number(self, value: str):
        self._tracking_number = value
    
    def set_state(self, state: OrderState):
        old = self._state.name
        self._state = state
        print(f"  [State] {old} -> {state.name}")
    
    def add_log(self, message: str):
        self._logs.append(OrderLog(message=message, state=self._state.name))
    
    def pay(self) -> bool:
        return self._state.process_payment(self)
    
    def ship(self, tracking: str) -> bool:
        return self._state.ship(self, tracking)
    
    def deliver(self) -> bool:
        return self._state.deliver(self)
    
    def cancel(self, reason: str = "") -> bool:
        return self._state.cancel(self, reason)
    
    def refund(self) -> bool:
        return self._state.refund(self)
    
    def print_history(self):
        print(f"\nHistory for {self._order_id}:")
        for log in self._logs:
            print(f"  [{log.state}] {log.message}")


def demo():
    print("=" * 60)
    print("STATE PATTERN - Order State Machine Demo")
    print("=" * 60)
    
    print("\n--- Normal Flow ---")
    order = OrderContext("ORD-001")
    print(f"State: {order.state_name}")
    
    order.pay()
    order.ship("JNE-12345")
    order.deliver()
    order.print_history()
    
    print("\n--- Cancel Flow ---")
    order2 = OrderContext("ORD-002")
    order2.cancel("Changed mind")
    print(f"State: {order2.state_name}")
    
    print("\n--- Refund Flow ---")
    order3 = OrderContext("ORD-003")
    order3.pay()
    order3.refund()
    print(f"State: {order3.state_name}")
    
    print("\n" + "=" * 60)


if __name__ == "__main__":
    demo()
