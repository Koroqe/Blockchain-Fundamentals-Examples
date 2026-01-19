#!/usr/bin/env python3
"""
Demo 04: Nonce and Gas
======================

LECTURE TOPICS:
- "Nonce is your transaction counter"
- "EIP-1559 on one slide"
- "Reverts still cost money"

Key points:
- Nonce prevents replay attacks and orders transactions
- EIP-1559: baseFee (burned) + priorityFee (to validator)
- Failed transactions still consume gas!
"""

print("=" * 70)
print("DEMO 04: NONCE AND GAS")
print("=" * 70)

# Part 1: Nonce Explained
print("\n" + "-" * 70)
print("PART 1: Nonce - Your Transaction Counter")
print("-" * 70)

print("""
Every Ethereum account has a nonce:
  - Starts at 0 for new accounts
  - Increments by 1 with each transaction
  - Must be used in order!

Purpose:
  1. Prevents replay attacks (can't re-use same signed transaction)
  2. Orders transactions from same sender
  3. Allows transaction replacement (same nonce, higher gas)
""")

# Visualize nonce sequence
print("\nNonce sequence example:")
print("  ┌─────────────────────────────────────────────────────────────────┐")
print("  │  Nonce 0 → Nonce 1 → Nonce 2 → Nonce 3 → Nonce 4 → ...         │")
print("  │    ✓         ✓         ✓         ✓         ✓                   │")
print("  └─────────────────────────────────────────────────────────────────┘")

print("\nWhat happens with gaps:")
print("  ┌─────────────────────────────────────────────────────────────────┐")
print("  │  Nonce 0 → Nonce 1 → [Nonce 2 missing] → Nonce 3 (stuck!)      │")
print("  │    ✓         ✓              ✗               ⏳                  │")
print("  └─────────────────────────────────────────────────────────────────┘")
print("  Nonce 3 will wait in mempool until Nonce 2 is submitted!")

print("\nCommon scenarios:")
print("""
  1. Two threads get same nonce?
     → One succeeds, one fails with "nonce too low"

  2. Transaction stuck with low gas?
     → Send new tx with SAME nonce and higher gas (replacement)

  3. Want to cancel a transaction?
     → Send 0 ETH to yourself with same nonce and higher gas
""")

# Part 2: EIP-1559 Gas Model
print("\n" + "-" * 70)
print("PART 2: EIP-1559 Gas Model")
print("-" * 70)

print("""
Before EIP-1559 (Legacy):
  ┌────────────────────────────┐
  │  gasPrice × gasUsed        │  All goes to validator
  └────────────────────────────┘

After EIP-1559:
  ┌────────────────────────────┐
  │  baseFee    │  priorityFee │
  │  (BURNED)   │  (to validator)
  └────────────────────────────┘
""")

# Example calculation
base_fee = 20  # gwei
priority_fee = 2  # gwei
max_fee = 50  # gwei
gas_limit = 21000  # simple transfer
gas_used = 21000

print(f"\nExample calculation:")
print(f"  Base Fee:     {base_fee} gwei (set by network, burned)")
print(f"  Priority Fee: {priority_fee} gwei (tip to validator)")
print(f"  Max Fee:      {max_fee} gwei (maximum you'll pay)")
print(f"  Gas Used:     {gas_used:,} units")

effective_price = base_fee + priority_fee
total_cost_gwei = effective_price * gas_used
total_cost_eth = total_cost_gwei / 10**9

print(f"\nEffective gas price: {base_fee} + {priority_fee} = {effective_price} gwei")
print(f"Total cost: {effective_price} × {gas_used:,} = {total_cost_gwei:,} gwei")
print(f"           = {total_cost_eth:.6f} ETH")

# Show base fee adjustment
print(f"\nBase fee adjustment:")
print("""
  Block > 50% full  →  baseFee increases (up to 12.5%)
  Block < 50% full  →  baseFee decreases (up to 12.5%)

  This creates predictable fee market!

  Tip: Set maxFee = 2 × baseFee + priorityFee
       Gives room for 2 blocks of max increase
""")

# Part 3: Reverts Still Cost Money
print("\n" + "-" * 70)
print("PART 3: Reverts Still Cost Money!")
print("-" * 70)

print("""
CRITICAL: A reverted transaction still consumes gas!

Example:
  ┌─────────────────────────────────────────────────────────┐
  │  Transaction: Swap 1000 USDC for ETH                    │
  │  Gas Limit: 200,000                                     │
  │  Execution: Does 150,000 gas of work... then REVERTS    │
  │                                                         │
  │  Result:                                                │
  │    - Swap: ❌ Failed                                    │
  │    - Gas used: 150,000 ✓ (you still pay!)              │
  │    - Cost: ~$5-10 depending on gas price                │
  └─────────────────────────────────────────────────────────┘
""")

print("Why you still pay:")
print("""
  1. Validators did the work of executing your code
  2. State changes were computed (then rolled back)
  3. Without payment, free DoS attacks would be possible
""")

print("\nThe $100K gas war story:")
print("""
  NFT mint, 10,000 units available
  - 50,000 people try to mint at same time
  - Most transactions fail (sold out)
  - Failed minters still pay gas: 0.05 ETH × 45,000 = 2,250 ETH lost!

  Lesson: Check conditions before submitting expensive transactions
""")

# Part 4: Gas Estimation
print("\n" + "-" * 70)
print("PART 4: Gas Estimation Best Practices")
print("-" * 70)

print("""
eth_estimateGas returns expected gas, BUT:
  - State can change before your tx is mined
  - Always add a buffer (20-30%)
  - Unused gas is refunded

Common gas costs:
  ┌──────────────────────────────┬──────────────┐
  │ Operation                    │ Gas          │
  ├──────────────────────────────┼──────────────┤
  │ ETH transfer                 │ 21,000       │
  │ ERC-20 transfer              │ ~65,000      │
  │ ERC-20 approve               │ ~45,000      │
  │ Uniswap swap                 │ ~150,000     │
  │ NFT mint                     │ ~100,000+    │
  │ Contract deployment          │ ~1,000,000+  │
  └──────────────────────────────┴──────────────┘
""")

# Code example
print("\nCode pattern for gas estimation:")
print("""
  estimated = client.estimate_gas(tx)
  tx['gas'] = int(estimated * 1.2)  # 20% buffer

  # Or use our builder:
  tx = (TransactionBuilder()
      .to(recipient)
      .value_ether("0.1")
      .with_gas_estimate(client, buffer_percent=20)
      .with_current_gas_price(client)
      .build())
""")

# Summary
print("\n" + "=" * 70)
print("SUMMARY")
print("=" * 70)
print("""
NONCE:
  - Sequential counter per account (0, 1, 2, ...)
  - No gaps allowed - blocked txs block all later ones
  - Same nonce + higher gas = replacement

GAS (EIP-1559):
  - baseFee: Network-set, burned (reduces ETH supply)
  - priorityFee: Tip to validator (incentive to include)
  - maxFee: Cap on total price (protection against spikes)
  - Formula: effective_price = min(maxFee, baseFee + priorityFee)

REVERTS:
  - Failed txs still cost gas!
  - Check conditions before sending expensive txs
  - Simulate with eth_call first when possible
""")
