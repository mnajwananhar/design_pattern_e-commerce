"""
Composite Pattern - Product Category Hierarchy
Domain: E-Commerce
"""
from abc import ABC, abstractmethod
from typing import List, Optional, Iterator
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from models.product import Product


class CategoryComponent(ABC):
    
    def __init__(self, name: str, description: str = ""):
        self._name = name
        self._description = description
        self._parent: Optional['CategoryComponent'] = None
    
    @property
    def name(self) -> str:
        return self._name
    
    @property
    def parent(self) -> Optional['CategoryComponent']:
        return self._parent
    
    @parent.setter
    def parent(self, parent: 'CategoryComponent'):
        self._parent = parent
    
    @abstractmethod
    def get_price_range(self) -> tuple:
        pass
    
    @abstractmethod
    def get_product_count(self) -> int:
        pass
    
    @abstractmethod
    def display(self, indent: int = 0) -> str:
        pass
    
    @abstractmethod
    def find_products_by_price(self, min_price: float, max_price: float) -> List[Product]:
        pass
    
    def get_path(self) -> str:
        if self._parent:
            return f"{self._parent.get_path()} > {self._name}"
        return self._name
    
    def is_composite(self) -> bool:
        return False


class ProductLeaf(CategoryComponent):
    
    def __init__(self, product: Product):
        super().__init__(name=product.name, description=product.description)
        self._product = product
    
    @property
    def product(self) -> Product:
        return self._product
    
    def get_price_range(self) -> tuple:
        return (self._product.price, self._product.price)
    
    def get_product_count(self) -> int:
        return 1
    
    def display(self, indent: int = 0) -> str:
        return f"{'  ' * indent}📦 {self._product.name} - Rp{self._product.price:,.0f}"
    
    def find_products_by_price(self, min_price: float, max_price: float) -> List[Product]:
        if min_price <= self._product.price <= max_price:
            return [self._product]
        return []


class Category(CategoryComponent):
    
    def __init__(self, name: str, description: str = ""):
        super().__init__(name, description)
        self._children: List[CategoryComponent] = []
    
    def add(self, component: CategoryComponent):
        component.parent = self
        self._children.append(component)
    
    def remove(self, component: CategoryComponent):
        component.parent = None
        self._children.remove(component)
    
    def get_children(self) -> List[CategoryComponent]:
        return self._children.copy()
    
    def get_child(self, name: str) -> Optional[CategoryComponent]:
        for child in self._children:
            if child.name == name:
                return child
        return None
    
    def is_composite(self) -> bool:
        return True
    
    def get_price_range(self) -> tuple:
        if not self._children:
            return (0, 0)
        min_prices, max_prices = [], []
        for child in self._children:
            c_min, c_max = child.get_price_range()
            if c_min > 0:
                min_prices.append(c_min)
            if c_max > 0:
                max_prices.append(c_max)
        if not min_prices:
            return (0, 0)
        return (min(min_prices), max(max_prices))
    
    def get_product_count(self) -> int:
        return sum(child.get_product_count() for child in self._children)
    
    def display(self, indent: int = 0) -> str:
        lines = [f"{'  ' * indent}📁 {self._name} ({self.get_product_count()} products)"]
        for child in self._children:
            lines.append(child.display(indent + 1))
        return "\n".join(lines)
    
    def find_products_by_price(self, min_price: float, max_price: float) -> List[Product]:
        products = []
        for child in self._children:
            products.extend(child.find_products_by_price(min_price, max_price))
        return products
    
    def get_all_products(self) -> List[Product]:
        products = []
        for child in self._children:
            if isinstance(child, ProductLeaf):
                products.append(child.product)
            elif isinstance(child, Category):
                products.extend(child.get_all_products())
        return products
    
    def get_subcategories(self) -> List['Category']:
        return [c for c in self._children if isinstance(c, Category)]
    
    def walk(self) -> Iterator[CategoryComponent]:
        for child in self._children:
            yield child
            if isinstance(child, Category):
                yield from child.walk()


class CategoryManager:
    
    def __init__(self):
        self._root = Category("All Categories")
    
    @property
    def root(self) -> Category:
        return self._root
    
    def create_category_path(self, path: str) -> Category:
        parts = path.split("/")
        current = self._root
        for part in parts:
            part = part.strip()
            if not part:
                continue
            existing = current.get_child(part)
            if existing and isinstance(existing, Category):
                current = existing
            else:
                new_cat = Category(part)
                current.add(new_cat)
                current = new_cat
        return current
    
    def find_category(self, name: str) -> Optional[Category]:
        for component in self._root.walk():
            if isinstance(component, Category) and component.name == name:
                return component
        return None
    
    def add_product_to_category(self, product: Product, category_path: str):
        category = self.create_category_path(category_path)
        category.add(ProductLeaf(product))
    
    def display_tree(self) -> str:
        return self._root.display()


def demo():
    print("=" * 60)
    print("COMPOSITE PATTERN - Category Hierarchy Demo")
    print("=" * 60)
    
    from models.product import Electronics, Fashion
    
    products = [
        Electronics(id="E001", name="Gaming Laptop", price=15000000, category="Electronics"),
        Electronics(id="E002", name="Wireless Mouse", price=350000, category="Electronics"),
        Electronics(id="E003", name="Smartphone", price=8000000, category="Electronics"),
        Fashion(id="F001", name="Cotton T-Shirt", price=150000, category="Fashion"),
        Fashion(id="F002", name="Jeans", price=450000, category="Fashion"),
    ]
    
    manager = CategoryManager()
    manager.add_product_to_category(products[0], "Electronics/Computers/Laptops")
    manager.add_product_to_category(products[1], "Electronics/Computers/Accessories")
    manager.add_product_to_category(products[2], "Electronics/Mobile")
    manager.add_product_to_category(products[3], "Fashion/Clothing")
    manager.add_product_to_category(products[4], "Fashion/Clothing")
    
    print("\n--- Category Tree ---")
    print(manager.display_tree())
    
    electronics = manager.find_category("Electronics")
    if electronics:
        print(f"\n{electronics.name}: {electronics.get_product_count()} products")
        min_p, max_p = electronics.get_price_range()
        print(f"Price: Rp{min_p:,.0f} - Rp{max_p:,.0f}")
    
    print("\n--- Products Rp100k - Rp500k ---")
    for p in manager.root.find_products_by_price(100000, 500000):
        print(f"  {p.name}: Rp{p.price:,.0f}")
    
    print("\n" + "=" * 60)


if __name__ == "__main__":
    demo()
