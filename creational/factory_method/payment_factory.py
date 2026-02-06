"""
Factory Method Pattern - Payment Factory
Domain: E-Commerce
"""
from abc import ABC, abstractmethod
from typing import Dict
from datetime import datetime
import uuid
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from models.payment import Payment, PaymentStatus, PaymentMethod


class PaymentProcessor(ABC):
    
    @abstractmethod
    def process_payment(self, amount: float, payment_details: dict) -> Payment:
        pass
    
    @abstractmethod
    def validate_payment_details(self, payment_details: dict) -> bool:
        pass
    
    @abstractmethod
    def get_payment_method(self) -> PaymentMethod:
        pass
    
    @abstractmethod
    def get_processing_fee(self, amount: float) -> float:
        pass
    
    @abstractmethod
    def refund(self, payment: Payment) -> bool:
        pass


class CreditCardProcessor(PaymentProcessor):
    
    FEE_PERCENTAGE = 2.5
    
    def process_payment(self, amount: float, payment_details: dict) -> Payment:
        if not self.validate_payment_details(payment_details):
            return Payment(
                id=str(uuid.uuid4())[:8].upper(),
                order_id=payment_details.get('order_id', ''),
                amount=amount,
                method=PaymentMethod.CREDIT_CARD,
                status=PaymentStatus.FAILED
            )
        
        payment = Payment(
            id=str(uuid.uuid4())[:8].upper(),
            order_id=payment_details.get('order_id', ''),
            amount=amount + self.get_processing_fee(amount),
            method=PaymentMethod.CREDIT_CARD,
            status=PaymentStatus.SUCCESS,
            transaction_id=f"CC-{uuid.uuid4().hex[:12].upper()}",
            paid_at=datetime.now()
        )
        print(f"[CreditCard] Processing Rp{amount:,.0f} | Card: ****{payment_details.get('card_number', '')[-4:]}")
        return payment
    
    def validate_payment_details(self, payment_details: dict) -> bool:
        required = ['card_number', 'card_holder', 'expiry_month', 'expiry_year', 'cvv']
        return all(key in payment_details for key in required)
    
    def get_payment_method(self) -> PaymentMethod:
        return PaymentMethod.CREDIT_CARD
    
    def get_processing_fee(self, amount: float) -> float:
        return amount * (self.FEE_PERCENTAGE / 100)
    
    def refund(self, payment: Payment) -> bool:
        if payment.status == PaymentStatus.SUCCESS:
            payment.refund()
            print(f"[CreditCard] Refund processed: {payment.id}")
            return True
        return False


class EWalletProcessor(PaymentProcessor):
    
    SUPPORTED_WALLETS = ['gopay', 'ovo', 'dana', 'shopeepay', 'linkaja']
    FEE_PERCENTAGE = 1.5
    
    def process_payment(self, amount: float, payment_details: dict) -> Payment:
        if not self.validate_payment_details(payment_details):
            return Payment(
                id=str(uuid.uuid4())[:8].upper(),
                order_id=payment_details.get('order_id', ''),
                amount=amount,
                method=PaymentMethod.E_WALLET,
                status=PaymentStatus.FAILED
            )
        
        wallet = payment_details.get('wallet_provider', '').upper()
        payment = Payment(
            id=str(uuid.uuid4())[:8].upper(),
            order_id=payment_details.get('order_id', ''),
            amount=amount + self.get_processing_fee(amount),
            method=PaymentMethod.E_WALLET,
            status=PaymentStatus.SUCCESS,
            transaction_id=f"EW-{wallet}-{uuid.uuid4().hex[:8].upper()}",
            paid_at=datetime.now()
        )
        print(f"[E-Wallet] {wallet} payment Rp{amount:,.0f}")
        return payment
    
    def validate_payment_details(self, payment_details: dict) -> bool:
        wallet = payment_details.get('wallet_provider', '').lower()
        phone = payment_details.get('phone_number', '')
        return wallet in self.SUPPORTED_WALLETS and len(phone) >= 10
    
    def get_payment_method(self) -> PaymentMethod:
        return PaymentMethod.E_WALLET
    
    def get_processing_fee(self, amount: float) -> float:
        return amount * (self.FEE_PERCENTAGE / 100)
    
    def refund(self, payment: Payment) -> bool:
        if payment.status == PaymentStatus.SUCCESS:
            payment.refund()
            return True
        return False


class BankTransferProcessor(PaymentProcessor):
    
    SUPPORTED_BANKS = ['bca', 'mandiri', 'bni', 'bri', 'cimb', 'permata']
    FLAT_FEE = 4000
    
    def process_payment(self, amount: float, payment_details: dict) -> Payment:
        if not self.validate_payment_details(payment_details):
            return Payment(
                id=str(uuid.uuid4())[:8].upper(),
                order_id=payment_details.get('order_id', ''),
                amount=amount,
                method=PaymentMethod.BANK_TRANSFER,
                status=PaymentStatus.FAILED
            )
        
        bank = payment_details.get('bank_name', '').upper()
        payment = Payment(
            id=str(uuid.uuid4())[:8].upper(),
            order_id=payment_details.get('order_id', ''),
            amount=amount + self.get_processing_fee(amount),
            method=PaymentMethod.BANK_TRANSFER,
            status=PaymentStatus.PENDING,
            transaction_id=f"BT-{bank}-{uuid.uuid4().hex[:8].upper()}"
        )
        print(f"[BankTransfer] VA created: {bank} | Rp{amount:,.0f}")
        return payment
    
    def validate_payment_details(self, payment_details: dict) -> bool:
        return payment_details.get('bank_name', '').lower() in self.SUPPORTED_BANKS
    
    def get_payment_method(self) -> PaymentMethod:
        return PaymentMethod.BANK_TRANSFER
    
    def get_processing_fee(self, amount: float) -> float:
        return self.FLAT_FEE
    
    def refund(self, payment: Payment) -> bool:
        if payment.status == PaymentStatus.SUCCESS:
            payment.refund()
            return True
        return False


class CODProcessor(PaymentProcessor):
    
    COD_FEE = 5000
    
    def process_payment(self, amount: float, payment_details: dict) -> Payment:
        if not self.validate_payment_details(payment_details):
            return Payment(
                id=str(uuid.uuid4())[:8].upper(),
                order_id=payment_details.get('order_id', ''),
                amount=amount,
                method=PaymentMethod.COD,
                status=PaymentStatus.FAILED
            )
        
        payment = Payment(
            id=str(uuid.uuid4())[:8].upper(),
            order_id=payment_details.get('order_id', ''),
            amount=amount + self.get_processing_fee(amount),
            method=PaymentMethod.COD,
            status=PaymentStatus.PENDING,
            transaction_id=f"COD-{uuid.uuid4().hex[:8].upper()}"
        )
        print(f"[COD] Rp{amount:,.0f} | {payment_details.get('delivery_address', '')[:30]}...")
        return payment
    
    def validate_payment_details(self, payment_details: dict) -> bool:
        return len(payment_details.get('delivery_address', '')) > 0
    
    def get_payment_method(self) -> PaymentMethod:
        return PaymentMethod.COD
    
    def get_processing_fee(self, amount: float) -> float:
        return self.COD_FEE
    
    def refund(self, payment: Payment) -> bool:
        if payment.status == PaymentStatus.PENDING:
            payment.status = PaymentStatus.REFUNDED
            return True
        return False


class PaymentProcessorFactory(ABC):
    
    @abstractmethod
    def create_processor(self) -> PaymentProcessor:
        pass
    
    def process_payment(self, amount: float, order_id: str, payment_details: dict) -> Payment:
        processor = self.create_processor()
        payment_details['order_id'] = order_id
        fee = processor.get_processing_fee(amount)
        print(f"\nFee: Rp{fee:,.0f}")
        return processor.process_payment(amount, payment_details)


class CreditCardPaymentFactory(PaymentProcessorFactory):
    def create_processor(self) -> PaymentProcessor:
        return CreditCardProcessor()


class EWalletPaymentFactory(PaymentProcessorFactory):
    def create_processor(self) -> PaymentProcessor:
        return EWalletProcessor()


class BankTransferPaymentFactory(PaymentProcessorFactory):
    def create_processor(self) -> PaymentProcessor:
        return BankTransferProcessor()


class CODPaymentFactory(PaymentProcessorFactory):
    def create_processor(self) -> PaymentProcessor:
        return CODProcessor()


class PaymentFactoryProvider:
    
    _factories: Dict[str, type] = {
        'credit_card': CreditCardPaymentFactory,
        'e_wallet': EWalletPaymentFactory,
        'bank_transfer': BankTransferPaymentFactory,
        'cod': CODPaymentFactory
    }
    
    @classmethod
    def get_factory(cls, payment_method: str) -> PaymentProcessorFactory:
        method_lower = payment_method.lower()
        if method_lower not in cls._factories:
            raise ValueError(f"Unknown payment method: {payment_method}")
        return cls._factories[method_lower]()
    
    @classmethod
    def get_available_methods(cls) -> list:
        return list(cls._factories.keys())


def demo():
    print("=" * 60)
    print("FACTORY METHOD PATTERN - Payment Factory Demo")
    print("=" * 60)
    
    print("\nMethods:", PaymentFactoryProvider.get_available_methods())
    
    print("\n--- Credit Card ---")
    cc_factory = PaymentFactoryProvider.get_factory('credit_card')
    cc_payment = cc_factory.process_payment(1500000, "ORD-001", {
        'card_number': '4111111111111234',
        'card_holder': 'John Doe',
        'expiry_month': 12,
        'expiry_year': 2025,
        'cvv': '123'
    })
    print(f"Status: {cc_payment.status.value} | TxID: {cc_payment.transaction_id}")
    
    print("\n--- E-Wallet ---")
    ew_factory = PaymentFactoryProvider.get_factory('e_wallet')
    ew_payment = ew_factory.process_payment(250000, "ORD-002", {
        'wallet_provider': 'gopay',
        'phone_number': '081234567890'
    })
    print(f"Status: {ew_payment.status.value} | TxID: {ew_payment.transaction_id}")
    
    print("\n--- Bank Transfer ---")
    bt_factory = PaymentFactoryProvider.get_factory('bank_transfer')
    bt_payment = bt_factory.process_payment(5000000, "ORD-003", {'bank_name': 'bca'})
    print(f"Status: {bt_payment.status.value} | VA: {bt_payment.transaction_id}")
    
    print("\n--- COD ---")
    cod_factory = PaymentFactoryProvider.get_factory('cod')
    cod_payment = cod_factory.process_payment(350000, "ORD-004", {
        'delivery_address': 'Jl. Sudirman No. 123, Jakarta'
    })
    print(f"Status: {cod_payment.status.value}")
    
    print("\n" + "=" * 60)


if __name__ == "__main__":
    demo()
