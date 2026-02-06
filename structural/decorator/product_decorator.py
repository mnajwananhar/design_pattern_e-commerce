"""
Decorator Pattern - Product Feature Decorator
Domain: E-Commerce
"""
from abc import ABC, abstractmethod
from typing import List
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from models.product import Product


class OrderableProduct(ABC):
    
    @abstractmethod
    def get_description(self) -> str:
        pass
    
    @abstractmethod
    def get_price(self) -> float:
        pass
    
    @abstractmethod
    def get_features(self) -> List[str]:
        pass


class BasicProduct(OrderableProduct):
    
    def __init__(self, product: Product):
        self._product = product
    
    @property
    def product(self) -> Product:
        return self._product
    
    def get_description(self) -> str:
        return self._product.name
    
    def get_price(self) -> float:
        return self._product.price
    
    def get_features(self) -> List[str]:
        return []


class ProductDecorator(OrderableProduct, ABC):
    
    def __init__(self, wrapped: OrderableProduct):
        self._wrapped = wrapped
    
    @property
    def wrapped(self) -> OrderableProduct:
        return self._wrapped
    
    def get_description(self) -> str:
        return self._wrapped.get_description()
    
    def get_price(self) -> float:
        return self._wrapped.get_price()
    
    def get_features(self) -> List[str]:
        return self._wrapped.get_features()


class GiftWrapDecorator(ProductDecorator):
    
    GIFT_WRAP_FEE = 15000
    
    def __init__(self, wrapped: OrderableProduct, message: str = ""):
        super().__init__(wrapped)
        self._message = message
    
    def get_description(self) -> str:
        base = self._wrapped.get_description()
        return base + f' + Gift Wrapped{f" ({self._message})" if self._message else ""}'
    
    def get_price(self) -> float:
        return self._wrapped.get_price() + self.GIFT_WRAP_FEE
    
    def get_features(self) -> List[str]:
        features = self._wrapped.get_features()
        features.append(f"Gift Wrap (Rp{self.GIFT_WRAP_FEE:,.0f})")
        return features


class InsuranceDecorator(ProductDecorator):
    
    INSURANCE_RATE = 0.02
    MIN_INSURANCE = 5000
    
    def _calculate_insurance(self) -> float:
        current = self._wrapped
        while isinstance(current, ProductDecorator):
            current = current.wrapped
        base_price = current.product.price if isinstance(current, BasicProduct) else self._wrapped.get_price()
        return max(base_price * self.INSURANCE_RATE, self.MIN_INSURANCE)
    
    def get_description(self) -> str:
        return self._wrapped.get_description() + " + Insured"
    
    def get_price(self) -> float:
        return self._wrapped.get_price() + self._calculate_insurance()
    
    def get_features(self) -> List[str]:
        features = self._wrapped.get_features()
        features.append(f"Shipping Insurance (Rp{self._calculate_insurance():,.0f})")
        return features


class ExpressDeliveryDecorator(ProductDecorator):
    
    EXPRESS_FEE = 25000
    
    def __init__(self, wrapped: OrderableProduct, preferred_date: str = ""):
        super().__init__(wrapped)
        self._preferred_date = preferred_date
    
    def get_description(self) -> str:
        return self._wrapped.get_description() + f" + Express{f' ({self._preferred_date})' if self._preferred_date else ''}"
    
    def get_price(self) -> float:
        return self._wrapped.get_price() + self.EXPRESS_FEE
    
    def get_features(self) -> List[str]:
        features = self._wrapped.get_features()
        features.append(f"Express Delivery (Rp{self.EXPRESS_FEE:,.0f})")
        return features


class ExtendedWarrantyDecorator(ProductDecorator):
    
    WARRANTY_RATE = 0.05
    
    def __init__(self, wrapped: OrderableProduct, extra_years: int = 1):
        super().__init__(wrapped)
        self._extra_years = extra_years
    
    def _calculate_warranty_cost(self) -> float:
        current = self._wrapped
        while isinstance(current, ProductDecorator):
            current = current.wrapped
        base_price = current.product.price if isinstance(current, BasicProduct) else self._wrapped.get_price()
        return base_price * self.WARRANTY_RATE * self._extra_years
    
    def get_description(self) -> str:
        return self._wrapped.get_description() + f" + {self._extra_years}yr Warranty"
    
    def get_price(self) -> float:
        return self._wrapped.get_price() + self._calculate_warranty_cost()
    
    def get_features(self) -> List[str]:
        features = self._wrapped.get_features()
        features.append(f"{self._extra_years} Year Warranty (Rp{self._calculate_warranty_cost():,.0f})")
        return features


class PriorityPackagingDecorator(ProductDecorator):
    
    PACKAGING_FEE = 10000
    
    def get_description(self) -> str:
        return self._wrapped.get_description() + " + Priority Packaging"
    
    def get_price(self) -> float:
        return self._wrapped.get_price() + self.PACKAGING_FEE
    
    def get_features(self) -> List[str]:
        features = self._wrapped.get_features()
        features.append(f"Priority Packaging (Rp{self.PACKAGING_FEE:,.0f})")
        return features


class DiscountDecorator(ProductDecorator):
    
    def __init__(self, wrapped: OrderableProduct, discount_percent: float, reason: str = "Promo"):
        super().__init__(wrapped)
        self._discount_percent = min(discount_percent, 100)
        self._reason = reason
    
    def get_description(self) -> str:
        return self._wrapped.get_description() + f" [{self._reason} -{self._discount_percent}%]"
    
    def get_price(self) -> float:
        original = self._wrapped.get_price()
        return original * (1 - self._discount_percent / 100)
    
    def get_features(self) -> List[str]:
        features = self._wrapped.get_features()
        discount = self._wrapped.get_price() * (self._discount_percent / 100)
        features.append(f"Discount {self._reason} -{self._discount_percent}% (-Rp{discount:,.0f})")
        return features


def print_order_summary(orderable: OrderableProduct):
    print(f"Product: {orderable.get_description()}")
    print("Features:")
    for f in orderable.get_features():
        print(f"  ✓ {f}")
    print(f"Total: Rp{orderable.get_price():,.0f}")


def demo():
    print("=" * 60)
    print("DECORATOR PATTERN - Product Feature Demo")
    print("=" * 60)
    
    from models.product import Electronics
    
    laptop = Electronics(id="E001", name="Premium Laptop", price=15000000, category="Electronics")
    
    print("\n--- Basic Product ---")
    basic = BasicProduct(laptop)
    print_order_summary(basic)
    
    print("\n--- With Multiple Features ---")
    decorated = BasicProduct(laptop)
    decorated = GiftWrapDecorator(decorated, "Happy Birthday!")
    decorated = InsuranceDecorator(decorated)
    decorated = ExpressDeliveryDecorator(decorated)
    decorated = ExtendedWarrantyDecorator(decorated, 2)
    print_order_summary(decorated)
    
    print("\n--- With Discount ---")
    discounted = BasicProduct(laptop)
    discounted = PriorityPackagingDecorator(discounted)
    discounted = DiscountDecorator(discounted, 10, "Member")
    print_order_summary(discounted)
    
    print("\n" + "=" * 60)


if __name__ == "__main__":
    demo()
