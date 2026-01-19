"""
Transaction analyzer - decode and understand Ethereum transactions.

LECTURE POINTS:
- "4-byte selector" - function identification
- "Read a real transaction" - decode calldata
- "Events are your audit trail" - parse logs
"""

from typing import Dict, Any, Optional, List
from dataclasses import dataclass

from web3 import Web3


# Common function selectors (4-byte signatures)
KNOWN_SELECTORS = {
    "0xa9059cbb": "transfer(address,uint256)",
    "0x23b872dd": "transferFrom(address,address,uint256)",
    "0x095ea7b3": "approve(address,uint256)",
    "0x70a08231": "balanceOf(address)",
    "0x18160ddd": "totalSupply()",
    "0xdd62ed3e": "allowance(address,address)",
    "0x313ce567": "decimals()",
    "0x06fdde03": "name()",
    "0x95d89b41": "symbol()",
    # Uniswap V2
    "0x38ed1739": "swapExactTokensForTokens(uint256,uint256,address[],address,uint256)",
    "0x7ff36ab5": "swapExactETHForTokens(uint256,address[],address,uint256)",
    "0x18cbafe5": "swapExactTokensForETH(uint256,uint256,address[],address,uint256)",
    "0xfb3bdb41": "swapETHForExactTokens(uint256,address[],address,uint256)",
    # Uniswap V3
    "0x414bf389": "exactInputSingle((address,address,uint24,address,uint256,uint256,uint256,uint160))",
    "0xc04b8d59": "exactInput((bytes,address,uint256,uint256,uint256))",
    # WETH
    "0xd0e30db0": "deposit()",
    "0x2e1a7d4d": "withdraw(uint256)",
}

# Common event signatures (topic[0])
KNOWN_EVENTS = {
    "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef": "Transfer(address,address,uint256)",
    "0x8c5be1e5ebec7d5bd14f71427d1e84f3dd0314c0f7b2291e5b200ac8c7c3b925": "Approval(address,address,uint256)",
    "0xd78ad95fa46c994b6551d0da85fc275fe613ce37657fb8d5e3d130840159d822": "Swap(address,uint256,uint256,uint256,uint256,address)",
}


@dataclass
class AnalyzedTransaction:
    """Structured analysis of a transaction."""
    hash: str
    from_address: str
    to_address: Optional[str]
    value_wei: int
    value_ether: str
    gas_limit: int
    gas_used: Optional[int]
    gas_price_gwei: float
    max_fee_gwei: Optional[float]
    priority_fee_gwei: Optional[float]
    nonce: int
    block_number: Optional[int]
    status: Optional[str]  # "success", "reverted", "pending"
    function_name: Optional[str]
    function_selector: Optional[str]
    input_data: str
    total_fee_eth: Optional[str]


class TransactionAnalyzer:
    """
    Analyze Ethereum transactions.

    Usage:
        analyzer = TransactionAnalyzer(client)
        result = analyzer.analyze("0x...")
        print(result.function_name)
    """

    def __init__(self, client):
        """
        Initialize analyzer.

        Args:
            client: ChainClient instance
        """
        self.client = client
        self.w3 = client.w3

    def analyze(self, tx_hash: str) -> AnalyzedTransaction:
        """
        Analyze a transaction by hash.

        Args:
            tx_hash: Transaction hash

        Returns:
            AnalyzedTransaction with decoded info
        """
        # Get transaction
        tx = self.client.get_transaction(tx_hash)
        if not tx:
            raise ValueError(f"Transaction not found: {tx_hash}")

        # Try to get receipt (may not exist if pending)
        receipt = self.client.get_transaction_receipt(tx_hash)

        # Decode function selector
        input_data = tx.get("input", "0x")
        function_selector = None
        function_name = None

        if input_data and len(input_data) >= 10:
            function_selector = input_data[:10]
            function_name = KNOWN_SELECTORS.get(function_selector, "Unknown")

        # Calculate gas price
        gas_price = tx.get("gasPrice", 0)
        max_fee = tx.get("maxFeePerGas")
        priority_fee = tx.get("maxPriorityFeePerGas")

        # Determine status
        status = None
        gas_used = None
        total_fee_eth = None

        if receipt:
            gas_used = receipt.get("gasUsed", 0)
            status = "success" if receipt.get("status") == 1 else "reverted"
            effective_gas_price = receipt.get("effectiveGasPrice", gas_price)
            total_fee_wei = gas_used * effective_gas_price
            total_fee_eth = f"{total_fee_wei / 10**18:.8f}"
        else:
            status = "pending"

        value_wei = tx.get("value", 0)

        return AnalyzedTransaction(
            hash=tx_hash,
            from_address=tx.get("from", ""),
            to_address=tx.get("to"),
            value_wei=value_wei,
            value_ether=f"{value_wei / 10**18:.8f}",
            gas_limit=tx.get("gas", 0),
            gas_used=gas_used,
            gas_price_gwei=gas_price / 10**9 if gas_price else 0,
            max_fee_gwei=max_fee / 10**9 if max_fee else None,
            priority_fee_gwei=priority_fee / 10**9 if priority_fee else None,
            nonce=tx.get("nonce", 0),
            block_number=tx.get("blockNumber"),
            status=status,
            function_name=function_name,
            function_selector=function_selector,
            input_data=input_data if isinstance(input_data, str) else input_data.hex(),
            total_fee_eth=total_fee_eth,
        )

    def get_events(self, tx_hash: str) -> List[Dict[str, Any]]:
        """
        Get decoded events from transaction.

        Args:
            tx_hash: Transaction hash

        Returns:
            List of decoded events
        """
        receipt = self.client.get_transaction_receipt(tx_hash)
        if not receipt:
            return []

        events = []
        for log in receipt.get("logs", []):
            topics = log.get("topics", [])
            if not topics:
                continue

            topic0 = topics[0].hex() if isinstance(topics[0], bytes) else topics[0]
            event_name = KNOWN_EVENTS.get(topic0, "Unknown")

            # Decode Transfer event specially
            decoded = {"name": event_name, "raw": log}

            if "Transfer" in event_name and len(topics) >= 3:
                # ERC-20 Transfer: from and to are indexed
                from_addr = "0x" + topics[1].hex()[-40:] if isinstance(topics[1], bytes) else "0x" + topics[1][-40:]
                to_addr = "0x" + topics[2].hex()[-40:] if isinstance(topics[2], bytes) else "0x" + topics[2][-40:]
                data = log.get("data", "0x")
                if isinstance(data, bytes):
                    data = data.hex()
                value = int(data, 16) if data != "0x" else 0

                decoded["from"] = Web3.to_checksum_address(from_addr)
                decoded["to"] = Web3.to_checksum_address(to_addr)
                decoded["value"] = value

            events.append(decoded)

        return events

    def print_analysis(self, tx_hash: str):
        """Print formatted analysis of transaction."""
        result = self.analyze(tx_hash)

        print("=" * 60)
        print("TRANSACTION ANALYSIS")
        print("=" * 60)
        print(f"\nHash: {result.hash}")
        print(f"Status: {result.status.upper()}")
        print(f"Block: {result.block_number or 'pending'}")
        print(f"\nFrom: {result.from_address}")
        print(f"To: {result.to_address}")
        print(f"Value: {result.value_ether} ETH")
        print(f"\nNonce: {result.nonce}")
        print(f"Gas Limit: {result.gas_limit:,}")
        if result.gas_used:
            print(f"Gas Used: {result.gas_used:,} ({result.gas_used/result.gas_limit*100:.1f}%)")
        if result.max_fee_gwei:
            print(f"Max Fee: {result.max_fee_gwei:.2f} gwei")
        if result.priority_fee_gwei:
            print(f"Priority Fee: {result.priority_fee_gwei:.2f} gwei")
        if result.total_fee_eth:
            print(f"Total Fee: {result.total_fee_eth} ETH")

        if result.function_selector:
            print(f"\nFunction: {result.function_name}")
            print(f"Selector: {result.function_selector}")

        if len(result.input_data) > 10:
            print(f"Calldata: {result.input_data[:66]}...")

        # Get events
        events = self.get_events(tx_hash)
        if events:
            print(f"\nEvents ({len(events)}):")
            for event in events:
                print(f"  - {event['name']}")
                if "from" in event:
                    print(f"    From: {event['from']}")
                    print(f"    To: {event['to']}")
                    print(f"    Value: {event['value']}")

        print("\n" + "=" * 60)


def calculate_selector(function_signature: str) -> str:
    """
    Calculate 4-byte function selector.

    LECTURE POINT: "4-byte selector"
    selector = keccak256(function_signature)[:4]

    Args:
        function_signature: e.g., "transfer(address,uint256)"

    Returns:
        4-byte selector as hex string
    """
    # Keccak-256 hash of the signature
    hash_bytes = Web3.keccak(text=function_signature)
    # Take first 4 bytes
    selector = hash_bytes[:4].hex()
    return "0x" + selector


def demonstrate_selector():
    """Demonstrate function selector calculation."""
    print("=" * 60)
    print("FUNCTION SELECTOR CALCULATION")
    print("=" * 60)

    signatures = [
        "transfer(address,uint256)",
        "approve(address,uint256)",
        "balanceOf(address)",
        "swap(address,address,uint256,uint256,address)",
    ]

    for sig in signatures:
        selector = calculate_selector(sig)
        print(f"\n{sig}")
        print(f"  Selector: {selector}")

    print("\n" + "=" * 60)


def demonstrate_calldata_decoding():
    """Demonstrate decoding transaction calldata."""
    print("=" * 60)
    print("CALLDATA DECODING")
    print("=" * 60)

    # Example: transfer(address to, uint256 amount)
    calldata = (
        "0xa9059cbb"  # selector for transfer(address,uint256)
        "000000000000000000000000742d35cc6634c0532925a3b844bc454e4438f44e"  # to (address, 32 bytes)
        "0000000000000000000000000000000000000000000000000de0b6b3a7640000"  # amount (uint256, 32 bytes)
    )

    print(f"\nRaw calldata:")
    print(f"  {calldata}")

    print(f"\nDecoded:")
    selector = calldata[:10]
    print(f"  Function: {KNOWN_SELECTORS.get(selector, 'Unknown')} ({selector})")

    # Decode parameters (each is 32 bytes = 64 hex chars)
    params = calldata[10:]
    to_address = "0x" + params[:64][-40:]  # Last 20 bytes of first param
    amount_hex = params[64:128]
    amount = int(amount_hex, 16)

    print(f"  To: {to_address}")
    print(f"  Amount: {amount} ({amount / 10**18} tokens if 18 decimals)")

    print("\n" + "=" * 60)


if __name__ == "__main__":
    demonstrate_selector()
    print("\n")
    demonstrate_calldata_decoding()
