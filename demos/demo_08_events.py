#!/usr/bin/env python3
"""
Demo 08: Events and Logs
========================

LECTURE TOPIC: "Events are your audit trail"

Shows how to read and decode event logs.
Transfer events are the most common - every token movement emits one.
"""

import sys
import os

# Add parent directory for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

from web3 import Web3

print("=" * 70)
print("DEMO 08: EVENTS AND LOGS")
print("Events are your audit trail")
print("=" * 70)

# Part 1: What are events?
print("\n" + "-" * 70)
print("PART 1: What Are Events?")
print("-" * 70)

print("""
Events are emitted by smart contracts to log important actions.

In Solidity:
  event Transfer(address indexed from, address indexed to, uint256 value);

  function transfer(address to, uint256 amount) {
      // ... do transfer ...
      emit Transfer(msg.sender, to, amount);
  }

Why events?
  - Cheaper than storage (logs are not part of state)
  - Easy to query and filter
  - Create an audit trail of all actions
""")

# Part 2: Event structure
print("\n" + "-" * 70)
print("PART 2: Event Log Structure")
print("-" * 70)

print("""
Each log entry contains:

  ┌─────────────────────────────────────────────────────────────────┐
  │ address    │ The contract that emitted the event                │
  │ topics[]   │ Array of 32-byte indexed parameters                │
  │ data       │ ABI-encoded non-indexed parameters                 │
  │ blockNumber│ Which block                                         │
  │ txHash     │ Which transaction                                   │
  │ logIndex   │ Position in block                                   │
  └─────────────────────────────────────────────────────────────────┘

Topics structure:
  topics[0] = keccak256(event signature)
  topics[1] = first indexed param (if any)
  topics[2] = second indexed param (if any)
  ... up to 3 indexed params (4 topics total)
""")

# Part 3: Calculate event signature
print("\n" + "-" * 70)
print("PART 3: Event Signatures")
print("-" * 70)

def event_signature(event_def: str) -> str:
    """Calculate event signature (topic[0])."""
    return Web3.keccak(text=event_def).hex()

events = [
    ("Transfer(address,address,uint256)", "ERC-20 Transfer"),
    ("Approval(address,address,uint256)", "ERC-20 Approval"),
    ("Swap(address,uint256,uint256,uint256,uint256,address)", "Uniswap V2 Swap"),
    ("Sync(uint112,uint112)", "Uniswap V2 Sync"),
]

print("\nCommon event signatures:")
print("  ┌─────────────────────────────────────────────────────────────────┐")
for sig, name in events:
    topic0 = event_signature(sig)
    print(f"  │ {name:<20} │ {topic0[:18]}...│")
print("  └─────────────────────────────────────────────────────────────────┘")

# Show Transfer in detail
transfer_sig = "Transfer(address,address,uint256)"
transfer_topic = event_signature(transfer_sig)
print(f"\nTransfer event topic[0]:")
print(f"  keccak256(\"{transfer_sig}\")")
print(f"  = {transfer_topic}")

# Part 4: Decoding a Transfer event
print("\n" + "-" * 70)
print("PART 4: Decoding Transfer Event")
print("-" * 70)

print("""
ERC-20 Transfer event:
  event Transfer(address indexed from, address indexed to, uint256 value);

  - 'from' is indexed → goes to topics[1]
  - 'to' is indexed → goes to topics[2]
  - 'value' is NOT indexed → goes to data
""")

# Example log entry (simulated)
example_log = {
    "address": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",  # USDC
    "topics": [
        "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef",  # Transfer sig
        "0x000000000000000000000000d8da6bf26964af9d7eed9e03e53415d37aa96045",  # from (vitalik.eth)
        "0x000000000000000000000000742d35cc6634c0532925a3b844bc454e4438f44e",  # to
    ],
    "data": "0x0000000000000000000000000000000000000000000000000000000005f5e100",  # 100 USDC
}

print("\nExample log entry:")
print(f"  Contract: {example_log['address']} (USDC)")
print(f"  topics[0]: {example_log['topics'][0][:20]}... (Transfer signature)")
print(f"  topics[1]: {example_log['topics'][1][:20]}... (from)")
print(f"  topics[2]: {example_log['topics'][2][:20]}... (to)")
print(f"  data: {example_log['data']}")

# Decode
from_addr = "0x" + example_log['topics'][1][-40:]
to_addr = "0x" + example_log['topics'][2][-40:]
value = int(example_log['data'], 16)

print(f"\nDecoded:")
print(f"  From: {Web3.to_checksum_address(from_addr)}")
print(f"  To: {Web3.to_checksum_address(to_addr)}")
print(f"  Value: {value} ({value / 10**6} USDC)")  # USDC has 6 decimals

# Part 5: Indexed vs non-indexed
print("\n" + "-" * 70)
print("PART 5: Indexed vs Non-Indexed")
print("-" * 70)

print("""
Why index parameters?

  INDEXED:
    + Can filter logs by this value
    + Fast queries: "all transfers TO this address"
    - Limited to 32 bytes (addresses fit, strings don't)
    - Max 3 indexed params per event

  NON-INDEXED:
    + Can store any size data
    + Cheaper gas
    - Cannot filter by value
    - Must decode all logs to find matches

Best practice:
  - Index addresses you want to query by (from, to, owner)
  - Don't index large values or values you won't filter by
""")

# Part 6: Practical querying
print("\n" + "-" * 70)
print("PART 6: Querying Events")
print("-" * 70)

print("""
Query patterns:

1. All Transfer events from a contract:
   filter = {
       "address": contract_address,
       "topics": [TRANSFER_TOPIC]
   }

2. All transfers TO a specific address:
   filter = {
       "address": contract_address,
       "topics": [
           TRANSFER_TOPIC,
           None,  # any 'from'
           pad_address(to_address)  # specific 'to'
       ]
   }

3. All transfers FROM a specific address:
   filter = {
       "topics": [
           TRANSFER_TOPIC,
           pad_address(from_address),  # specific 'from'
           None  # any 'to'
       ]
   }
""")

# Code example
print("\nCode example:")
print("""
  TRANSFER_TOPIC = "0xddf252ad..."

  # Get all USDC transfers to my address in last 1000 blocks
  logs = client.get_logs(
      address="0xA0b8...",  # USDC
      topics=[
          TRANSFER_TOPIC,
          None,  # any from
          "0x000...my_address_padded"
      ],
      from_block=latest_block - 1000,
      to_block="latest"
  )

  for log in logs:
      value = int(log['data'], 16)
      print(f"Received {value / 10**6} USDC")
""")

# Summary
print("\n" + "=" * 70)
print("SUMMARY: Events")
print("=" * 70)
print("""
EVENTS are the audit trail of blockchain:
  - Every token transfer emits Transfer event
  - Every approval emits Approval event
  - DEX swaps emit Swap events

STRUCTURE:
  topics[0] = keccak256("EventName(types...)")
  topics[1-3] = indexed parameters
  data = non-indexed parameters (ABI encoded)

KEY EVENTS TO KNOW:
  Transfer: 0xddf252ad...  (token movements)
  Approval: 0x8c5be1e5...  (spending permissions)
  Swap:     varies by DEX  (trades)

USE CASES:
  - Track all transfers for an address
  - Build transaction history
  - Monitor smart contract activity
  - Trigger actions based on on-chain events
""")
