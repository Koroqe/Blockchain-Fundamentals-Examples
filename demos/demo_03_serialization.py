#!/usr/bin/env python3
"""
Demo 03: Serialization Pitfalls
===============================

LECTURE TOPICS:
- "The $50K JSON bug" - Key ordering matters
- "Float is forbidden" - 0.1 + 0.2 != 0.3

Key points:
- Same data can serialize to different bytes
- If bytes differ, signatures won't verify
- NEVER use floats in financial calculations
"""

import json
from decimal import Decimal

print("=" * 70)
print("DEMO 03: SERIALIZATION PITFALLS")
print("=" * 70)

# Part 1: The JSON Key Ordering Bug
print("\n" + "-" * 70)
print("PART 1: The $50K JSON Bug")
print("-" * 70)

print("""
Story: A trading system signed orders as JSON. Two systems created
the same order but with different key order. One signature verified,
the other didn't. $50K in failed trades before they found the bug.
""")

# Create two "identical" orders
order_system_a = {"amount": 1000, "price": 50, "side": "buy", "symbol": "ETH"}
order_system_b = {"symbol": "ETH", "side": "buy", "price": 50, "amount": 1000}

print("\nTwo orders from different systems:")
print(f"  System A: {order_system_a}")
print(f"  System B: {order_system_b}")
print(f"  Are they equal? {order_system_a == order_system_b}")

# Serialize without sorting
json_a = json.dumps(order_system_a)
json_b = json.dumps(order_system_b)

print(f"\nStandard JSON serialization:")
print(f"  System A: {json_a}")
print(f"  System B: {json_b}")
print(f"  Same bytes? {json_a == json_b}")  # FALSE!

# Show the fix
json_a_sorted = json.dumps(order_system_a, sort_keys=True)
json_b_sorted = json.dumps(order_system_b, sort_keys=True)

print(f"\nWith sort_keys=True:")
print(f"  System A: {json_a_sorted}")
print(f"  System B: {json_b_sorted}")
print(f"  Same bytes? {json_a_sorted == json_b_sorted}")  # TRUE!

# Show hash difference
from eth_hash.auto import keccak

hash_a = keccak(json_a.encode()).hex()
hash_b = keccak(json_b.encode()).hex()
hash_a_sorted = keccak(json_a_sorted.encode()).hex()
hash_b_sorted = keccak(json_b_sorted.encode()).hex()

print(f"\nHash comparison (what gets signed):")
print(f"  Unsorted A: {hash_a[:16]}...")
print(f"  Unsorted B: {hash_b[:16]}...")
print(f"  Sorted A:   {hash_a_sorted[:16]}...")
print(f"  Sorted B:   {hash_b_sorted[:16]}...")

# Part 2: Float is Forbidden
print("\n" + "-" * 70)
print("PART 2: Float is Forbidden")
print("-" * 70)

print("\nThe classic demonstration:")
result = 0.1 + 0.2
print(f"  0.1 + 0.2 = {result}")
print(f"  0.1 + 0.2 == 0.3? {result == 0.3}")  # FALSE!

print(f"\nThe actual value with more precision:")
print(f"  {result:.20f}")

print(f"\nWhy this happens:")
print(f"  0.1 in binary = 0.0001100110011... (repeating)")
print(f"  Cannot be represented exactly in IEEE 754 float")

# Show real-world impact
print(f"\nReal-world impact in trading:")
eth_price = 2000.0
eth_amount = 0.1
expected_cost = 200.0
actual_cost = eth_price * eth_amount

print(f"  ETH price: ${eth_price}")
print(f"  Amount: {eth_amount} ETH")
print(f"  Expected cost: ${expected_cost}")
print(f"  Actual calculation: ${actual_cost}")
print(f"  Exact match? {actual_cost == expected_cost}")

# Accumulation errors
print(f"\nAccumulation over many trades:")
sum_floats = sum([0.1] * 10)
print(f"  0.1 × 10 = {sum_floats}")
print(f"  Equal to 1.0? {sum_floats == 1.0}")

# The solution: integers
print("\n" + "-" * 70)
print("SOLUTION: Use Integers (Wei)")
print("-" * 70)

print("""
In Ethereum, all amounts are in wei (smallest unit):
  1 ETH = 1,000,000,000,000,000,000 wei (10^18)
  1 gwei = 1,000,000,000 wei (10^9)
""")

# Integer math is exact
eth_in_wei = 100_000_000_000_000_000  # 0.1 ETH
total = eth_in_wei * 10
print(f"\nInteger math:")
print(f"  0.1 ETH in wei: {eth_in_wei:,}")
print(f"  × 10 = {total:,}")
print(f"  Equal to 1 ETH? {total == 10**18}")  # TRUE!

# Using Decimal for display
print(f"\nUsing Decimal for string operations:")
d1 = Decimal("0.1")
d2 = Decimal("0.2")
d3 = Decimal("0.3")
print(f"  Decimal('0.1') + Decimal('0.2') = {d1 + d2}")
print(f"  Equal to Decimal('0.3')? {d1 + d2 == d3}")  # TRUE!

# Part 3: Canonical Serialization
print("\n" + "-" * 70)
print("PART 3: Our Canonical Serializer")
print("-" * 70)

# Import our serializer
import sys
sys.path.insert(0, '..')
from core.serializer import CanonicalSerializer

order_with_float = {"amount": 1.5, "symbol": "ETH"}
print(f"\nTrying to serialize float: {order_with_float}")

try:
    result = CanonicalSerializer.serialize(order_with_float)
    print(f"  Result: {result}")
except TypeError as e:
    print(f"  REJECTED: {e}")

# Correct approach
order_correct = {"amount_wei": 1_500_000_000_000_000_000, "symbol": "ETH"}
print(f"\nCorrect approach: {order_correct}")
print(f"  Serialized: {CanonicalSerializer.serialize(order_correct)}")

# Summary
print("\n" + "=" * 70)
print("SUMMARY: RULES FOR FINANCIAL DATA")
print("=" * 70)
print("""
1. ALWAYS sort keys when serializing to JSON
   json.dumps(data, sort_keys=True)

2. NEVER use floats for amounts
   Bad:  {"amount": 1.5}
   Good: {"amount_wei": 1500000000000000000}

3. Use integers (wei) for all calculations
   1 ETH = 10^18 wei

4. Use Decimal only for display/input parsing
   Decimal("1.5") → int(Decimal("1.5") * 10**18)

5. Verify serialization is deterministic
   serialize(data) == serialize(deserialize(serialize(data)))
""")
