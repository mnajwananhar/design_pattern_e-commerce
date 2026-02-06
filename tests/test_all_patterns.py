"""
Test Runner for All Design Patterns
====================================

This file runs unit tests for all 12 design patterns.
Each pattern has basic tests to verify functionality.
"""

import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestAbstractFactory(unittest.TestCase):
    """Tests for Abstract Factory Pattern"""
    
    def test_electronics_factory(self):
        from creational.abstract_factory import ElectronicsFactory
        factory = ElectronicsFactory()
        product = factory.create_product("E001", "Laptop", 10000000)
        self.assertEqual(product.category, "Electronics")
        self.assertEqual(product.warranty_months, 12)
    
    def test_fashion_factory(self):
        from creational.abstract_factory import FashionFactory
        factory = FashionFactory()
        product = factory.create_product("F001", "Shirt", 150000)
        self.assertEqual(product.category, "Fashion")
        self.assertEqual(product.size, "M")
    
    def test_factory_provider(self):
        from creational.abstract_factory import ProductFactoryProvider
        categories = ProductFactoryProvider.get_available_categories()
        self.assertIn('electronics', categories)
        self.assertIn('fashion', categories)


class TestBuilder(unittest.TestCase):
    """Tests for Builder Pattern"""
    
    def test_standard_order_builder(self):
        from creational.builder import StandardOrderBuilder
        from models.product import Electronics
        
        laptop = Electronics(id="E001", name="Laptop", price=10000000, category="Electronics")
        
        builder = StandardOrderBuilder()
        order = (builder
                .set_customer("U001")
                .add_item(laptop, 1)
                .set_shipping("Jakarta", "JNE", 20000)
                .set_payment_method("Bank Transfer")
                .build())
        
        self.assertEqual(order.user_id, "U001")
        self.assertEqual(len(order.items), 1)
        self.assertEqual(order.shipping_cost, 20000)
    
    def test_express_order_builder(self):
        from creational.builder import ExpressOrderBuilder
        from models.product import Electronics
        
        laptop = Electronics(id="E001", name="Laptop", price=10000000, category="Electronics")
        
        builder = ExpressOrderBuilder()
        order = builder.set_customer("U001").add_item(laptop, 1).build()
        
        self.assertTrue(order.id.startswith("EXP-"))
        self.assertGreaterEqual(order.shipping_cost, 50000)


class TestPrototype(unittest.TestCase):
    """Tests for Prototype Pattern"""
    
    def test_clone_product(self):
        from creational.prototype import CloneableElectronics
        
        laptop = CloneableElectronics(
            id="E001", name="Laptop", price=10000000,
            category="Electronics", warranty_months=24
        )
        cloned = laptop.clone()
        
        self.assertEqual(cloned.name, laptop.name)
        self.assertEqual(cloned.price, laptop.price)
        self.assertIsNot(cloned, laptop)
    
    def test_clone_with_modifications(self):
        from creational.prototype import CloneableElectronics
        
        laptop = CloneableElectronics(
            id="E001", name="Laptop", price=10000000,
            category="Electronics"
        )
        variant = laptop.clone_with_modifications(
            id="E002", price=8000000
        )
        
        self.assertEqual(variant.id, "E002")
        self.assertEqual(variant.price, 8000000)
        self.assertEqual(laptop.price, 10000000)


class TestFactoryMethod(unittest.TestCase):
    """Tests for Factory Method Pattern"""
    
    def test_credit_card_payment(self):
        from creational.factory_method import PaymentFactoryProvider
        
        factory = PaymentFactoryProvider.get_factory('credit_card')
        payment = factory.process_payment(
            amount=100000,
            order_id="ORD-001",
            payment_details={
                'card_number': '4111111111111234',
                'card_holder': 'Test',
                'expiry_month': 12,
                'expiry_year': 2025,
                'cvv': '123'
            }
        )
        
        self.assertIsNotNone(payment.transaction_id)
    
    def test_available_methods(self):
        from creational.factory_method import PaymentFactoryProvider
        
        methods = PaymentFactoryProvider.get_available_methods()
        self.assertIn('credit_card', methods)
        self.assertIn('e_wallet', methods)


class TestAdapter(unittest.TestCase):
    """Tests for Adapter Pattern"""
    
    def test_midtrans_adapter(self):
        from structural.adapter import MidtransAdapter
        
        adapter = MidtransAdapter()
        result = adapter.create_transaction("ORD-001", 100000, "test@test.com")
        
        self.assertTrue(result['success'])
        self.assertEqual(result['gateway'], 'midtrans')
    
    def test_unified_interface(self):
        from structural.adapter import PaymentGatewayFactory
        
        for gateway_name in ['midtrans', 'xendit', 'stripe']:
            gateway = PaymentGatewayFactory.get_gateway(gateway_name)
            result = gateway.create_transaction("ORD-001", 100000, "test@test.com")
            self.assertIn('success', result)
            self.assertIn('transaction_id', result)


class TestComposite(unittest.TestCase):
    """Tests for Composite Pattern"""
    
    def test_category_hierarchy(self):
        from structural.composite import CategoryManager
        from models.product import Electronics
        
        manager = CategoryManager()
        laptop = Electronics(id="E001", name="Laptop", price=10000000, category="Electronics")
        
        manager.add_product_to_category(laptop, "Electronics/Computers/Laptops")
        
        electronics = manager.find_category("Electronics")
        self.assertIsNotNone(electronics)
        self.assertEqual(electronics.get_product_count(), 1)
    
    def test_price_range(self):
        from structural.composite import CategoryManager
        from models.product import Electronics
        
        manager = CategoryManager()
        manager.add_product_to_category(
            Electronics(id="E001", name="Laptop", price=10000000, category="Electronics"),
            "Electronics"
        )
        manager.add_product_to_category(
            Electronics(id="E002", name="Mouse", price=100000, category="Electronics"),
            "Electronics"
        )
        
        electronics = manager.find_category("Electronics")
        min_p, max_p = electronics.get_price_range()
        self.assertEqual(min_p, 100000)
        self.assertEqual(max_p, 10000000)


class TestDecorator(unittest.TestCase):
    """Tests for Decorator Pattern"""
    
    def test_gift_wrap(self):
        from structural.decorator import BasicProduct, GiftWrapDecorator
        from models.product import Electronics
        
        laptop = Electronics(id="E001", name="Laptop", price=10000000, category="Electronics")
        basic = BasicProduct(laptop)
        wrapped = GiftWrapDecorator(basic, "Happy Birthday!")
        
        self.assertGreater(wrapped.get_price(), basic.get_price())
        self.assertIn("Gift Wrap", wrapped.get_features()[0])
    
    def test_stacked_decorators(self):
        from structural.decorator import BasicProduct, GiftWrapDecorator, InsuranceDecorator
        from models.product import Electronics
        
        laptop = Electronics(id="E001", name="Laptop", price=10000000, category="Electronics")
        product = BasicProduct(laptop)
        product = GiftWrapDecorator(product)
        product = InsuranceDecorator(product)
        
        self.assertEqual(len(product.get_features()), 2)


class TestStatePattern(unittest.TestCase):
    """Tests for State Pattern"""
    
    def test_order_transitions(self):
        from behavioral.state import OrderContext
        
        order = OrderContext("ORD-001")
        self.assertEqual(order.state_name, "PENDING")
        
        order.pay()
        self.assertEqual(order.state_name, "PAID")
        
        order.ship("TRACK-123")
        self.assertEqual(order.state_name, "SHIPPED")
        
        order.deliver()
        self.assertEqual(order.state_name, "DELIVERED")
    
    def test_invalid_transition(self):
        from behavioral.state import OrderContext
        
        order = OrderContext("ORD-001")
        result = order.ship("TRACK-123")  # Can't ship pending order
        
        self.assertFalse(result)
        self.assertEqual(order.state_name, "PENDING")


class TestStrategy(unittest.TestCase):
    """Tests for Strategy Pattern"""
    
    def test_shipping_calculation(self):
        from behavioral.strategy import JNERegularStrategy, JNEExpressStrategy
        
        regular = JNERegularStrategy()
        express = JNEExpressStrategy()
        
        regular_cost = regular.calculate_cost(2.0, 100)
        express_cost = express.calculate_cost(2.0, 100)
        
        self.assertLess(regular_cost, express_cost)
    
    def test_shipping_context(self):
        from behavioral.strategy import ShippingContext, JNERegularStrategy
        
        context = ShippingContext()
        context.set_strategy(JNERegularStrategy())
        
        quote = context.get_quote(2.0, 100)
        self.assertEqual(quote.provider, "JNE Regular")


class TestChainOfResponsibility(unittest.TestCase):
    """Tests for Chain of Responsibility Pattern"""
    
    def test_member_discount(self):
        from behavioral.chain_of_responsibility import DiscountChainBuilder, DiscountRequest
        
        chain = DiscountChainBuilder.build_standard_chain()
        request = DiscountRequest(
            subtotal=1000000,
            user_id="U001",
            membership_level="gold",
            item_count=1
        )
        
        result = chain.handle(request)
        self.assertGreater(result.total_discount, 0)
    
    def test_multiple_discounts(self):
        from behavioral.chain_of_responsibility import DiscountChainBuilder, DiscountRequest
        
        chain = DiscountChainBuilder.build_standard_chain()
        request = DiscountRequest(
            subtotal=1000000,
            user_id="U001",
            membership_level="platinum",
            voucher_code="HEMAT10",
            is_first_order=True,
            item_count=25
        )
        
        result = chain.handle(request)
        self.assertGreater(len(result.applied_discounts), 1)


if __name__ == "__main__":
    print("=" * 60)
    print("Running Design Pattern Tests")
    print("=" * 60)
    
    unittest.main(verbosity=2)
