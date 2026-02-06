"""
Structural Pattern: Decorator
"""
from .product_decorator import (
    OrderableProduct,
    BasicProduct,
    ProductDecorator,
    GiftWrapDecorator,
    InsuranceDecorator,
    ExpressDeliveryDecorator,
    ExtendedWarrantyDecorator,
    PriorityPackagingDecorator,
    DiscountDecorator,
    print_order_summary
)

__all__ = [
    'OrderableProduct',
    'BasicProduct',
    'ProductDecorator',
    'GiftWrapDecorator',
    'InsuranceDecorator',
    'ExpressDeliveryDecorator',
    'ExtendedWarrantyDecorator',
    'PriorityPackagingDecorator',
    'DiscountDecorator',
    'print_order_summary'
]
