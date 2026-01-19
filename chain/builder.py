"""
Transaction builder with fluent API.

Makes it easy to construct transactions step by step.
"""

from typing import Optional, Dict, Any, TYPE_CHECKING
from dataclasses import dataclass, field

if TYPE_CHECKING:
    from .client import ChainClient


@dataclass
class TransactionBuilder:
    """
    Fluent builder for Ethereum transactions.

    Usage:
        tx = (TransactionBuilder()
            .to("0x...")
            .value_ether("0.1")
            .with_gas_estimate(client)
            .build())
    """

    _to: Optional[str] = None
    _value: int = 0
    _data: bytes = field(default_factory=bytes)
    _gas: Optional[int] = None
    _max_fee_per_gas: Optional[int] = None
    _max_priority_fee_per_gas: Optional[int] = None
    _nonce: Optional[int] = None
    _chain_id: int = 11155111  # Sepolia default

    def to(self, address: str) -> "TransactionBuilder":
        """Set recipient address."""
        # Basic validation
        if not address.startswith("0x") or len(address) != 42:
            raise ValueError(f"Invalid address: {address}")
        self._to = address
        return self

    def value(self, wei: int) -> "TransactionBuilder":
        """Set value in wei."""
        if wei < 0:
            raise ValueError("Value cannot be negative")
        self._value = wei
        return self

    def value_ether(self, ether: str) -> "TransactionBuilder":
        """Set value in ether (as string for precision)."""
        from decimal import Decimal
        wei = int(Decimal(ether) * Decimal(10**18))
        return self.value(wei)

    def value_gwei(self, gwei: float) -> "TransactionBuilder":
        """Set value in gwei."""
        return self.value(int(gwei * 10**9))

    def data(self, data: bytes) -> "TransactionBuilder":
        """Set transaction data (for contract calls)."""
        self._data = data
        return self

    def data_hex(self, hex_data: str) -> "TransactionBuilder":
        """Set transaction data from hex string."""
        if hex_data.startswith("0x"):
            hex_data = hex_data[2:]
        self._data = bytes.fromhex(hex_data)
        return self

    def gas(self, gas_limit: int) -> "TransactionBuilder":
        """Set gas limit."""
        self._gas = gas_limit
        return self

    def max_fee(self, wei: int) -> "TransactionBuilder":
        """Set max fee per gas in wei."""
        self._max_fee_per_gas = wei
        return self

    def max_fee_gwei(self, gwei: float) -> "TransactionBuilder":
        """Set max fee per gas in gwei."""
        return self.max_fee(int(gwei * 10**9))

    def priority_fee(self, wei: int) -> "TransactionBuilder":
        """Set max priority fee per gas in wei."""
        self._max_priority_fee_per_gas = wei
        return self

    def priority_fee_gwei(self, gwei: float) -> "TransactionBuilder":
        """Set max priority fee per gas in gwei."""
        return self.priority_fee(int(gwei * 10**9))

    def nonce(self, nonce: int) -> "TransactionBuilder":
        """Set nonce explicitly."""
        self._nonce = nonce
        return self

    def chain_id(self, chain_id: int) -> "TransactionBuilder":
        """Set chain ID."""
        self._chain_id = chain_id
        return self

    def with_gas_estimate(
        self,
        client: "ChainClient",
        buffer_percent: int = 20
    ) -> "TransactionBuilder":
        """
        Estimate and set gas with buffer.

        LECTURE POINT: Always add buffer to gas estimate!
        Estimation is based on current state, but state can change.

        Args:
            client: ChainClient instance
            buffer_percent: Extra gas as percentage (default 20%)
        """
        # Build minimal tx for estimation
        estimate_tx = {"to": self._to, "value": self._value}
        if self._data:
            estimate_tx["data"] = self._data

        estimated = client.estimate_gas(estimate_tx)
        with_buffer = int(estimated * (1 + buffer_percent / 100))
        self._gas = with_buffer

        return self

    def with_current_gas_price(self, client: "ChainClient") -> "TransactionBuilder":
        """Fetch and set current gas prices from network."""
        prices = client.get_gas_price()
        self._max_fee_per_gas = prices["maxFeePerGas"]
        self._max_priority_fee_per_gas = prices["maxPriorityFeePerGas"]
        return self

    def with_nonce(self, client: "ChainClient", address: str) -> "TransactionBuilder":
        """Fetch and set current nonce for address."""
        self._nonce = client.get_nonce(address, pending=True)
        return self

    def build(self) -> Dict[str, Any]:
        """
        Build the transaction dictionary.

        Returns:
            Transaction dict ready for signing

        Raises:
            ValueError: If required fields are missing
        """
        # Validate required fields
        if self._to is None:
            raise ValueError("Transaction 'to' address is required")
        if self._gas is None:
            raise ValueError("Gas limit is required. Use with_gas_estimate() or gas()")
        if self._max_fee_per_gas is None:
            raise ValueError("Max fee is required. Use with_current_gas_price() or max_fee_gwei()")
        if self._nonce is None:
            raise ValueError("Nonce is required. Use with_nonce() or nonce()")

        tx = {
            "to": self._to,
            "value": self._value,
            "gas": self._gas,
            "maxFeePerGas": self._max_fee_per_gas,
            "maxPriorityFeePerGas": self._max_priority_fee_per_gas or 0,
            "nonce": self._nonce,
            "chainId": self._chain_id,
            "type": 2,  # EIP-1559 transaction
        }

        if self._data:
            tx["data"] = self._data

        return tx

    def build_display(self) -> str:
        """Build and return a human-readable string representation."""
        lines = ["Transaction:"]
        lines.append(f"  To: {self._to}")
        lines.append(f"  Value: {self._value} wei ({self._value / 10**18:.6f} ETH)")
        if self._data:
            lines.append(f"  Data: {self._data.hex()[:40]}...")
        lines.append(f"  Gas: {self._gas}")
        if self._max_fee_per_gas:
            lines.append(f"  Max Fee: {self._max_fee_per_gas / 10**9:.2f} gwei")
        if self._max_priority_fee_per_gas:
            lines.append(f"  Priority Fee: {self._max_priority_fee_per_gas / 10**9:.2f} gwei")
        lines.append(f"  Nonce: {self._nonce}")
        lines.append(f"  Chain ID: {self._chain_id}")
        return "\n".join(lines)


def demonstrate_builder():
    """Demo the transaction builder."""
    print("=" * 60)
    print("TRANSACTION BUILDER DEMO")
    print("=" * 60)

    # Simple ETH transfer
    print("\n1. Building simple ETH transfer:")
    tx = (TransactionBuilder()
        .to("0x742d35Cc6634C0532925a3b844Bc454e4438f44E")
        .value_ether("0.01")
        .gas(21000)
        .max_fee_gwei(30)
        .priority_fee_gwei(2)
        .nonce(0)
        .build())

    for key, value in tx.items():
        print(f"  {key}: {value}")

    # Contract call
    print("\n2. Building contract call (transfer):")
    # transfer(address,uint256) = 0xa9059cbb
    transfer_data = (
        "0xa9059cbb"  # function selector
        "000000000000000000000000742d35Cc6634C0532925a3b844Bc454e4438f44E"  # to address (padded)
        "0000000000000000000000000000000000000000000000000de0b6b3a7640000"  # amount (1e18)
    )

    tx2 = (TransactionBuilder()
        .to("0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48")  # USDC contract
        .value(0)  # No ETH for token transfer
        .data_hex(transfer_data)
        .gas(100000)
        .max_fee_gwei(30)
        .priority_fee_gwei(2)
        .nonce(1)
        .chain_id(1)  # Mainnet for this example
        .build())

    print(f"  To (contract): {tx2['to']}")
    print(f"  Data: {tx2['data'].hex()[:50]}...")
    print(f"  Gas: {tx2['gas']}")

    print("\n" + "=" * 60)


if __name__ == "__main__":
    demonstrate_builder()
