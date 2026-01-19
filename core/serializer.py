"""
Canonical serialization for deterministic hashing.

LECTURE POINTS:
1. "The $50K JSON bug" - Key ordering matters for signatures
2. "Float is forbidden" - 0.1 + 0.2 != 0.3 in floating point
"""

import json
from decimal import Decimal
from typing import Any, Union


class CanonicalSerializer:
    """
    Produces deterministic JSON serialization.

    Critical for signatures: the same data must always produce
    the same bytes, or signatures won't verify.

    Rules:
    1. Keys are sorted alphabetically
    2. No floats - only integers or Decimal strings
    3. No trailing whitespace
    4. Consistent separators
    """

    @staticmethod
    def serialize(obj: Any) -> str:
        """
        Serialize object to canonical JSON string.

        Args:
            obj: Python object (dict, list, primitives)

        Returns:
            Deterministic JSON string

        Raises:
            TypeError: If object contains floats
        """
        return json.dumps(
            obj,
            sort_keys=True,          # Alphabetical key ordering
            separators=(",", ":"),   # No spaces after separators
            default=CanonicalSerializer._default_encoder
        )

    @staticmethod
    def serialize_bytes(obj: Any) -> bytes:
        """Serialize to UTF-8 bytes for hashing."""
        return CanonicalSerializer.serialize(obj).encode("utf-8")

    @staticmethod
    def _default_encoder(obj: Any) -> Any:
        """Custom encoder for special types."""
        if isinstance(obj, float):
            raise TypeError(
                f"Float values are forbidden in canonical serialization! "
                f"Got: {obj}. Use integers (wei) or Decimal strings instead."
            )
        if isinstance(obj, Decimal):
            # Convert Decimal to string to preserve precision
            return str(obj)
        if isinstance(obj, bytes):
            return "0x" + obj.hex()
        raise TypeError(f"Object of type {type(obj)} is not JSON serializable")


def demonstrate_json_bug():
    """
    The $50K JSON Bug Demonstration

    Two dicts that look the same but serialize differently.
    """
    print("=" * 60)
    print("THE $50K JSON BUG")
    print("=" * 60)

    # These look the same when printed
    order1 = {"amount": 100, "price": 50, "side": "buy"}
    order2 = {"side": "buy", "price": 50, "amount": 100}

    print("\nTwo orders that look identical:")
    print(f"  Order 1: {order1}")
    print(f"  Order 2: {order2}")
    print(f"  order1 == order2: {order1 == order2}")

    # But standard JSON serialization differs!
    json1 = json.dumps(order1)
    json2 = json.dumps(order2)

    print(f"\nStandard JSON serialization:")
    print(f"  Order 1: {json1}")
    print(f"  Order 2: {json2}")
    print(f"  json1 == json2: {json1 == json2}")  # FALSE!

    # Canonical serialization fixes this
    canonical1 = CanonicalSerializer.serialize(order1)
    canonical2 = CanonicalSerializer.serialize(order2)

    print(f"\nCanonical serialization:")
    print(f"  Order 1: {canonical1}")
    print(f"  Order 2: {canonical2}")
    print(f"  canonical1 == canonical2: {canonical1 == canonical2}")  # TRUE!

    print("\n" + "=" * 60)


def demonstrate_float_problem():
    """
    Float is Forbidden Demonstration

    Classic floating point precision issue.
    """
    print("=" * 60)
    print("FLOAT IS FORBIDDEN")
    print("=" * 60)

    print("\nIn Python:")
    print(f"  0.1 + 0.2 = {0.1 + 0.2}")
    print(f"  0.1 + 0.2 == 0.3: {0.1 + 0.2 == 0.3}")  # FALSE!

    print(f"\nThe actual value:")
    print(f"  {0.1 + 0.2:.20f}")

    print("\nIn trading, use integers (smallest unit):")
    print("  Instead of: 1.5 ETH")
    print("  Use: 1500000000000000000 wei (1.5 * 10^18)")

    print("\nOr use Decimal for string representation:")
    from decimal import Decimal
    d1 = Decimal("0.1")
    d2 = Decimal("0.2")
    d3 = Decimal("0.3")
    print(f"  Decimal('0.1') + Decimal('0.2') = {d1 + d2}")
    print(f"  Decimal('0.1') + Decimal('0.2') == Decimal('0.3'): {d1 + d2 == d3}")

    print("\n" + "=" * 60)


def demonstrate_serializer_rejects_float():
    """Show that our serializer properly rejects floats."""
    print("=" * 60)
    print("SERIALIZER REJECTS FLOATS")
    print("=" * 60)

    order_with_float = {"amount": 1.5, "symbol": "ETH"}

    print(f"\nTrying to serialize: {order_with_float}")
    try:
        CanonicalSerializer.serialize(order_with_float)
    except TypeError as e:
        print(f"  ERROR: {e}")

    # Correct way
    order_with_int = {"amount_wei": 1500000000000000000, "symbol": "ETH"}
    print(f"\nCorrect approach: {order_with_int}")
    print(f"  Serialized: {CanonicalSerializer.serialize(order_with_int)}")

    print("\n" + "=" * 60)


if __name__ == "__main__":
    demonstrate_json_bug()
    print("\n")
    demonstrate_float_problem()
    print("\n")
    demonstrate_serializer_rejects_float()
