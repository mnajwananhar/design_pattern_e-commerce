"""
Strategy Pattern - Shipping Strategy
Domain: E-Commerce
"""
from abc import ABC, abstractmethod
from typing import Optional
from dataclasses import dataclass
from datetime import datetime, timedelta


@dataclass
class ShippingQuote:
    provider: str
    cost: float
    estimated_days: int
    features: list


class ShippingStrategy(ABC):
    
    @property
    @abstractmethod
    def provider_name(self) -> str:
        pass
    
    @abstractmethod
    def calculate_cost(self, weight_kg: float, distance_km: float) -> float:
        pass
    
    @abstractmethod
    def get_estimated_days(self, distance_km: float) -> int:
        pass
    
    @abstractmethod
    def get_features(self) -> list:
        pass
    
    def get_quote(self, weight_kg: float, distance_km: float) -> ShippingQuote:
        return ShippingQuote(
            provider=self.provider_name,
            cost=self.calculate_cost(weight_kg, distance_km),
            estimated_days=self.get_estimated_days(distance_km),
            features=self.get_features()
        )


class JNERegularStrategy(ShippingStrategy):
    
    @property
    def provider_name(self) -> str:
        return "JNE Regular"
    
    def calculate_cost(self, weight_kg: float, distance_km: float) -> float:
        return 9000 + weight_kg * 2500
    
    def get_estimated_days(self, distance_km: float) -> int:
        if distance_km < 100: return 2
        if distance_km < 500: return 4
        return 6
    
    def get_features(self) -> list:
        return ["Tracking", "Insurance"]


class JNEExpressStrategy(ShippingStrategy):
    
    @property
    def provider_name(self) -> str:
        return "JNE YES"
    
    def calculate_cost(self, weight_kg: float, distance_km: float) -> float:
        return 25000 + weight_kg * 5000
    
    def get_estimated_days(self, distance_km: float) -> int:
        return 1
    
    def get_features(self) -> list:
        return ["Next Day", "Priority", "Full Tracking"]


class JNTStrategy(ShippingStrategy):
    
    @property
    def provider_name(self) -> str:
        return "J&T Express"
    
    def calculate_cost(self, weight_kg: float, distance_km: float) -> float:
        return 8000 + weight_kg * 2000
    
    def get_estimated_days(self, distance_km: float) -> int:
        if distance_km < 100: return 2
        if distance_km < 500: return 3
        return 5
    
    def get_features(self) -> list:
        return ["Real-time Tracking", "Free Pickup"]


class GoSendStrategy(ShippingStrategy):
    
    MAX_DISTANCE = 40
    
    @property
    def provider_name(self) -> str:
        return "GoSend"
    
    def calculate_cost(self, weight_kg: float, distance_km: float) -> float:
        if distance_km > self.MAX_DISTANCE:
            return -1
        return 15000 + distance_km * 2500
    
    def get_estimated_days(self, distance_km: float) -> int:
        return 0
    
    def get_features(self) -> list:
        return ["Same Day", "GPS Tracking", "Photo Proof"]


class SiCepatStrategy(ShippingStrategy):
    
    @property
    def provider_name(self) -> str:
        return "SiCepat"
    
    def calculate_cost(self, weight_kg: float, distance_km: float) -> float:
        return 7500 + weight_kg * 1800
    
    def get_estimated_days(self, distance_km: float) -> int:
        if distance_km < 100: return 1
        if distance_km < 500: return 3
        return 5
    
    def get_features(self) -> list:
        return ["Fast", "COD Available"]


class ShippingContext:
    
    def __init__(self, strategy: ShippingStrategy = None):
        self._strategy = strategy
    
    def set_strategy(self, strategy: ShippingStrategy):
        self._strategy = strategy
    
    def get_quote(self, weight_kg: float, distance_km: float) -> Optional[ShippingQuote]:
        if not self._strategy:
            return None
        return self._strategy.get_quote(weight_kg, distance_km)


class ShippingCalculator:
    
    _strategies = [JNERegularStrategy(), JNEExpressStrategy(), JNTStrategy(), GoSendStrategy(), SiCepatStrategy()]
    
    @classmethod
    def get_all_quotes(cls, weight_kg: float, distance_km: float) -> list:
        quotes = [s.get_quote(weight_kg, distance_km) for s in cls._strategies]
        return sorted([q for q in quotes if q.cost > 0], key=lambda q: q.cost)
    
    @classmethod
    def get_cheapest(cls, weight_kg: float, distance_km: float) -> Optional[ShippingQuote]:
        quotes = cls.get_all_quotes(weight_kg, distance_km)
        return quotes[0] if quotes else None
    
    @classmethod
    def get_fastest(cls, weight_kg: float, distance_km: float) -> Optional[ShippingQuote]:
        quotes = cls.get_all_quotes(weight_kg, distance_km)
        return min(quotes, key=lambda q: q.estimated_days) if quotes else None


def demo():
    print("=" * 60)
    print("STRATEGY PATTERN - Shipping Strategy Demo")
    print("=" * 60)
    
    weight, distance = 2.5, 150
    print(f"\nPackage: {weight}kg, Distance: {distance}km")
    
    print("\n--- All Options ---")
    for q in ShippingCalculator.get_all_quotes(weight, distance):
        print(f"  {q.provider}: Rp{q.cost:,.0f} ({q.estimated_days}d)")
    
    print("\n--- Recommendations ---")
    cheapest = ShippingCalculator.get_cheapest(weight, distance)
    fastest = ShippingCalculator.get_fastest(weight, distance)
    print(f"  Cheapest: {cheapest.provider} - Rp{cheapest.cost:,.0f}")
    print(f"  Fastest: {fastest.provider} - {fastest.estimated_days}d")
    
    print("\n--- Context Usage ---")
    ctx = ShippingContext(JNEExpressStrategy())
    quote = ctx.get_quote(weight, distance)
    print(f"  Selected: {quote.provider} - Rp{quote.cost:,.0f}")
    
    print("\n" + "=" * 60)


if __name__ == "__main__":
    demo()
