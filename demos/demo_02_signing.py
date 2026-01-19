#!/usr/bin/env python3
"""
Demo 02: Message Signing
========================

LECTURE TOPIC: "Sign the hash, not the object"

Shows the signing flow:
Data → Serialize → Hash → Sign

Key points:
- We sign the HASH, not the raw data
- EIP-191 prefix prevents signing arbitrary transactions
- Signature = (r, s, v) values from ECDSA
"""

import secrets
from eth_account import Account
from eth_account.messages import encode_defunct
from eth_hash.auto import keccak

print("=" * 70)
print("DEMO 02: MESSAGE SIGNING")
print("Data → Serialize → Hash → Sign")
print("=" * 70)

# Create a wallet for demo
private_key = secrets.token_bytes(32)
account = Account.from_key(private_key)
print(f"\nDemo wallet address: {account.address}")

# Step 1: The message
print("\n" + "-" * 70)
print("STEP 1: The Original Message")
print("-" * 70)

message = "Hello, Ethereum! I authorize this action."
print(f"\nMessage: '{message}'")
print(f"Length: {len(message)} characters")
print(f"Bytes:  {message.encode('utf-8').hex()}")

# Step 2: EIP-191 prefix
print("\n" + "-" * 70)
print("STEP 2: EIP-191 Prefix (personal_sign)")
print("-" * 70)

print("""
EIP-191 adds a prefix to prevent signing arbitrary transaction data:
  "\\x19Ethereum Signed Message:\\n" + length + message

This is critical! Without the prefix, you could trick someone into
signing a valid transaction while they think they're signing a message.
""")

# Show the prefixed message
prefix = f"\x19Ethereum Signed Message:\n{len(message)}"
prefixed_message = prefix + message
print(f"Prefix: {repr(prefix)}")
print(f"Prefixed message bytes: {prefixed_message.encode('utf-8').hex()}")

# Step 3: Hash the prefixed message
print("\n" + "-" * 70)
print("STEP 3: Hash (Keccak-256)")
print("-" * 70)

message_hash = keccak(prefixed_message.encode('utf-8'))
print(f"\nHash of prefixed message: 0x{message_hash.hex()}")
print(f"This 32-byte hash is what gets signed!")

# Step 4: Sign the hash
print("\n" + "-" * 70)
print("STEP 4: ECDSA Signature")
print("-" * 70)

# Using eth_account's built-in signing
signable_message = encode_defunct(text=message)
signature = account.sign_message(signable_message)

print(f"\nSignature components:")
print(f"  r: {hex(signature.r)}")
print(f"  s: {hex(signature.s)}")
print(f"  v: {signature.v}")
print(f"\nFull signature: {signature.signature.hex()}")
print(f"Signature length: {len(signature.signature)} bytes")

# Explain v value
print(f"\nAbout 'v' value ({signature.v}):")
print(f"  - v = 27 or 28 in traditional ECDSA")
print(f"  - Used to recover public key from signature")
print(f"  - EIP-155 adds chainId for replay protection")

# Step 5: Verification
print("\n" + "-" * 70)
print("STEP 5: Signature Verification")
print("-" * 70)

recovered_address = Account.recover_message(signable_message, signature=signature.signature)
print(f"\nOriginal address:  {account.address}")
print(f"Recovered address: {recovered_address}")
print(f"Match: {account.address == recovered_address}")

print("""
Key insight: We can recover the signer's address from just:
  - The message
  - The signature

We don't need the public key! This is how Ethereum verifies transactions.
""")

# Step 6: What if message changes?
print("\n" + "-" * 70)
print("STEP 6: Tamper Detection")
print("-" * 70)

tampered_message = "Hello, Ethereum! I authorize this ACTION."  # Changed to uppercase
signable_tampered = encode_defunct(text=tampered_message)

try:
    recovered_from_tampered = Account.recover_message(signable_tampered, signature=signature.signature)
    print(f"\nTampered message: '{tampered_message}'")
    print(f"Recovered address: {recovered_from_tampered}")
    print(f"Matches original? {recovered_from_tampered == account.address}")
except Exception as e:
    print(f"\nTampered message detected! Error: {e}")

print("""
Even changing one character completely changes the hash,
which means the signature becomes invalid for the new message.
""")

# Summary
print("\n" + "=" * 70)
print("SUMMARY: The Signing Flow")
print("=" * 70)
print("""
  Message ──→ Add Prefix ──→ Hash ──→ Sign with Private Key ──→ Signature
     │            │           │              │                      │
  "Hello"    EIP-191      Keccak-256      ECDSA               (r, s, v)
            (prevents    (32 bytes)    (proves you
             tx tricks)               know the key)

To verify:
  Message + Signature ──→ Recover Address ──→ Compare with expected

This is the foundation of all Ethereum authentication!
""")
