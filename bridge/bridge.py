from web3 import Web3
import requests 
import json
from config import *

w3 = Web3(Web3.HTTPProvider(ETH_NODE))
with open("src/itb_abi.json", "r") as f: 
    eth_abi = json.load(f)

eth_contract = w3.eth.contract(address=ETH_IBT_ADDRESS, abi=eth_abi)

bridge_account = w3.eth.account.from_key(ETH_BRIDGE_PRIVATE_KEY)

def sui_mint(amount: int, recipient: str):
    """
    Mint SUI tokens to a recipient.
    """
    payload = {
        "jsonrpc": "2.0",
        "method": "sui_executeMoveCall",
        "params": [{
            "package_object_id": SUI_IBT_PACKAGE,
            "module": "itb",
            "function": "mint",
            "type_arguments": [],
            "arguments": [SUI_TREASURY_CAP_ID, amount, recipient]
        }],
        "id": 1
    }
    resp = requests.post(SUI_RPC, json=payload)
    print(f"[SUI MINT] Mint {amount} SUI to {recipient}: {resp.json()}")
    return resp.json()

def eth_burn_and_sui_mint(user_eth_address: str, user_eth_private_key: str, recipient_sui: str, amount: float):

    tx = eth_contract.functions.burn(amount).buildTransaction({
        "from": user_eth_address,
        "nonce": w3.eth.get_transaction_count(user_eth_address),
        "gas": 200_000,
        "gasPrice": w3.toWei("50", "gwei")
    })

    signed_tx = w3.eth.account.sign_transaction(tx, private_key=user_eth_private_key)
    tx_hash = w3.eth.send_raw_transaction(signed_tx.rawTransaction)
    print(f"[ETH → SUI] Burn {amount} ETH from {user_eth_address}, tx: {tx_hash.hex()}")

    mint_resp = sui_mint(amount, recipient_sui)
    return tx_hash, mint_resp

def sui_burn_and_eth_mint(user_sui_address: str, user_sui_private_key: str, recipient_eth: str, amount: float):

    payload = {
        "jsonrpc": "2.0",
        "method": "sui_executeMoveCall",
        "params": [{
            "package_object_id": SUI_IBT_PACKAGE,
            "module": "itb",
            "function": "burn",
            "type_arguments": [],
            "arguments": [user_sui_address, amount]
        }],
        "id": 1
    }
    resp = requests.post(SUI_RPC, json=payload)
    print(f"[SUI → ETH] Burn {amount} SUI from {user_sui_address}: {resp.json()}")

    tx = eth_contract.functions.mint(recipient_eth, amount).buildTransaction({
        "from": bridge_account.address,
        "nonce": w3.eth.get_transaction_count(bridge_account.address),
        "gas": 200_000,
        "gasPrice": w3.toWei("50", "gwei")
    })
    signed_tx = bridge_account.sign_transaction(tx)
    tx_hash = w3.eth.send_raw_transaction(signed_tx.rawTransaction)
    print(f"[SUI → ETH] Mint {amount} ETH to {recipient_eth}, tx: {tx_hash.hex()}")

    return resp.json(), tx_hash
