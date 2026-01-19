#!/usr/bin/env python3
"""
Generate a new demo wallet for Sepolia testnet.

Run this once to create your demo wallet, then:
1. Copy the private key to your .env file
2. Fund the wallet with Sepolia ETH from a faucet
"""

import secrets
from eth_account import Account

print("=" * 70)
print("GENERATING NEW DEMO WALLET")
print("For Sepolia Testnet")
print("=" * 70)

# Generate cryptographically secure private key
private_key_bytes = secrets.token_bytes(32)
private_key_hex = "0x" + private_key_bytes.hex()

# Create account
account = Account.from_key(private_key_bytes)

print(f"""
╔══════════════════════════════════════════════════════════════════════╗
║                        DEMO WALLET CREATED                           ║
╠══════════════════════════════════════════════════════════════════════╣
║                                                                      ║
║  Address:                                                            ║
║  {account.address}                     ║
║                                                                      ║
║  Private Key:                                                        ║
║  {private_key_hex}  ║
║                                                                      ║
╠══════════════════════════════════════════════════════════════════════╣
║                          NEXT STEPS                                  ║
╠══════════════════════════════════════════════════════════════════════╣
║                                                                      ║
║  1. Copy the private key to your .env file:                          ║
║     DEMO_PRIVATE_KEY={private_key_hex}                               ║
║                                                                      ║
║  2. Get Sepolia ETH from a faucet:                                   ║
║     • https://sepoliafaucet.com/                                     ║
║     • https://faucet.sepolia.dev/                                    ║
║     • https://www.alchemy.com/faucets/ethereum-sepolia               ║
║                                                                      ║
║  3. Send ~0.1 ETH to: {account.address}     ║
║                                                                      ║
╠══════════════════════════════════════════════════════════════════════╣
║  ⚠️  This is for TESTNET ONLY. Never use real funds with this key!   ║
╚══════════════════════════════════════════════════════════════════════╝
""")

# Save to a file for reference
with open("WALLET_INFO.md", "w") as f:
    f.write(f"""# Demo Wallet Information

**For Sepolia Testnet Only**

## Wallet Details

- **Address:** `{account.address}`
- **Private Key:** `{private_key_hex}`

## Setup Instructions

1. Add to your `.env` file:
   ```
   DEMO_PRIVATE_KEY={private_key_hex}
   ```

2. Get Sepolia ETH from:
   - https://sepoliafaucet.com/
   - https://faucet.sepolia.dev/
   - https://www.alchemy.com/faucets/ethereum-sepolia

3. Send ~0.1 ETH to the address above

## Security Note

This wallet is for **demonstration purposes only** on Sepolia testnet.
Never send real ETH or tokens to this address!
""")

print("Wallet info saved to WALLET_INFO.md")
