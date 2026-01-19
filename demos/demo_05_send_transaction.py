#!/usr/bin/env python3
"""
Demo 05: Send Real Transaction on Sepolia
==========================================

LECTURE TOPIC: Live transaction demonstration

This script sends a real ETH transfer on Sepolia testnet.
Requires:
  - ALCHEMY_RPC_URL in .env
  - DEMO_PRIVATE_KEY in .env
  - Sepolia ETH in the wallet (get from faucet)
"""

import sys
import os

# Add parent directory for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

from core.wallet import WalletManager
from chain.client import ChainClient
from chain.builder import TransactionBuilder

print("=" * 70)
print("DEMO 05: SEND REAL TRANSACTION")
print("Sepolia Testnet")
print("=" * 70)

# Step 1: Load wallet
print("\n" + "-" * 70)
print("STEP 1: Load Wallet")
print("-" * 70)

try:
    wallet = WalletManager.from_env()
    print(f"Wallet loaded: {wallet.address}")
except ValueError as e:
    print(f"Error: {e}")
    print("\nMake sure DEMO_PRIVATE_KEY is set in .env file!")
    sys.exit(1)

# Step 2: Connect to network
print("\n" + "-" * 70)
print("STEP 2: Connect to Sepolia")
print("-" * 70)

try:
    client = ChainClient()  # Uses ALCHEMY_RPC_URL from env
    print(f"Connected to chain ID: {client.chain_id}")

    balance = client.get_balance(wallet.address)
    print(f"Wallet balance: {balance / 10**18:.6f} ETH")

    if balance < 0.001 * 10**18:
        print("\n⚠️  WARNING: Low balance!")
        print("Get Sepolia ETH from: https://sepoliafaucet.com/")
        print("Or: https://faucet.sepolia.dev/")
        sys.exit(1)

except Exception as e:
    print(f"Error connecting: {e}")
    print("\nMake sure ALCHEMY_RPC_URL is set in .env file!")
    sys.exit(1)

# Step 3: Build transaction
print("\n" + "-" * 70)
print("STEP 3: Build Transaction")
print("-" * 70)

# We'll send a tiny amount to ourselves (circular transfer for demo)
recipient = wallet.address  # Send to self
amount_eth = "0.0001"  # 0.0001 ETH

print(f"Recipient: {recipient}")
print(f"Amount: {amount_eth} ETH")

# Build with our fluent API
tx = (TransactionBuilder()
    .to(recipient)
    .value_ether(amount_eth)
    .with_nonce(client, wallet.address)
    .with_gas_estimate(client, buffer_percent=20)
    .with_current_gas_price(client)
    .build())

print(f"\nTransaction built:")
for key, value in tx.items():
    if key == 'data':
        continue
    if key in ['maxFeePerGas', 'maxPriorityFeePerGas']:
        print(f"  {key}: {value} ({value / 10**9:.2f} gwei)")
    elif key == 'value':
        print(f"  {key}: {value} ({value / 10**18:.6f} ETH)")
    else:
        print(f"  {key}: {value}")

# Calculate expected cost
max_cost = tx['gas'] * tx['maxFeePerGas']
print(f"\nMax transaction cost: {max_cost / 10**18:.8f} ETH")

# Step 4: Sign transaction
print("\n" + "-" * 70)
print("STEP 4: Sign Transaction")
print("-" * 70)

signed_tx = wallet.sign_transaction(tx)
print(f"Transaction signed!")
print(f"Hash: {signed_tx.hash.hex()}")
print(f"Raw transaction: {signed_tx.raw_transaction.hex()[:80]}...")

# Step 5: Send transaction
print("\n" + "-" * 70)
print("STEP 5: Send Transaction")
print("-" * 70)

# Confirm before sending
print("\nAbout to send transaction on SEPOLIA (testnet)")
response = input("Continue? (y/n): ")

if response.lower() != 'y':
    print("Cancelled.")
    sys.exit(0)

tx_hash = client.send_raw_transaction(signed_tx.raw_transaction)
print(f"\n✓ Transaction sent!")
print(f"Hash: {tx_hash}")
print(f"View on Etherscan: https://sepolia.etherscan.io/tx/{tx_hash}")

# Step 6: Wait for confirmation
print("\n" + "-" * 70)
print("STEP 6: Wait for Confirmation")
print("-" * 70)

print("Waiting for transaction to be mined...")

try:
    receipt = client.wait_for_receipt(tx_hash, timeout=120)

    print(f"\n✓ Transaction confirmed!")
    print(f"Block number: {receipt['blockNumber']}")
    print(f"Gas used: {receipt['gasUsed']:,}")
    print(f"Status: {'SUCCESS' if receipt['status'] == 1 else 'REVERTED'}")

    # Calculate actual cost
    effective_gas_price = receipt.get('effectiveGasPrice', tx['maxFeePerGas'])
    actual_cost = receipt['gasUsed'] * effective_gas_price
    print(f"Actual cost: {actual_cost / 10**18:.8f} ETH")

    # Check new balance
    new_balance = client.get_balance(wallet.address)
    print(f"\nNew balance: {new_balance / 10**18:.6f} ETH")

except Exception as e:
    print(f"\nError waiting for receipt: {e}")
    print(f"Transaction may still be pending. Check Etherscan.")

# Summary
print("\n" + "=" * 70)
print("TRANSACTION LIFECYCLE COMPLETE")
print("=" * 70)
print("""
  1. Built transaction (to, value, gas, nonce)
  2. Signed with private key
  3. Sent to network (entered mempool)
  4. Validator included in block
  5. Transaction confirmed

  Keep this hash for demo_07 to analyze:
""")
print(f"  {tx_hash}")
