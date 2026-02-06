"""
Abstract Factory Pattern - Product Factory
Domain: E-Commerce
"""
from abc import ABC, abstractmethod
from typing import List
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from models.product import Product, Electronics, Fashion, Food, Furniture


class ProductFactory(ABC):
    
    @abstractmethod
    def create_product(self, id: str, name: str, price: float, **kwargs) -> Product:
        pass
    
    @abstractmethod
    def get_category_name(self) -> str:
        pass
    
    @abstractmethod
    def get_default_attributes(self) -> dict:
        pass


class ElectronicsFactory(ProductFactory):
    
    def create_product(self, id: str, name: str, price: float, **kwargs) -> Electronics:
        return Electronics(
            id=id,
            name=name,
            price=price,
            category="Electronics",
            description=kwargs.get('description', ''),
            stock=kwargs.get('stock', 0),
            warranty_months=kwargs.get('warranty_months', 12),
            voltage=kwargs.get('voltage', '220V')
        )
    
    def get_category_name(self) -> str:
        return "Electronics"
    
    def get_default_attributes(self) -> dict:
        return {'warranty_months': 12, 'voltage': '220V'}


class FashionFactory(ProductFactory):
    
    def create_product(self, id: str, name: str, price: float, **kwargs) -> Fashion:
        return Fashion(
            id=id,
            name=name,
            price=price,
            category="Fashion",
            description=kwargs.get('description', ''),
            stock=kwargs.get('stock', 0),
            size=kwargs.get('size', 'M'),
            color=kwargs.get('color', 'Black'),
            material=kwargs.get('material', 'Cotton')
        )
    
    def get_category_name(self) -> str:
        return "Fashion"
    
    def get_default_attributes(self) -> dict:
        return {'size': 'M', 'color': 'Black', 'material': 'Cotton'}


class FoodFactory(ProductFactory):
    
    def create_product(self, id: str, name: str, price: float, **kwargs) -> Food:
        return Food(
            id=id,
            name=name,
            price=price,
            category="Food",
            description=kwargs.get('description', ''),
            stock=kwargs.get('stock', 0),
            expiry_date=kwargs.get('expiry_date', ''),
            weight_grams=kwargs.get('weight_grams', 0),
            is_halal=kwargs.get('is_halal', True)
        )
    
    def get_category_name(self) -> str:
        return "Food"
    
    def get_default_attributes(self) -> dict:
        return {'expiry_date': '', 'weight_grams': 0, 'is_halal': True}


class FurnitureFactory(ProductFactory):
    
    def create_product(self, id: str, name: str, price: float, **kwargs) -> Furniture:
        return Furniture(
            id=id,
            name=name,
            price=price,
            category="Furniture",
            description=kwargs.get('description', ''),
            stock=kwargs.get('stock', 0),
            dimensions=kwargs.get('dimensions', ''),
            material=kwargs.get('material', 'Wood'),
            assembly_required=kwargs.get('assembly_required', False)
        )
    
    def get_category_name(self) -> str:
        return "Furniture"
    
    def get_default_attributes(self) -> dict:
        return {'dimensions': '', 'material': 'Wood', 'assembly_required': False}


class ProductFactoryProvider:
    
    _factories = {
        'electronics': ElectronicsFactory,
        'fashion': FashionFactory,
        'food': FoodFactory,
        'furniture': FurnitureFactory
    }
    
    @classmethod
    def get_factory(cls, category: str) -> ProductFactory:
        category_lower = category.lower()
        if category_lower not in cls._factories:
            raise ValueError(f"Unknown product category: {category}")
        return cls._factories[category_lower]()
    
    @classmethod
    def get_available_categories(cls) -> List[str]:
        return list(cls._factories.keys())


def demo():
    print("=" * 60)
    print("ABSTRACT FACTORY PATTERN - Product Factory Demo")
    print("=" * 60)
    
    print("\nAvailable categories:", ProductFactoryProvider.get_available_categories())
    
    print("\n--- Creating Products ---")
    
    electronics_factory = ProductFactoryProvider.get_factory('electronics')
    laptop = electronics_factory.create_product(
        id="ELEC-001", name="Gaming Laptop", price=15000000,
        warranty_months=24, voltage="220V"
    )
    print(laptop.get_info())
    
    fashion_factory = ProductFactoryProvider.get_factory('fashion')
    shirt = fashion_factory.create_product(
        id="FASH-001", name="Cotton T-Shirt", price=150000,
        size="L", color="Navy Blue", material="Premium Cotton"
    )
    print(shirt.get_info())
    
    food_factory = ProductFactoryProvider.get_factory('food')
    snack = food_factory.create_product(
        id="FOOD-001", name="Indomie Goreng", price=3500,
        weight_grams=85, is_halal=True
    )
    print(snack.get_info())
    
    furniture_factory = ProductFactoryProvider.get_factory('furniture')
    chair = furniture_factory.create_product(
        id="FURN-001", name="Office Chair", price=2500000,
        material="Mesh & Steel", assembly_required=True
    )
    print(chair.get_info())
    
    print("\n" + "=" * 60)


if __name__ == "__main__":
    demo()
