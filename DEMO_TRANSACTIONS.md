# Demo Transaction Hashes

Pre-selected transactions for lecture demonstrations.

## Sepolia Testnet Transactions

Use these for live demos. All are on Sepolia testnet.

### 1. Simple ETH Transfer
```
Hash: [Will be created when you run demo_05]
Purpose: Show basic transaction structure
What to highlight:
  - value field (amount in wei)
  - gas used (21000 for simple transfer)
  - nonce
  - from/to addresses
```

### 2. Your Demo Transaction
After running `demo_05_send_transaction.py`, save the hash here:
```
Hash: _______________________________________________
Block: _____
```

## Mainnet Transactions (for viewing/analysis only)

These are real mainnet transactions - use for showing complex examples.

### 1. Historic First Uniswap V1 Transaction
```
Hash: 0x5c504ed432cb51138bcf09aa5e8a410dd4a1e204ef84bfed1be16dfba1b22060
Purpose: Historic significance
Note: This is the first ever Uniswap trade (Nov 2018)
Link: https://etherscan.io/tx/0x5c504ed432cb51138bcf09aa5e8a410dd4a1e204ef84bfed1be16dfba1b22060
```

### 2. Large USDC Transfer (Example)
```
Search on Etherscan for recent USDC transfers
Purpose: Show ERC-20 transfer calldata
What to highlight:
  - Function selector: 0xa9059cbb
  - Decode to/amount parameters
  - Transfer event in logs
```

### 3. Uniswap V2 Swap (Example)
```
Find at: https://etherscan.io/txs?a=0x7a250d5630b4cf539739df2c5dacb4c659f2488d
Purpose: Show complex calldata and multiple events
What to highlight:
  - swapExactTokensForTokens selector
  - Multiple Transfer events
  - Swap event from pair contract
```

### 4. Failed/Reverted Transaction
```
Search for reverted transactions on Etherscan
Purpose: Show that gas is still consumed on failure
What to highlight:
  - status = 0 (failed)
  - gasUsed still > 0
  - Error message (if available)
```

## How to Find Fresh Examples

### On Sepolia:
1. Go to https://sepolia.etherscan.io/
2. Click on latest block
3. Pick any transaction

### On Mainnet:
1. Go to https://etherscan.io/
2. For ERC-20: https://etherscan.io/token/0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48 (USDC)
3. For Uniswap: https://etherscan.io/address/0x7a250d5630b4cf539739df2c5dacb4c659f2488d

## Quick Links

- Sepolia Etherscan: https://sepolia.etherscan.io/
- Mainnet Etherscan: https://etherscan.io/
- 4byte Signature Database: https://www.4byte.directory/
- Sepolia Faucet: https://sepoliafaucet.com/

## Pre-Lecture Checklist

- [ ] Fund demo wallet with Sepolia ETH
- [ ] Run demo_05 and save transaction hash above
- [ ] Test RPC connection works
- [ ] Have Etherscan tabs open for quick reference
