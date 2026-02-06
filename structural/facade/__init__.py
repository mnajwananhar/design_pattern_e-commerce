"""
Structural Pattern: Facade
"""
from .checkout_facade import (
    InventoryService,
    PaymentService,
    ShippingService,
    NotificationService,
    DiscountService,
    CheckoutResult,
    CheckoutFacade
)

__all__ = [
    'InventoryService',
    'PaymentService',
    'ShippingService',
    'NotificationService',
    'DiscountService',
    'CheckoutResult',
    'CheckoutFacade'
]
