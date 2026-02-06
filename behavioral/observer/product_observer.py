"""
Observer Pattern - Price/Stock Notification
Domain: E-Commerce
"""
from abc import ABC, abstractmethod
from typing import Dict, List, Set, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from models.product import Product
from models.user import User


class EventType(Enum):
    PRICE_DROP = "price_drop"
    PRICE_INCREASE = "price_increase"
    BACK_IN_STOCK = "back_in_stock"
    LOW_STOCK = "low_stock"
    OUT_OF_STOCK = "out_of_stock"
    FLASH_SALE = "flash_sale"


@dataclass
class ProductEvent:
    event_type: EventType
    product_id: str
    product_name: str
    old_value: Any
    new_value: Any
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)


class ProductObserver(ABC):
    
    @abstractmethod
    def update(self, event: ProductEvent):
        pass
    
    @abstractmethod
    def get_subscribed_events(self) -> Set[EventType]:
        pass


class ProductSubject(ABC):
    
    @abstractmethod
    def attach(self, observer: ProductObserver, events: Set[EventType] = None):
        pass
    
    @abstractmethod
    def detach(self, observer: ProductObserver):
        pass
    
    @abstractmethod
    def notify(self, event: ProductEvent):
        pass


class EmailNotificationObserver(ProductObserver):
    
    def __init__(self, user: User, subscribed_events: Set[EventType] = None):
        self._user = user
        self._subscribed_events = subscribed_events or {EventType.PRICE_DROP, EventType.BACK_IN_STOCK, EventType.FLASH_SALE}
    
    def update(self, event: ProductEvent):
        if event.event_type not in self._subscribed_events:
            return
        msg = self._format_message(event)
        print(f"  [Email to {self._user.email}] {msg}")
    
    def _format_message(self, event: ProductEvent) -> str:
        if event.event_type == EventType.PRICE_DROP:
            return f"{event.product_name} turun dari Rp{event.old_value:,.0f} ke Rp{event.new_value:,.0f}!"
        elif event.event_type == EventType.BACK_IN_STOCK:
            return f"{event.product_name} tersedia lagi!"
        elif event.event_type == EventType.FLASH_SALE:
            return f"Flash Sale! {event.product_name} diskon {event.metadata.get('discount_percent', 0)}%!"
        return f"Update: {event.product_name}"
    
    def get_subscribed_events(self) -> Set[EventType]:
        return self._subscribed_events


class SMSNotificationObserver(ProductObserver):
    
    def __init__(self, user: User, subscribed_events: Set[EventType] = None):
        self._user = user
        self._subscribed_events = subscribed_events or {EventType.FLASH_SALE, EventType.BACK_IN_STOCK}
    
    def update(self, event: ProductEvent):
        if event.event_type not in self._subscribed_events:
            return
        print(f"  [SMS to {self._user.phone}] {event.product_name} - {event.event_type.value}")
    
    def get_subscribed_events(self) -> Set[EventType]:
        return self._subscribed_events


class PushNotificationObserver(ProductObserver):
    
    def __init__(self, user_id: str, device_token: str, subscribed_events: Set[EventType] = None):
        self._user_id = user_id
        self._device_token = device_token
        self._subscribed_events = subscribed_events or {EventType.PRICE_DROP, EventType.FLASH_SALE}
    
    def update(self, event: ProductEvent):
        if event.event_type not in self._subscribed_events:
            return
        titles = {EventType.PRICE_DROP: "Harga Turun! 💰", EventType.FLASH_SALE: "Flash Sale! ⚡"}
        print(f"  [Push] {titles.get(event.event_type, 'Update')}: {event.product_name}")
    
    def get_subscribed_events(self) -> Set[EventType]:
        return self._subscribed_events


class AnalyticsObserver(ProductObserver):
    
    def __init__(self):
        self._event_log: List[ProductEvent] = []
        self._subscribed_events = set(EventType)
    
    def update(self, event: ProductEvent):
        self._event_log.append(event)
        print(f"  [Analytics] {event.event_type.value}: {event.product_name}")
    
    def get_subscribed_events(self) -> Set[EventType]:
        return self._subscribed_events
    
    def get_event_count_by_type(self) -> Dict[str, int]:
        counts = {}
        for e in self._event_log:
            counts[e.event_type.value] = counts.get(e.event_type.value, 0) + 1
        return counts


class ObservableProduct(ProductSubject):
    
    def __init__(self, product: Product):
        self._product = product
        self._observers: Dict[ProductObserver, Set[EventType]] = {}
        self._stock = 0
    
    @property
    def product(self) -> Product:
        return self._product
    
    def attach(self, observer: ProductObserver, events: Set[EventType] = None):
        self._observers[observer] = events or observer.get_subscribed_events()
    
    def detach(self, observer: ProductObserver):
        if observer in self._observers:
            del self._observers[observer]
    
    def notify(self, event: ProductEvent):
        print(f"\n[Event: {event.event_type.value}]")
        for observer, events in self._observers.items():
            if event.event_type in events:
                observer.update(event)
    
    def set_price(self, new_price: float):
        old_price = self._product.price
        if old_price != new_price:
            self._product.price = new_price
            event_type = EventType.PRICE_DROP if new_price < old_price else EventType.PRICE_INCREASE
            self.notify(ProductEvent(
                event_type=event_type, product_id=self._product.id, product_name=self._product.name,
                old_value=old_price, new_value=new_price,
                metadata={'discount_percent': round((1 - new_price/old_price) * 100, 1)}
            ))
    
    def set_stock(self, new_stock: int):
        old_stock = self._stock
        self._stock = new_stock
        
        if old_stock == 0 and new_stock > 0:
            event_type = EventType.BACK_IN_STOCK
        elif new_stock == 0 and old_stock > 0:
            event_type = EventType.OUT_OF_STOCK
        elif 0 < new_stock <= 5 and old_stock > 5:
            event_type = EventType.LOW_STOCK
        else:
            return
        
        self.notify(ProductEvent(
            event_type=event_type, product_id=self._product.id, product_name=self._product.name,
            old_value=old_stock, new_value=new_stock
        ))
    
    def start_flash_sale(self, discount_percent: float):
        self.notify(ProductEvent(
            event_type=EventType.FLASH_SALE, product_id=self._product.id, product_name=self._product.name,
            old_value=self._product.price, new_value=self._product.price * (1 - discount_percent/100),
            metadata={'discount_percent': discount_percent}
        ))


class ProductNotificationManager:
    
    def __init__(self):
        self._products: Dict[str, ObservableProduct] = {}
    
    def register_product(self, product: Product) -> ObservableProduct:
        observable = ObservableProduct(product)
        self._products[product.id] = observable
        return observable
    
    def get_observable_product(self, product_id: str) -> Optional[ObservableProduct]:
        return self._products.get(product_id)
    
    def subscribe_user(self, user: User, product_id: str, channels: List[str] = None, events: Set[EventType] = None):
        observable = self.get_observable_product(product_id)
        if not observable:
            return
        channels = channels or ['email']
        if 'email' in channels:
            observable.attach(EmailNotificationObserver(user, events), events)
        if 'sms' in channels and user.phone:
            observable.attach(SMSNotificationObserver(user, events), events)
        if 'push' in channels:
            observable.attach(PushNotificationObserver(user.id, f"token_{user.id}", events), events)


def demo():
    print("=" * 60)
    print("OBSERVER PATTERN - Notification Demo")
    print("=" * 60)
    
    from models.product import Electronics
    from models.user import User, MembershipLevel
    
    laptop = Electronics(id="E001", name="Gaming Laptop", price=15000000, category="Electronics")
    user = User(id="U001", email="user@example.com", name="Alice", phone="08111111111", membership=MembershipLevel.GOLD)
    
    manager = ProductNotificationManager()
    observable = manager.register_product(laptop)
    
    analytics = AnalyticsObserver()
    observable.attach(analytics)
    
    manager.subscribe_user(user, laptop.id, ['email', 'sms'], {EventType.PRICE_DROP, EventType.FLASH_SALE})
    
    print("\n--- Price Drop ---")
    observable.set_price(12000000)
    
    print("\n--- Stock Changes ---")
    observable.set_stock(0)
    observable.set_stock(50)
    
    print("\n--- Flash Sale ---")
    observable.start_flash_sale(25)
    
    print("\n--- Analytics ---")
    for k, v in analytics.get_event_count_by_type().items():
        print(f"  {k}: {v}")
    
    print("\n" + "=" * 60)


if __name__ == "__main__":
    demo()
