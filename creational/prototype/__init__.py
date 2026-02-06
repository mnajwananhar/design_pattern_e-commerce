"""
Creational Pattern: Prototype
"""
from .product_prototype import (
    ProductPrototype,
    CloneableElectronics,
    CloneableFashion,
    CloneableFood,
    CloneableFurniture,
    ProductPrototypeRegistry,
    ProductVariantGenerator
)

__all__ = [
    'ProductPrototype',
    'CloneableElectronics',
    'CloneableFashion',
    'CloneableFood',
    'CloneableFurniture',
    'ProductPrototypeRegistry',
    'ProductVariantGenerator'
]
