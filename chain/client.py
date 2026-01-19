"""
Ethereum chain client for RPC interactions.

Handles connection, queries, and transaction submission.
"""

import os
import time
from typing import Optional, Dict, Any

from web3 import Web3
from web3.exceptions import TransactionNotFound
from dotenv import load_dotenv

# Load .env file
load_dotenv()


class ChainClient:
    """
    Client for interacting with Ethereum blockchain.

    Usage:
        client = ChainClient()  # Uses ALCHEMY_RPC_URL from env
        balance = client.get_balance("0x...")
        nonce = client.get_nonce("0x...")
    """

    # Sepolia chain ID
    SEPOLIA_CHAIN_ID = 11155111
    MAINNET_CHAIN_ID = 1

    def __init__(self, rpc_url: Optional[str] = None, chain_id: int = SEPOLIA_CHAIN_ID):
        """
        Initialize chain client.

        Args:
            rpc_url: RPC endpoint URL. If None, reads from ALCHEMY_RPC_URL env var.
            chain_id: Chain ID (default: Sepolia)
        """
        if rpc_url is None:
            rpc_url = os.environ.get("ALCHEMY_RPC_URL")
            if not rpc_url:
                raise ValueError(
                    "No RPC URL provided. Set ALCHEMY_RPC_URL environment variable "
                    "or pass rpc_url parameter."
                )

        self.rpc_url = rpc_url
        self.chain_id = chain_id
        self.w3 = Web3(Web3.HTTPProvider(rpc_url))

        if not self.w3.is_connected():
            raise ConnectionError(f"Failed to connect to {rpc_url}")

    def get_balance(self, address: str) -> int:
        """
        Get ETH balance in wei.

        Args:
            address: Ethereum address

        Returns:
            Balance in wei
        """
        return self.w3.eth.get_balance(address)

    def get_balance_ether(self, address: str) -> str:
        """Get ETH balance as formatted string."""
        wei = self.get_balance(address)
        return f"{self.w3.from_wei(wei, 'ether'):.6f} ETH"

    def get_nonce(self, address: str, pending: bool = True) -> int:
        """
        Get transaction count (nonce) for address.

        LECTURE POINT: "Nonce is your transaction counter"
        - Use 'pending' to include unconfirmed transactions
        - Use 'latest' for only confirmed transactions

        Args:
            address: Ethereum address
            pending: If True, includes pending transactions in count

        Returns:
            Next nonce to use
        """
        block_identifier = "pending" if pending else "latest"
        return self.w3.eth.get_transaction_count(address, block_identifier)

    def get_gas_price(self) -> Dict[str, int]:
        """
        Get current gas prices (EIP-1559).

        LECTURE POINT: "EIP-1559 on one slide"
        - baseFee: Network-determined, burned
        - maxPriorityFee: Tip to validator
        - maxFeePerGas: Maximum you're willing to pay

        Returns:
            Dict with baseFee, maxPriorityFee, maxFeePerGas (all in wei)
        """
        latest_block = self.w3.eth.get_block("latest")
        base_fee = latest_block.get("baseFeePerGas", 0)

        # Suggest priority fee (tip)
        # This is a simple heuristic; production would use fee history
        max_priority_fee = self.w3.eth.max_priority_fee

        # Max fee = 2 * base fee + tip (gives room for base fee increase)
        max_fee = 2 * base_fee + max_priority_fee

        return {
            "baseFeePerGas": base_fee,
            "maxPriorityFeePerGas": max_priority_fee,
            "maxFeePerGas": max_fee,
        }

    def estimate_gas(self, transaction: Dict[str, Any]) -> int:
        """
        Estimate gas required for transaction.

        Args:
            transaction: Transaction dict (to, value, data, etc.)

        Returns:
            Estimated gas units
        """
        return self.w3.eth.estimate_gas(transaction)

    def send_raw_transaction(self, signed_tx_bytes: bytes) -> str:
        """
        Send signed transaction to network.

        Args:
            signed_tx_bytes: Signed transaction bytes (from sign_transaction)

        Returns:
            Transaction hash as hex string
        """
        tx_hash = self.w3.eth.send_raw_transaction(signed_tx_bytes)
        return tx_hash.hex()

    def get_transaction(self, tx_hash: str) -> Optional[Dict[str, Any]]:
        """
        Get transaction details by hash.

        Args:
            tx_hash: Transaction hash

        Returns:
            Transaction dict or None if not found
        """
        try:
            tx = self.w3.eth.get_transaction(tx_hash)
            return dict(tx)
        except TransactionNotFound:
            return None

    def get_transaction_receipt(self, tx_hash: str) -> Optional[Dict[str, Any]]:
        """
        Get transaction receipt (only available after confirmation).

        Args:
            tx_hash: Transaction hash

        Returns:
            Receipt dict or None if not yet mined
        """
        try:
            receipt = self.w3.eth.get_transaction_receipt(tx_hash)
            return dict(receipt)
        except TransactionNotFound:
            return None

    def wait_for_receipt(
        self,
        tx_hash: str,
        timeout: int = 120,
        poll_interval: float = 2.0
    ) -> Dict[str, Any]:
        """
        Wait for transaction to be mined.

        LECTURE POINT: "Reverts still cost money"
        Check receipt.status: 1 = success, 0 = reverted (but gas is consumed!)

        Args:
            tx_hash: Transaction hash
            timeout: Maximum seconds to wait
            poll_interval: Seconds between checks

        Returns:
            Transaction receipt

        Raises:
            TimeoutError: If transaction not mined within timeout
        """
        receipt = self.w3.eth.wait_for_transaction_receipt(
            tx_hash,
            timeout=timeout,
            poll_latency=poll_interval
        )
        return dict(receipt)

    def get_block(self, block_identifier: str = "latest") -> Dict[str, Any]:
        """Get block by number or 'latest'/'pending'."""
        block = self.w3.eth.get_block(block_identifier)
        return dict(block)

    def get_logs(
        self,
        address: Optional[str] = None,
        topics: Optional[list] = None,
        from_block: int = 0,
        to_block: str = "latest"
    ) -> list:
        """
        Get event logs.

        Args:
            address: Contract address to filter
            topics: Event topics to filter
            from_block: Start block
            to_block: End block

        Returns:
            List of log entries
        """
        filter_params = {
            "fromBlock": from_block,
            "toBlock": to_block,
        }
        if address:
            filter_params["address"] = address
        if topics:
            filter_params["topics"] = topics

        logs = self.w3.eth.get_logs(filter_params)
        return [dict(log) for log in logs]


def demonstrate_client():
    """Demo the chain client functionality."""
    print("=" * 60)
    print("CHAIN CLIENT DEMO")
    print("=" * 60)

    try:
        client = ChainClient()
        print(f"\nConnected to Sepolia (Chain ID: {client.chain_id})")

        # Get current block
        block = client.get_block("latest")
        print(f"\nLatest block: {block['number']}")
        print(f"Block timestamp: {block['timestamp']}")
        print(f"Base fee: {block.get('baseFeePerGas', 0) / 10**9:.2f} gwei")

        # Get gas prices
        gas = client.get_gas_price()
        print(f"\nCurrent gas prices:")
        print(f"  Base fee: {gas['baseFeePerGas'] / 10**9:.2f} gwei")
        print(f"  Priority fee: {gas['maxPriorityFeePerGas'] / 10**9:.2f} gwei")
        print(f"  Max fee: {gas['maxFeePerGas'] / 10**9:.2f} gwei")

        # Example balance check (Vitalik's address)
        vitalik = "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045"
        print(f"\nExample balance check (Vitalik):")
        print(f"  Address: {vitalik}")
        # Note: On Sepolia this will be different than mainnet
        balance = client.get_balance(vitalik)
        print(f"  Balance: {client.w3.from_wei(balance, 'ether'):.6f} ETH")

    except Exception as e:
        print(f"\nError: {e}")
        print("Make sure ALCHEMY_RPC_URL is set in your .env file")

    print("\n" + "=" * 60)


if __name__ == "__main__":
    demonstrate_client()
