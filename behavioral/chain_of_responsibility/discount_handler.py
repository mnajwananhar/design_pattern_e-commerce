"""
Chain of Responsibility Pattern - Discount Handler
Domain: E-Commerce
"""
from abc import ABC, abstractmethod
from typing import Optional, List
from dataclasses import dataclass, field
from enum import Enum


class DiscountType(Enum):
    MEMBER = "member"
    VOUCHER = "voucher"
    BULK = "bulk"
    FIRST_ORDER = "first_order"


@dataclass
class DiscountRequest:
    subtotal: float
    user_id: str
    membership_level: str
    voucher_code: str = ""
    is_first_order: bool = False
    item_count: int = 1
    applied_discounts: List[dict] = field(default_factory=list)
    
    @property
    def total_discount(self) -> float:
        return sum(d['amount'] for d in self.applied_discounts)
    
    @property
    def final_amount(self) -> float:
        return max(0, self.subtotal - self.total_discount)
    
    def apply_discount(self, dtype: DiscountType, amount: float, description: str):
        self.applied_discounts.append({'type': dtype.value, 'amount': amount, 'description': description})


class DiscountHandler(ABC):
    
    def __init__(self):
        self._next: Optional['DiscountHandler'] = None
    
    def set_next(self, handler: 'DiscountHandler') -> 'DiscountHandler':
        self._next = handler
        return handler
    
    @abstractmethod
    def handle(self, request: DiscountRequest) -> DiscountRequest:
        pass
    
    def pass_to_next(self, request: DiscountRequest) -> DiscountRequest:
        return self._next.handle(request) if self._next else request


class MemberDiscountHandler(DiscountHandler):
    
    RATES = {'bronze': 0, 'silver': 0.05, 'gold': 0.10, 'platinum': 0.15}
    
    def handle(self, request: DiscountRequest) -> DiscountRequest:
        level = request.membership_level.lower()
        rate = self.RATES.get(level, 0)
        
        if rate > 0:
            amount = request.subtotal * rate
            request.apply_discount(DiscountType.MEMBER, amount, f"Member {level.title()} ({int(rate*100)}%)")
            print(f"  [Member] {int(rate*100)}% discount: -Rp{amount:,.0f}")
        
        return self.pass_to_next(request)


class VoucherDiscountHandler(DiscountHandler):
    
    VOUCHERS = {
        'HEMAT10': {'type': 'percent', 'value': 10, 'min': 100000},
        'DISKON50K': {'type': 'fixed', 'value': 50000, 'min': 500000},
        'FLASH25': {'type': 'percent', 'value': 25, 'min': 200000}
    }
    
    def handle(self, request: DiscountRequest) -> DiscountRequest:
        code = request.voucher_code.upper()
        
        if code and code in self.VOUCHERS:
            v = self.VOUCHERS[code]
            if request.subtotal >= v['min']:
                amount = request.subtotal * v['value'] / 100 if v['type'] == 'percent' else v['value']
                request.apply_discount(DiscountType.VOUCHER, amount, f"Voucher {code}")
                print(f"  [Voucher] {code}: -Rp{amount:,.0f}")
        
        return self.pass_to_next(request)


class BulkDiscountHandler(DiscountHandler):
    
    THRESHOLDS = [(10, 0.05), (20, 0.10), (50, 0.15)]
    
    def handle(self, request: DiscountRequest) -> DiscountRequest:
        rate = 0
        for threshold, r in reversed(self.THRESHOLDS):
            if request.item_count >= threshold:
                rate = r
                break
        
        if rate > 0:
            amount = request.subtotal * rate
            request.apply_discount(DiscountType.BULK, amount, f"Bulk {int(rate*100)}%")
            print(f"  [Bulk] {int(rate*100)}% off: -Rp{amount:,.0f}")
        
        return self.pass_to_next(request)


class FirstOrderHandler(DiscountHandler):
    
    BONUS = 25000
    
    def handle(self, request: DiscountRequest) -> DiscountRequest:
        if request.is_first_order:
            request.apply_discount(DiscountType.FIRST_ORDER, self.BONUS, "First Order")
            print(f"  [FirstOrder] Bonus: -Rp{self.BONUS:,.0f}")
        
        return self.pass_to_next(request)


class MaxDiscountHandler(DiscountHandler):
    
    MAX_RATE = 0.50
    
    def handle(self, request: DiscountRequest) -> DiscountRequest:
        max_discount = request.subtotal * self.MAX_RATE
        if request.total_discount > max_discount:
            excess = request.total_discount - max_discount
            if request.applied_discounts:
                last = request.applied_discounts[-1]
                last['amount'] -= excess
                last['description'] += " (capped)"
            print(f"  [MaxCap] Capped at {int(self.MAX_RATE*100)}%")
        
        return self.pass_to_next(request)


class DiscountChainBuilder:
    
    @staticmethod
    def build_standard_chain() -> DiscountHandler:
        member = MemberDiscountHandler()
        voucher = VoucherDiscountHandler()
        bulk = BulkDiscountHandler()
        first = FirstOrderHandler()
        cap = MaxDiscountHandler()
        
        member.set_next(voucher).set_next(bulk).set_next(first).set_next(cap)
        return member


def demo():
    print("=" * 60)
    print("CHAIN OF RESPONSIBILITY - Discount Handler Demo")
    print("=" * 60)
    
    chain = DiscountChainBuilder.build_standard_chain()
    
    print("\n--- Case 1: Gold + Voucher ---")
    req1 = DiscountRequest(subtotal=1000000, user_id="U001", membership_level="gold", voucher_code="HEMAT10")
    chain.handle(req1)
    print(f"\nSubtotal: Rp{req1.subtotal:,.0f}")
    for d in req1.applied_discounts:
        print(f"  - {d['description']}: -Rp{d['amount']:,.0f}")
    print(f"Final: Rp{req1.final_amount:,.0f}")
    
    print("\n--- Case 2: First Order + Bulk ---")
    req2 = DiscountRequest(subtotal=2000000, user_id="U002", membership_level="bronze", is_first_order=True, item_count=25)
    chain.handle(req2)
    print(f"\nSubtotal: Rp{req2.subtotal:,.0f}")
    for d in req2.applied_discounts:
        print(f"  - {d['description']}: -Rp{d['amount']:,.0f}")
    print(f"Final: Rp{req2.final_amount:,.0f}")
    
    print("\n" + "=" * 60)


if __name__ == "__main__":
    demo()
