"""
Wallet management for Ethereum - handles key generation, storage, and signing.

SECURITY NOTES FOR LECTURE:
- Private keys are just 256-bit random numbers
- No registration, no authority needed
- Anyone with the key controls the funds
"""

import os
import secrets
from typing import Optional

from eth_account import Account
from eth_account.messages import encode_defunct
from eth_account.datastructures import SignedMessage, SignedTransaction


class WalletManager:
    """
    Manages Ethereum wallet operations.

    Demo usage:
        # Generate new wallet
        wallet = WalletManager.generate()

        # Load from environment
        wallet = WalletManager.from_env()

        # Sign a message
        signature = wallet.sign_message("Hello, Ethereum!")

        # Sign a transaction
        signed_tx = wallet.sign_transaction(tx_dict)
    """

    def __init__(self, private_key: str):
        """
        Initialize wallet from private key.

        Args:
            private_key: Hex string with or without 0x prefix
        """
        # Normalize the key
        if not private_key.startswith("0x"):
            private_key = "0x" + private_key

        self._private_key = private_key
        self._account = Account.from_key(private_key)

    @classmethod
    def generate(cls) -> "WalletManager":
        """
        Generate a new wallet with cryptographically secure randomness.

        LECTURE POINT: This uses secrets.token_bytes() which is
        cryptographically secure. The Profanity hack happened because
        they used weak randomness.
        """
        # Generate 32 bytes (256 bits) of secure randomness
        private_key_bytes = secrets.token_bytes(32)
        private_key_hex = "0x" + private_key_bytes.hex()
        return cls(private_key_hex)

    @classmethod
    def from_env(cls, var_name: str = "DEMO_PRIVATE_KEY") -> "WalletManager":
        """
        Load wallet from environment variable.

        Args:
            var_name: Name of environment variable containing private key

        Raises:
            ValueError: If environment variable is not set
        """
        private_key = os.environ.get(var_name)
        if not private_key:
            raise ValueError(
                f"Environment variable {var_name} not set. "
                f"Add it to your .env file."
            )
        return cls(private_key)

    @property
    def address(self) -> str:
        """Get the checksummed Ethereum address."""
        return self._account.address

    @property
    def public_key(self) -> str:
        """Get the public key as hex string."""
        # The public key is derived from private key via elliptic curve multiplication
        return self._account.key.public_key.to_hex()

    def sign_message(self, message: str) -> SignedMessage:
        """
        Sign a message using EIP-191 (personal_sign).

        LECTURE POINT: "Sign the hash, not the object"
        The flow is: Message → Prefix → Hash → Sign

        The prefix prevents signing arbitrary transaction data.
        """
        # EIP-191 adds prefix: "\x19Ethereum Signed Message:\n" + len(message)
        signable_message = encode_defunct(text=message)
        return self._account.sign_message(signable_message)

    def sign_transaction(self, transaction: dict) -> SignedTransaction:
        """
        Sign a transaction dictionary.

        Args:
            transaction: Dict with to, value, gas, maxFeePerGas, etc.

        Returns:
            SignedTransaction with raw bytes and hash
        """
        return self._account.sign_transaction(transaction)

    def get_private_key_for_demo(self) -> str:
        """
        Returns private key for demo purposes.

        WARNING: In production, NEVER expose private keys!
        This method exists only for teaching purposes.
        """
        return self._private_key

    def __repr__(self) -> str:
        """
        SECURITY: Never include private key in repr!
        """
        return f"WalletManager(address={self.address})"

    def __str__(self) -> str:
        """
        SECURITY: Never include private key in str!
        """
        return f"Wallet: {self.address}"


def demonstrate_key_derivation():
    """
    Show the complete derivation chain for lecture.
    Private Key (256 bits) → Public Key (512 bits) → Address (160 bits)
    """
    print("=" * 60)
    print("KEY DERIVATION DEMONSTRATION")
    print("=" * 60)

    # Generate random private key
    private_key_bytes = secrets.token_bytes(32)
    private_key_hex = private_key_bytes.hex()

    print(f"\n1. PRIVATE KEY (256 bits = 32 bytes)")
    print(f"   Hex: 0x{private_key_hex}")
    print(f"   As integer: {int(private_key_hex, 16)}")

    # Create account to derive public key and address
    account = Account.from_key(private_key_bytes)

    print(f"\n2. PUBLIC KEY (derived via secp256k1 elliptic curve)")
    print(f"   {account.key.public_key.to_hex()}")

    print(f"\n3. ADDRESS (last 20 bytes of Keccak-256 hash of public key)")
    print(f"   {account.address}")

    print("\n" + "=" * 60)

    return account


if __name__ == "__main__":
    demonstrate_key_derivation()
