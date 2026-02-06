"""
User Model for E-Commerce Design Pattern Implementation
"""
from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime
from enum import Enum


class MembershipLevel(Enum):
    """Membership level enumeration"""
    BRONZE = "bronze"
    SILVER = "silver"
    GOLD = "gold"
    PLATINUM = "platinum"


@dataclass
class Address:
    """User address"""
    id: str
    label: str  # e.g., "Home", "Office"
    recipient_name: str
    phone: str
    street: str
    city: str
    province: str
    postal_code: str
    is_default: bool = False
    
    def get_full_address(self) -> str:
        return f"{self.street}, {self.city}, {self.province} {self.postal_code}"


@dataclass
class User:
    """User class"""
    id: str
    email: str
    name: str
    phone: str = ""
    membership: MembershipLevel = MembershipLevel.BRONZE
    addresses: List[Address] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    total_spending: float = 0.0
    
    def get_default_address(self) -> Optional[Address]:
        """Get default address"""
        for addr in self.addresses:
            if addr.is_default:
                return addr
        return self.addresses[0] if self.addresses else None
    
    def add_address(self, address: Address):
        """Add new address"""
        if address.is_default:
            # Remove default from other addresses
            for addr in self.addresses:
                addr.is_default = False
        self.addresses.append(address)
    
    def get_discount_percentage(self) -> float:
        """Get discount percentage based on membership level"""
        discounts = {
            MembershipLevel.BRONZE: 0.0,
            MembershipLevel.SILVER: 5.0,
            MembershipLevel.GOLD: 10.0,
            MembershipLevel.PLATINUM: 15.0
        }
        return discounts.get(self.membership, 0.0)
