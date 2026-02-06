"""
Base Product Model for E-Commerce Design Pattern Implementation
"""
from dataclasses import dataclass, field
from typing import Optional
from abc import ABC, abstractmethod
import copy


@dataclass
class Product:
    """Base product class"""
    id: str
    name: str
    price: float
    category: str
    description: str = ""
    stock: int = 0
    image_url: str = ""
    
    def clone(self) -> 'Product':
        """Create a deep copy of the product"""
        return copy.deepcopy(self)
    
    def get_info(self) -> str:
        return f"{self.name} - Rp{self.price:,.0f}"


@dataclass
class Electronics(Product):
    """Electronics product type"""
    warranty_months: int = 12
    voltage: str = "220V"
    
    def get_info(self) -> str:
        return f"[Electronics] {self.name} - Rp{self.price:,.0f} (Warranty: {self.warranty_months} months)"


@dataclass
class Fashion(Product):
    """Fashion product type"""
    size: str = "M"
    color: str = "Black"
    material: str = "Cotton"
    
    def get_info(self) -> str:
        return f"[Fashion] {self.name} - Rp{self.price:,.0f} (Size: {self.size}, Color: {self.color})"


@dataclass
class Food(Product):
    """Food product type"""
    expiry_date: str = ""
    weight_grams: int = 0
    is_halal: bool = True
    
    def get_info(self) -> str:
        return f"[Food] {self.name} - Rp{self.price:,.0f} (Weight: {self.weight_grams}g)"


@dataclass
class Furniture(Product):
    """Furniture product type"""
    dimensions: str = ""
    material: str = "Wood"
    assembly_required: bool = False
    
    def get_info(self) -> str:
        return f"[Furniture] {self.name} - Rp{self.price:,.0f} (Material: {self.material})"
