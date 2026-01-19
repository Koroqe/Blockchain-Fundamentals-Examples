#!/usr/bin/env python3
"""
Demo 06: ABI and Function Selectors
===================================

LECTURE TOPIC: "4-byte selector"

Shows how function calls are encoded:
  function_selector = keccak256(signature)[:4]

Key points:
- First 4 bytes of calldata identify the function
- signature = "functionName(type1,type2,...)" with NO spaces
- Parameters are ABI-encoded after the selector
"""

from web3 import Web3
from eth_abi import encode

print("=" * 70)
print("DEMO 06: ABI AND FUNCTION SELECTORS")
print("=" * 70)

# Part 1: Calculate selector from signature
print("\n" + "-" * 70)
print("PART 1: Calculating Function Selectors")
print("-" * 70)

print("""
The 4-byte function selector is calculated as:
  selector = keccak256("functionName(type1,type2,...)")[:4]

IMPORTANT:
  - NO parameter names, just types
  - NO spaces
  - uint256 not uint (Solidity uses full names)
""")

def calculate_selector(signature: str) -> str:
    """Calculate 4-byte function selector."""
    hash_bytes = Web3.keccak(text=signature)
    return "0x" + hash_bytes[:4].hex()

# Common ERC-20 functions
signatures = [
    ("transfer(address,uint256)", "Transfer tokens to address"),
    ("approve(address,uint256)", "Approve spender"),
    ("transferFrom(address,address,uint256)", "Transfer from (after approval)"),
    ("balanceOf(address)", "Check balance"),
]

print("\nCommon ERC-20 selectors:")
print("  ┌─────────────────────────────────────────┬────────────┐")
print("  │ Function Signature                      │ Selector   │")
print("  ├─────────────────────────────────────────┼────────────┤")
for sig, desc in signatures:
    selector = calculate_selector(sig)
    print(f"  │ {sig:<39} │ {selector} │")
print("  └─────────────────────────────────────────┴────────────┘")

# Live calculation
print("\n📝 Let's calculate one step by step:")
sig = "transfer(address,uint256)"
print(f"\n  Signature: {sig}")

# Step 1: Keccak hash
full_hash = Web3.keccak(text=sig)
print(f"  Keccak-256: 0x{full_hash.hex()}")

# Step 2: First 4 bytes
selector = full_hash[:4]
print(f"  First 4 bytes: 0x{selector.hex()}")

# Part 2: Encoding Parameters
print("\n" + "-" * 70)
print("PART 2: ABI-Encoding Parameters")
print("-" * 70)

print("""
After the selector, parameters are ABI-encoded:
  - Each parameter is padded to 32 bytes
  - Addresses: left-padded with zeros
  - Integers: left-padded with zeros
  - Dynamic types (string, bytes): more complex encoding
""")

# Example: transfer(address to, uint256 amount)
to_address = "0x742d35Cc6634C0532925a3b844Bc454e4438f44E"
amount = 1000000000000000000  # 1 token (18 decimals)

print(f"\nExample: transfer({to_address}, {amount})")

# Method 1: Manual encoding
print("\nManual encoding:")
selector_hex = "a9059cbb"

# Address: remove 0x, left-pad to 32 bytes
addr_clean = to_address[2:].lower()
addr_padded = addr_clean.zfill(64)
print(f"  Address padded: {addr_padded}")

# Amount: convert to hex, left-pad to 32 bytes
amount_hex = hex(amount)[2:]
amount_padded = amount_hex.zfill(64)
print(f"  Amount padded:  {amount_padded}")

# Full calldata
calldata_manual = "0x" + selector_hex + addr_padded + amount_padded
print(f"\nFull calldata (manual):")
print(f"  {calldata_manual[:50]}...")

# Method 2: Using eth_abi
print("\nUsing eth_abi library:")
encoded_params = encode(['address', 'uint256'], [to_address, amount])
calldata_lib = "0x" + selector_hex + encoded_params.hex()
print(f"  {calldata_lib[:50]}...")

print(f"\nMatch? {calldata_manual == calldata_lib}")

# Part 3: Decoding Calldata
print("\n" + "-" * 70)
print("PART 3: Decoding Calldata")
print("-" * 70)

# A real Uniswap swap calldata (simplified)
sample_calldata = (
    "0x38ed1739"  # swapExactTokensForTokens
    "0000000000000000000000000000000000000000000000000de0b6b3a7640000"  # amountIn
    "0000000000000000000000000000000000000000000000000000000000000001"  # amountOutMin
    "00000000000000000000000000000000000000000000000000000000000000a0"  # offset to path
    "000000000000000000000000742d35cc6634c0532925a3b844bc454e4438f44e"  # to
    "00000000000000000000000000000000000000000000000000000000deadbeef"  # deadline
)

print(f"\nSample calldata (Uniswap swap):")
print(f"  {sample_calldata[:66]}...")

# Decode selector
selector = sample_calldata[:10]
known_selectors = {
    "0x38ed1739": "swapExactTokensForTokens(uint256,uint256,address[],address,uint256)",
}
func_name = known_selectors.get(selector, "Unknown")

print(f"\nDecoded:")
print(f"  Selector: {selector}")
print(f"  Function: {func_name}")

# Decode parameters (simplified - just first two uint256s)
params = sample_calldata[10:]
amount_in = int(params[0:64], 16)
amount_out_min = int(params[64:128], 16)

print(f"  amountIn: {amount_in} ({amount_in / 10**18:.4f} tokens)")
print(f"  amountOutMin: {amount_out_min}")

# Part 4: Interactive selector lookup
print("\n" + "-" * 70)
print("PART 4: Selector Database")
print("-" * 70)

print("""
You can look up selectors at:
  - https://www.4byte.directory/
  - https://openchain.xyz/signatures

Note: Multiple functions can have the same selector!
  (Different parameter names, same types)
""")

# Show collision example
collision_sigs = [
    "transfer(address,uint256)",
    "_transfer(address,uint256)",  # Different name, same selector structure
]

print("\nSelector collision example:")
for sig in collision_sigs:
    sel = calculate_selector(sig)
    print(f"  {sig}: {sel}")

# Summary
print("\n" + "=" * 70)
print("SUMMARY: CALLDATA STRUCTURE")
print("=" * 70)
print("""
  ┌──────────────────────────────────────────────────────────────────┐
  │                         CALLDATA                                  │
  ├──────────┬──────────────────────────────────────────────────────┤
  │ Bytes    │ Content                                               │
  ├──────────┼──────────────────────────────────────────────────────┤
  │ 0-3      │ Function selector (4 bytes)                          │
  │ 4-35     │ First parameter (32 bytes, left-padded)              │
  │ 36-67    │ Second parameter (32 bytes, left-padded)             │
  │ ...      │ More parameters...                                    │
  └──────────┴──────────────────────────────────────────────────────┘

  Calculation:
    selector = keccak256("transfer(address,uint256)")[:4]
             = 0xa9059cbb

  Common selectors to memorize:
    0xa9059cbb = transfer(address,uint256)
    0x095ea7b3 = approve(address,uint256)
    0x23b872dd = transferFrom(address,address,uint256)
""")
