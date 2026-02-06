"""
E-Commerce Design Pattern Implementation
==========================================

Domain: E-Commerce Platform
Patterns Implemented: 12 (4 Creational, 4 Structural, 4 Behavioral)

CREATIONAL PATTERNS:
1. Abstract Factory - Product Factory (Electronics, Fashion, Food, Furniture)
2. Builder - Order Builder (Standard, Express)
3. Prototype - Product Prototype (Clone and Variants)
4. Factory Method - Payment Factory (Credit Card, E-Wallet, Bank Transfer, COD)

STRUCTURAL PATTERNS:
5. Adapter - Payment Gateway Adapter (Midtrans, Xendit, Stripe)
6. Composite - Product Category Hierarchy
7. Decorator - Product Feature Decorator (Gift Wrap, Insurance, Express)
8. Facade - Checkout Facade (Simplifies complex checkout process)

BEHAVIORAL PATTERNS:
9. Observer - Price/Stock Notification
10. State - Order Status State Machine
11. Strategy - Shipping Strategy (JNE, JNT, GoSend, SiCepat)
12. Chain of Responsibility - Discount Handler

Run this file to see all pattern demos.
"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def run_all_demos():
    """Run all design pattern demos"""
    
    print("\n" + "=" * 70)
    print("E-COMMERCE DESIGN PATTERN IMPLEMENTATION")
    print("Complete Demo of 12 Design Patterns")
    print("=" * 70)
    
    # Creational Patterns
    print("\n\n" + "=" * 70)
    print("CREATIONAL PATTERNS")
    print("=" * 70)
    
    print("\n[1/12] ABSTRACT FACTORY PATTERN")
    from creational.abstract_factory.product_factory import demo as abstract_factory_demo
    abstract_factory_demo()
    
    print("\n[2/12] BUILDER PATTERN")
    from creational.builder.order_builder import demo as builder_demo
    builder_demo()
    
    print("\n[3/12] PROTOTYPE PATTERN")
    from creational.prototype.product_prototype import demo as prototype_demo
    prototype_demo()
    
    print("\n[4/12] FACTORY METHOD PATTERN")
    from creational.factory_method.payment_factory import demo as factory_method_demo
    factory_method_demo()
    
    # Structural Patterns
    print("\n\n" + "=" * 70)
    print("STRUCTURAL PATTERNS")
    print("=" * 70)
    
    print("\n[5/12] ADAPTER PATTERN")
    from structural.adapter.payment_gateway_adapter import demo as adapter_demo
    adapter_demo()
    
    print("\n[6/12] COMPOSITE PATTERN")
    from structural.composite.category_composite import demo as composite_demo
    composite_demo()
    
    print("\n[7/12] DECORATOR PATTERN")
    from structural.decorator.product_decorator import demo as decorator_demo
    decorator_demo()
    
    print("\n[8/12] FACADE PATTERN")
    from structural.facade.checkout_facade import demo as facade_demo
    facade_demo()
    
    # Behavioral Patterns
    print("\n\n" + "=" * 70)
    print("BEHAVIORAL PATTERNS")
    print("=" * 70)
    
    print("\n[9/12] OBSERVER PATTERN")
    from behavioral.observer.product_observer import demo as observer_demo
    observer_demo()
    
    print("\n[10/12] STATE PATTERN")
    from behavioral.state.order_state import demo as state_demo
    state_demo()
    
    print("\n[11/12] STRATEGY PATTERN")
    from behavioral.strategy.shipping_strategy import demo as strategy_demo
    strategy_demo()
    
    print("\n[12/12] CHAIN OF RESPONSIBILITY PATTERN")
    from behavioral.chain_of_responsibility.discount_handler import demo as cor_demo
    cor_demo()
    
    # Summary
    print("\n\n" + "=" * 70)
    print("ALL 12 DESIGN PATTERNS DEMONSTRATED SUCCESSFULLY!")
    print("=" * 70)
    print("""
Summary of Patterns:
--------------------
CREATIONAL (4):
  - Abstract Factory: Create product families
  - Builder: Build complex orders step by step
  - Prototype: Clone products for variants
  - Factory Method: Create payment processors

STRUCTURAL (4):
  - Adapter: Integrate payment gateways
  - Composite: Hierarchical categories
  - Decorator: Add features to products
  - Facade: Simplify checkout process

BEHAVIORAL (4):
  - Observer: Notify price/stock changes
  - State: Order status machine
  - Strategy: Shipping calculation
  - Chain of Responsibility: Discount validation
    """)


def run_single_demo(pattern_name: str):
    """Run a single pattern demo"""
    demos = {
        'abstract_factory': ('creational.abstract_factory.product_factory', 'demo'),
        'builder': ('creational.builder.order_builder', 'demo'),
        'prototype': ('creational.prototype.product_prototype', 'demo'),
        'factory_method': ('creational.factory_method.payment_factory', 'demo'),
        'adapter': ('structural.adapter.payment_gateway_adapter', 'demo'),
        'composite': ('structural.composite.category_composite', 'demo'),
        'decorator': ('structural.decorator.product_decorator', 'demo'),
        'facade': ('structural.facade.checkout_facade', 'demo'),
        'observer': ('behavioral.observer.product_observer', 'demo'),
        'state': ('behavioral.state.order_state', 'demo'),
        'strategy': ('behavioral.strategy.shipping_strategy', 'demo'),
        'chain_of_responsibility': ('behavioral.chain_of_responsibility.discount_handler', 'demo'),
    }
    
    if pattern_name.lower() in demos:
        module_path, func_name = demos[pattern_name.lower()]
        module = __import__(module_path, fromlist=[func_name])
        demo_func = getattr(module, func_name)
        demo_func()
    else:
        print(f"Pattern '{pattern_name}' not found.")
        print(f"Available patterns: {', '.join(demos.keys())}")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        pattern = sys.argv[1]
        if pattern == "--all":
            run_all_demos()
        else:
            run_single_demo(pattern)
    else:
        print("Usage:")
        print("  python main.py --all              # Run all demos")
        print("  python main.py <pattern_name>     # Run single pattern demo")
        print("")
        print("Available patterns:")
        print("  Creational: abstract_factory, builder, prototype, factory_method")
        print("  Structural: adapter, composite, decorator, facade")
        print("  Behavioral: observer, state, strategy, chain_of_responsibility")
        print("")
        print("Running all demos by default...")
        run_all_demos()
