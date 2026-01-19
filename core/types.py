"""
Type definitions for Ethereum addresses and values.

Provides validation and formatting for common blockchain types.
"""

import re
from typing import Union

from eth_utils import is_checksum_address, to_checksum_address


class Address:
    """
    Validated Ethereum address with checksum support.

    Usage:
        addr = Address("0x742d35Cc6634C0532925a3b844Bc9e7595f...")
        print(addr.checksum)  # Checksummed version
        print(addr.lower)     # Lowercase version
    """

    # Regex for basic address format (40 hex chars)
    ADDRESS_PATTERN = re.compile(r"^0x[0-9a-fA-F]{40}$")

    def __init__(self, address: str):
        """
        Create validated address.

        Args:
            address: Hex string starting with 0x

        Raises:
            ValueError: If address format is invalid
        """
        if not address:
            raise ValueError("Address cannot be empty")

        # Ensure 0x prefix
        if not address.startswith("0x"):
            address = "0x" + address

        # Validate format
        if not self.ADDRESS_PATTERN.match(address):
            raise ValueError(
                f"Invalid address format: {address}. "
                f"Expected 0x followed by 40 hex characters."
            )

        # Store checksummed version
        self._address = to_checksum_address(address)

    @property
    def checksum(self) -> str:
        """Get checksummed address (EIP-55)."""
        return self._address

    @property
    def lower(self) -> str:
        """Get lowercase address."""
        return self._address.lower()

    def is_zero(self) -> bool:
        """Check if this is the zero address."""
        return self._address == "0x0000000000000000000000000000000000000000"

    @staticmethod
    def zero() -> "Address":
        """Get the zero address."""
        return Address("0x0000000000000000000000000000000000000000")

    @staticmethod
    def validate(address: str) -> bool:
        """
        Check if string is a valid address without raising.

        Args:
            address: String to validate

        Returns:
            True if valid address format
        """
        try:
            Address(address)
            return True
        except ValueError:
            return False

    def __str__(self) -> str:
        return self._address

    def __repr__(self) -> str:
        return f"Address({self._address})"

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Address):
            return self._address.lower() == other._address.lower()
        if isinstance(other, str):
            try:
                return self._address.lower() == Address(other)._address.lower()
            except ValueError:
                return False
        return False

    def __hash__(self) -> int:
        return hash(self._address.lower())


def wei_to_ether(wei: int) -> str:
    """
    Convert wei to ether as a string (preserves precision).

    Args:
        wei: Amount in wei (integer)

    Returns:
        String representation of ether amount
    """
    ether = wei / 10**18
    return f"{ether:.18f}".rstrip("0").rstrip(".")


def ether_to_wei(ether: Union[str, int, float]) -> int:
    """
    Convert ether to wei.

    Args:
        ether: Amount in ether (string recommended for precision)

    Returns:
        Amount in wei as integer

    Note:
        For precise amounts, pass ether as string: "1.5"
        Float input works but may have precision issues.
    """
    if isinstance(ether, str):
        # Parse string to avoid float precision issues
        from decimal import Decimal
        return int(Decimal(ether) * Decimal(10**18))
    return int(ether * 10**18)


def gwei_to_wei(gwei: Union[int, float]) -> int:
    """Convert gwei to wei."""
    return int(gwei * 10**9)


def wei_to_gwei(wei: int) -> float:
    """Convert wei to gwei."""
    return wei / 10**9


def demonstrate_address_validation():
    """Show address validation in action."""
    print("=" * 60)
    print("ADDRESS VALIDATION")
    print("=" * 60)

    test_cases = [
        "0x742d35Cc6634C0532925a3b844Bc454e4438f44E",  # Valid checksum
        "0x742d35cc6634c0532925a3b844bc454e4438f44e",  # Valid lowercase
        "742d35Cc6634C0532925a3b844Bc454e4438f44E",    # Missing 0x
        "0x742d35Cc",                                    # Too short
        "0xGGGd35Cc6634C0532925a3b844Bc454e4438f44E",  # Invalid hex
        "",                                              # Empty
    ]

    for addr_str in test_cases:
        print(f"\nInput: '{addr_str}'")
        try:
            addr = Address(addr_str)
            print(f"  Valid! Checksum: {addr.checksum}")
        except ValueError as e:
            print(f"  Invalid: {e}")

    print("\n" + "=" * 60)


def demonstrate_wei_conversions():
    """Show wei/ether conversions."""
    print("=" * 60)
    print("WEI CONVERSIONS")
    print("=" * 60)

    print("\n1 ETH in wei:")
    one_eth = ether_to_wei("1")
    print(f"  {one_eth:,} wei")

    print("\n1.5 ETH in wei:")
    eth_1_5 = ether_to_wei("1.5")
    print(f"  {eth_1_5:,} wei")

    print("\nBack to ETH:")
    print(f"  {eth_1_5:,} wei = {wei_to_ether(eth_1_5)} ETH")

    print("\nGas prices (gwei to wei):")
    print(f"  30 gwei = {gwei_to_wei(30):,} wei")
    print(f"  100 gwei = {gwei_to_wei(100):,} wei")

    print("\n" + "=" * 60)


if __name__ == "__main__":
    demonstrate_address_validation()
    print("\n")
    demonstrate_wei_conversions()
