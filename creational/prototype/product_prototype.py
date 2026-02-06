"""
Prototype Pattern - Product Prototype
Domain: E-Commerce
"""
from abc import ABC, abstractmethod
from typing import Dict, Optional
import copy
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from models.product import Product, Electronics, Fashion, Food, Furniture


class ProductPrototype(ABC):
    
    @abstractmethod
    def clone(self) -> 'ProductPrototype':
        pass
    
    @abstractmethod
    def clone_with_modifications(self, **kwargs) -> 'ProductPrototype':
        pass


class CloneableElectronics(Electronics, ProductPrototype):
    
    def clone(self) -> 'CloneableElectronics':
        return copy.deepcopy(self)
    
    def clone_with_modifications(self, **kwargs) -> 'CloneableElectronics':
        cloned = self.clone()
        for key, value in kwargs.items():
            if hasattr(cloned, key):
                setattr(cloned, key, value)
        return cloned


class CloneableFashion(Fashion, ProductPrototype):
    
    def clone(self) -> 'CloneableFashion':
        return copy.deepcopy(self)
    
    def clone_with_modifications(self, **kwargs) -> 'CloneableFashion':
        cloned = self.clone()
        for key, value in kwargs.items():
            if hasattr(cloned, key):
                setattr(cloned, key, value)
        return cloned


class CloneableFood(Food, ProductPrototype):
    
    def clone(self) -> 'CloneableFood':
        return copy.deepcopy(self)
    
    def clone_with_modifications(self, **kwargs) -> 'CloneableFood':
        cloned = self.clone()
        for key, value in kwargs.items():
            if hasattr(cloned, key):
                setattr(cloned, key, value)
        return cloned


class CloneableFurniture(Furniture, ProductPrototype):
    
    def clone(self) -> 'CloneableFurniture':
        return copy.deepcopy(self)
    
    def clone_with_modifications(self, **kwargs) -> 'CloneableFurniture':
        cloned = self.clone()
        for key, value in kwargs.items():
            if hasattr(cloned, key):
                setattr(cloned, key, value)
        return cloned


class ProductPrototypeRegistry:
    
    def __init__(self):
        self._prototypes: Dict[str, ProductPrototype] = {}
    
    def register(self, key: str, prototype: ProductPrototype):
        self._prototypes[key] = prototype
    
    def unregister(self, key: str):
        if key in self._prototypes:
            del self._prototypes[key]
    
    def clone(self, key: str) -> Optional[ProductPrototype]:
        if key in self._prototypes:
            return self._prototypes[key].clone()
        return None
    
    def clone_with_modifications(self, key: str, **kwargs) -> Optional[ProductPrototype]:
        if key in self._prototypes:
            return self._prototypes[key].clone_with_modifications(**kwargs)
        return None
    
    def list_prototypes(self) -> list:
        return list(self._prototypes.keys())


class ProductVariantGenerator:
    
    @staticmethod
    def generate_color_variants(base_product: CloneableFashion, colors: list) -> list:
        variants = []
        for color in colors:
            variant = base_product.clone_with_modifications(
                id=f"{base_product.id}-{color.upper()[:3]}",
                color=color
            )
            variants.append(variant)
        return variants
    
    @staticmethod
    def generate_size_variants(base_product: CloneableFashion, sizes: list) -> list:
        variants = []
        for size in sizes:
            variant = base_product.clone_with_modifications(
                id=f"{base_product.id}-{size}",
                size=size
            )
            variants.append(variant)
        return variants
    
    @staticmethod
    def generate_sale_variant(product: ProductPrototype, discount_percent: float) -> ProductPrototype:
        original_price = product.price if hasattr(product, 'price') else 0
        sale_price = original_price * (1 - discount_percent / 100)
        return product.clone_with_modifications(
            id=f"{product.id}-SALE",
            price=sale_price
        )


def demo():
    print("=" * 60)
    print("PROTOTYPE PATTERN - Product Prototype Demo")
    print("=" * 60)
    
    print("\n--- Creating Base Prototypes ---")
    
    laptop_prototype = CloneableElectronics(
        id="ELEC-LAPTOP-BASE", name="Premium Laptop", price=12000000,
        category="Electronics", description="High-performance laptop",
        stock=100, warranty_months=24, voltage="220V"
    )
    print(f"Created: {laptop_prototype.get_info()}")
    
    tshirt_prototype = CloneableFashion(
        id="FASH-TSHIRT-BASE", name="Premium Cotton T-Shirt", price=150000,
        category="Fashion", description="Comfortable everyday wear",
        stock=500, size="M", color="White", material="100% Cotton"
    )
    print(f"Created: {tshirt_prototype.get_info()}")
    
    print("\n--- Clone with Modifications ---")
    gaming_laptop = laptop_prototype.clone_with_modifications(
        id="ELEC-GAMING-001", name="Gaming Laptop", price=18000000
    )
    print(f"Modified clone: {gaming_laptop.get_info()}")
    
    print("\n--- Using Registry ---")
    registry = ProductPrototypeRegistry()
    registry.register("laptop-premium", laptop_prototype)
    registry.register("tshirt-basic", tshirt_prototype)
    print(f"Registered: {registry.list_prototypes()}")
    
    budget_laptop = registry.clone_with_modifications(
        "laptop-premium", id="ELEC-BUDGET-001", name="Budget Laptop", price=7000000
    )
    print(f"From registry: {budget_laptop.get_info()}")
    
    print("\n--- Generating Variants ---")
    color_variants = ProductVariantGenerator.generate_color_variants(
        tshirt_prototype, ["Red", "Navy Blue", "Black"]
    )
    for v in color_variants:
        print(f"  - {v.get_info()}")
    
    print("\n" + "=" * 60)


if __name__ == "__main__":
    demo()
