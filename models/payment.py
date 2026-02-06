"""
Payment Model for E-Commerce Design Pattern Implementation
"""
from dataclasses import dataclass, field
from typing import Optional
from datetime import datetime
from enum import Enum
from abc import ABC, abstractmethod


class PaymentStatus(Enum):
    """Payment status enumeration"""
    PENDING = "pending"
    PROCESSING = "processing"
    SUCCESS = "success"
    FAILED = "failed"
    REFUNDED = "refunded"


class PaymentMethod(Enum):
    """Payment method enumeration"""
    CREDIT_CARD = "credit_card"
    BANK_TRANSFER = "bank_transfer"
    E_WALLET = "e_wallet"
    COD = "cod"


@dataclass
class Payment:
    """Payment class"""
    id: str
    order_id: str
    amount: float
    method: PaymentMethod
    status: PaymentStatus = PaymentStatus.PENDING
    transaction_id: str = ""
    created_at: datetime = field(default_factory=datetime.now)
    paid_at: Optional[datetime] = None
    
    def mark_as_paid(self, transaction_id: str):
        """Mark payment as successful"""
        self.status = PaymentStatus.SUCCESS
        self.transaction_id = transaction_id
        self.paid_at = datetime.now()
    
    def mark_as_failed(self):
        """Mark payment as failed"""
        self.status = PaymentStatus.FAILED
    
    def refund(self):
        """Refund the payment"""
        if self.status == PaymentStatus.SUCCESS:
            self.status = PaymentStatus.REFUNDED


@dataclass
class CreditCardInfo:
    """Credit card information"""
    card_number: str
    card_holder: str
    expiry_month: int
    expiry_year: int
    cvv: str
    
    def get_masked_number(self) -> str:
        """Get masked card number"""
        return f"****-****-****-{self.card_number[-4:]}"


@dataclass
class EWalletInfo:
    """E-Wallet information"""
    provider: str  # e.g., "GoPay", "OVO", "Dana"
    phone_number: str
    
    def get_masked_phone(self) -> str:
        """Get masked phone number"""
        return f"{self.phone_number[:4]}****{self.phone_number[-3:]}"


@dataclass
class BankTransferInfo:
    """Bank transfer information"""
    bank_name: str
    account_number: str
    account_holder: str
    
    def get_masked_account(self) -> str:
        """Get masked account number"""
        return f"****{self.account_number[-4:]}"
