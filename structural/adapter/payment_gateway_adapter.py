"""
Adapter Pattern - Payment Gateway Adapter
Domain: E-Commerce
"""
from abc import ABC, abstractmethod
from typing import Dict, Any
from datetime import datetime
import uuid
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


class PaymentGateway(ABC):
    
    @abstractmethod
    def create_transaction(self, order_id: str, amount: float, customer_email: str) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    def check_transaction_status(self, transaction_id: str) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    def process_refund(self, transaction_id: str, amount: float) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    def get_gateway_name(self) -> str:
        pass


class MidtransAPI:
    
    def charge(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return {
            'status_code': '201',
            'transaction_id': f"MT-{uuid.uuid4().hex[:12]}",
            'order_id': payload.get('transaction_details', {}).get('order_id'),
            'gross_amount': payload.get('transaction_details', {}).get('gross_amount'),
            'transaction_status': 'pending'
        }
    
    def status(self, order_id: str) -> Dict[str, Any]:
        return {
            'status_code': '200',
            'transaction_id': f"MT-{uuid.uuid4().hex[:12]}",
            'order_id': order_id,
            'transaction_status': 'settlement'
        }
    
    def refund_transaction(self, transaction_id: str, refund_amount: int) -> Dict[str, Any]:
        return {
            'status_code': '200',
            'transaction_id': transaction_id,
            'refund_key': f"REF-{uuid.uuid4().hex[:8]}",
            'refund_amount': refund_amount
        }


class XenditAPI:
    
    def create_invoice(self, external_id: str, amount: int, payer_email: str, description: str) -> Dict[str, Any]:
        return {
            'id': f"XD-{uuid.uuid4().hex[:16]}",
            'external_id': external_id,
            'status': 'PENDING',
            'amount': amount,
            'invoice_url': f"https://checkout.xendit.co/{uuid.uuid4().hex}"
        }
    
    def get_invoice(self, invoice_id: str) -> Dict[str, Any]:
        return {'id': invoice_id, 'status': 'PAID'}
    
    def create_refund(self, invoice_id: str, amount: int, reason: str) -> Dict[str, Any]:
        return {
            'id': f"XDR-{uuid.uuid4().hex[:12]}",
            'invoice_id': invoice_id,
            'amount': amount,
            'status': 'COMPLETED'
        }


class StripeAPI:
    
    def create_payment_intent(self, amount: int, currency: str, receipt_email: str, metadata: Dict) -> Dict[str, Any]:
        return {
            'id': f"pi_{uuid.uuid4().hex[:24]}",
            'amount': amount,
            'currency': currency,
            'status': 'requires_payment_method',
            'client_secret': f"pi_{uuid.uuid4().hex[:24]}_secret"
        }
    
    def retrieve_payment_intent(self, payment_intent_id: str) -> Dict[str, Any]:
        return {'id': payment_intent_id, 'status': 'succeeded'}
    
    def create_refund_intent(self, payment_intent_id: str, amount: int) -> Dict[str, Any]:
        return {
            'id': f"re_{uuid.uuid4().hex[:24]}",
            'amount': amount,
            'payment_intent': payment_intent_id,
            'status': 'succeeded'
        }


class MidtransAdapter(PaymentGateway):
    
    def __init__(self):
        self._midtrans = MidtransAPI()
    
    def create_transaction(self, order_id: str, amount: float, customer_email: str) -> Dict[str, Any]:
        payload = {
            'transaction_details': {'order_id': order_id, 'gross_amount': int(amount)},
            'customer_details': {'email': customer_email}
        }
        response = self._midtrans.charge(payload)
        return {
            'success': response['status_code'] in ['200', '201'],
            'transaction_id': response['transaction_id'],
            'order_id': response['order_id'],
            'amount': response['gross_amount'],
            'status': 'pending' if response['transaction_status'] == 'pending' else 'completed',
            'gateway': 'midtrans'
        }
    
    def check_transaction_status(self, transaction_id: str) -> Dict[str, Any]:
        response = self._midtrans.status(transaction_id)
        status_map = {'pending': 'pending', 'settlement': 'completed', 'deny': 'failed'}
        return {
            'success': response['status_code'] == '200',
            'transaction_id': response['transaction_id'],
            'status': status_map.get(response['transaction_status'], 'unknown'),
            'gateway': 'midtrans'
        }
    
    def process_refund(self, transaction_id: str, amount: float) -> Dict[str, Any]:
        response = self._midtrans.refund_transaction(transaction_id, int(amount))
        return {
            'success': response['status_code'] == '200',
            'refund_id': response['refund_key'],
            'transaction_id': transaction_id,
            'amount': response['refund_amount'],
            'gateway': 'midtrans'
        }
    
    def get_gateway_name(self) -> str:
        return "Midtrans"


class XenditAdapter(PaymentGateway):
    
    def __init__(self):
        self._xendit = XenditAPI()
    
    def create_transaction(self, order_id: str, amount: float, customer_email: str) -> Dict[str, Any]:
        response = self._xendit.create_invoice(order_id, int(amount), customer_email, f"Order {order_id}")
        return {
            'success': True,
            'transaction_id': response['id'],
            'order_id': response['external_id'],
            'amount': response['amount'],
            'status': 'pending' if response['status'] == 'PENDING' else 'completed',
            'payment_url': response.get('invoice_url'),
            'gateway': 'xendit'
        }
    
    def check_transaction_status(self, transaction_id: str) -> Dict[str, Any]:
        response = self._xendit.get_invoice(transaction_id)
        status_map = {'PENDING': 'pending', 'PAID': 'completed', 'EXPIRED': 'expired'}
        return {
            'success': True,
            'transaction_id': response['id'],
            'status': status_map.get(response['status'], 'unknown'),
            'gateway': 'xendit'
        }
    
    def process_refund(self, transaction_id: str, amount: float) -> Dict[str, Any]:
        response = self._xendit.create_refund(transaction_id, int(amount), "Customer request")
        return {
            'success': response['status'] == 'COMPLETED',
            'refund_id': response['id'],
            'transaction_id': transaction_id,
            'amount': response['amount'],
            'gateway': 'xendit'
        }
    
    def get_gateway_name(self) -> str:
        return "Xendit"


class StripeAdapter(PaymentGateway):
    
    def __init__(self, currency: str = 'idr'):
        self._stripe = StripeAPI()
        self._currency = currency
    
    def create_transaction(self, order_id: str, amount: float, customer_email: str) -> Dict[str, Any]:
        amount_cents = int(amount * 100) if self._currency == 'usd' else int(amount)
        response = self._stripe.create_payment_intent(amount_cents, self._currency, customer_email, {'order_id': order_id})
        return {
            'success': True,
            'transaction_id': response['id'],
            'order_id': order_id,
            'amount': amount,
            'status': 'pending',
            'client_secret': response.get('client_secret'),
            'gateway': 'stripe'
        }
    
    def check_transaction_status(self, transaction_id: str) -> Dict[str, Any]:
        response = self._stripe.retrieve_payment_intent(transaction_id)
        status_map = {'succeeded': 'completed', 'canceled': 'cancelled'}
        return {
            'success': True,
            'transaction_id': response['id'],
            'status': status_map.get(response['status'], 'pending'),
            'gateway': 'stripe'
        }
    
    def process_refund(self, transaction_id: str, amount: float) -> Dict[str, Any]:
        amount_cents = int(amount * 100) if self._currency == 'usd' else int(amount)
        response = self._stripe.create_refund_intent(transaction_id, amount_cents)
        return {
            'success': response['status'] == 'succeeded',
            'refund_id': response['id'],
            'transaction_id': transaction_id,
            'amount': amount,
            'gateway': 'stripe'
        }
    
    def get_gateway_name(self) -> str:
        return "Stripe"


class PaymentGatewayFactory:
    
    _gateways = {
        'midtrans': MidtransAdapter,
        'xendit': XenditAdapter,
        'stripe': StripeAdapter
    }
    
    @classmethod
    def get_gateway(cls, gateway_name: str) -> PaymentGateway:
        name_lower = gateway_name.lower()
        if name_lower not in cls._gateways:
            raise ValueError(f"Unknown gateway: {gateway_name}")
        return cls._gateways[name_lower]()
    
    @classmethod
    def get_available_gateways(cls) -> list:
        return list(cls._gateways.keys())


def demo():
    print("=" * 60)
    print("ADAPTER PATTERN - Payment Gateway Demo")
    print("=" * 60)
    
    print("\nGateways:", PaymentGatewayFactory.get_available_gateways())
    
    for gw_name in ['midtrans', 'xendit', 'stripe']:
        print(f"\n--- {gw_name.upper()} ---")
        gateway = PaymentGatewayFactory.get_gateway(gw_name)
        
        result = gateway.create_transaction(f"ORD-{uuid.uuid4().hex[:6].upper()}", 1500000, "test@example.com")
        print(f"TxID: {result['transaction_id']} | Status: {result['status']}")
        
        status = gateway.check_transaction_status(result['transaction_id'])
        print(f"Check: {status['status']}")
        
        refund = gateway.process_refund(result['transaction_id'], 500000)
        print(f"Refund: {refund['refund_id']}")
    
    print("\n" + "=" * 60)


if __name__ == "__main__":
    demo()
