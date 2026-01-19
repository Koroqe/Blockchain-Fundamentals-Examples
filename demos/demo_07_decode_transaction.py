#!/usr/bin/env python3
"""
Demo 07: Decode Real Transaction
================================

LECTURE TOPIC: "Read a real transaction"

Fetch and decode a real Ethereum transaction.
Shows all fields, decodes calldata, calculates fees.
"""

import sys
import os

# Add parent directory for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

print("=" * 70)
print("DEMO 07: DECODE REAL TRANSACTION")
print("=" * 70)

# Sample transaction hashes for demo
# These are prepared Sepolia transactions
SAMPLE_TRANSACTIONS = {
    "eth_transfer": "YOUR_ETH_TRANSFER_HASH",  # Replace after running demo_05
    # Mainnet examples (for viewing only, we use Sepolia for live demo)
    "uniswap_swap": "0x5c504ed432cb51138bcf09aa5e8a410dd4a1e204ef84bfed1be16dfba1b22060",  # Historic first Uniswap tx
}

# Connect to chain
try:
    from chain.client import ChainClient
    from chain.analyzer import TransactionAnalyzer, calculate_selector, KNOWN_SELECTORS

    # For mainnet transactions, we can use a public RPC
    print("\nConnecting to network...")
    client = ChainClient()
    analyzer = TransactionAnalyzer(client)
    print("Connected!")

except Exception as e:
    print(f"Error connecting: {e}")
    print("\nThis demo requires ALCHEMY_RPC_URL in .env")
    sys.exit(1)

# Part 1: Analyze a simple ETH transfer
print("\n" + "-" * 70)
print("PART 1: Analyzing ETH Transfer")
print("-" * 70)

# Get a recent transaction from the latest block
print("\nFetching a recent transaction from latest block...")
try:
    latest_block = client.get_block("latest")
    if latest_block.get('transactions'):
        sample_hash = latest_block['transactions'][0]
        if isinstance(sample_hash, bytes):
            sample_hash = sample_hash.hex()
        print(f"Found transaction: {sample_hash}")

        result = analyzer.analyze(sample_hash)

        print(f"\n📋 Transaction Details:")
        print(f"  Hash: {result.hash}")
        print(f"  Status: {result.status}")
        print(f"  Block: {result.block_number}")
        print(f"  From: {result.from_address}")
        print(f"  To: {result.to_address}")
        print(f"  Value: {result.value_ether} ETH")
        print(f"  Nonce: {result.nonce}")
        print(f"  Gas Limit: {result.gas_limit:,}")
        print(f"  Gas Used: {result.gas_used:,}" if result.gas_used else "  Gas Used: pending")

        if result.max_fee_gwei:
            print(f"  Max Fee: {result.max_fee_gwei:.2f} gwei")
        if result.priority_fee_gwei:
            print(f"  Priority Fee: {result.priority_fee_gwei:.2f} gwei")
        if result.total_fee_eth:
            print(f"  Total Fee: {result.total_fee_eth} ETH")

        if result.function_selector:
            print(f"\n📦 Contract Interaction:")
            print(f"  Function: {result.function_name}")
            print(f"  Selector: {result.function_selector}")
            if len(result.input_data) > 10:
                print(f"  Calldata: {result.input_data[:66]}...")
    else:
        print("No transactions in latest block")

except Exception as e:
    print(f"Error analyzing transaction: {e}")

# Part 2: Decode calldata manually
print("\n" + "-" * 70)
print("PART 2: Manual Calldata Decoding")
print("-" * 70)

print("""
Let's manually decode a transfer() calldata step by step.
""")

# Example calldata for transfer(address,uint256)
example_calldata = (
    "0xa9059cbb"
    "000000000000000000000000dac17f958d2ee523a2206206994597c13d831ec7"
    "0000000000000000000000000000000000000000000000000000000005f5e100"
)

print(f"Calldata: {example_calldata[:50]}...")

# Step 1: Extract selector
selector = example_calldata[:10]
print(f"\nStep 1 - Selector (bytes 0-3):")
print(f"  {selector} = {KNOWN_SELECTORS.get(selector, 'Unknown')}")

# Step 2: Extract first parameter (address)
param1 = example_calldata[10:74]  # 32 bytes = 64 hex chars
address = "0x" + param1[-40:]  # Last 20 bytes
print(f"\nStep 2 - First parameter (bytes 4-35):")
print(f"  Raw: {param1}")
print(f"  As address: {address}")

# Step 3: Extract second parameter (uint256)
param2 = example_calldata[74:138]
amount = int(param2, 16)
print(f"\nStep 3 - Second parameter (bytes 36-67):")
print(f"  Raw: {param2}")
print(f"  As uint256: {amount}")
print(f"  As tokens (6 decimals): {amount / 10**6}")

# Part 3: Transaction types
print("\n" + "-" * 70)
print("PART 3: Transaction Types")
print("-" * 70)

print("""
Ethereum transaction types:

  Type 0 (Legacy):
    ┌────────────────────────────────────────┐
    │ nonce, gasPrice, gasLimit, to, value,  │
    │ data, v, r, s                          │
    └────────────────────────────────────────┘

  Type 1 (EIP-2930 - Access Lists):
    ┌────────────────────────────────────────┐
    │ chainId, nonce, gasPrice, gasLimit,    │
    │ to, value, data, accessList, v, r, s   │
    └────────────────────────────────────────┘

  Type 2 (EIP-1559):
    ┌────────────────────────────────────────┐
    │ chainId, nonce, maxPriorityFeePerGas,  │
    │ maxFeePerGas, gasLimit, to, value,     │
    │ data, accessList, v, r, s              │
    └────────────────────────────────────────┘

Most transactions today are Type 2 (EIP-1559).
""")

# Part 4: Fee calculation
print("\n" + "-" * 70)
print("PART 4: Fee Calculation")
print("-" * 70)

print("""
For EIP-1559 transactions:

  effectiveGasPrice = min(maxFeePerGas, baseFee + maxPriorityFeePerGas)

  transactionFee = gasUsed × effectiveGasPrice

Example:
""")

base_fee = 20_000_000_000  # 20 gwei
max_priority = 2_000_000_000  # 2 gwei
max_fee = 50_000_000_000  # 50 gwei
gas_used = 65000

effective = min(max_fee, base_fee + max_priority)
total_fee = gas_used * effective

print(f"  baseFee: {base_fee / 10**9} gwei")
print(f"  maxPriorityFeePerGas: {max_priority / 10**9} gwei")
print(f"  maxFeePerGas: {max_fee / 10**9} gwei")
print(f"  gasUsed: {gas_used}")
print(f"\n  effectiveGasPrice = min({max_fee / 10**9}, {base_fee / 10**9} + {max_priority / 10**9})")
print(f"                    = {effective / 10**9} gwei")
print(f"\n  transactionFee = {gas_used} × {effective}")
print(f"                 = {total_fee} wei")
print(f"                 = {total_fee / 10**18:.8f} ETH")

# Summary
print("\n" + "=" * 70)
print("SUMMARY: Reading Transactions")
print("=" * 70)
print("""
To fully understand a transaction:

1. BASIC INFO
   - hash, from, to, value, nonce

2. GAS
   - gasLimit (max), gasUsed (actual)
   - maxFeePerGas, maxPriorityFeePerGas
   - effectiveGasPrice (from receipt)

3. CALLDATA (if contract call)
   - First 4 bytes = function selector
   - Remaining = ABI-encoded parameters

4. RECEIPT
   - status: 1 = success, 0 = revert
   - logs: events emitted

5. TOOLS
   - Etherscan: https://etherscan.io/tx/HASH
   - Our analyzer: analyzer.print_analysis(hash)
""")
