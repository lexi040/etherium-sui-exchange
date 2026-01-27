import time
import subprocess
from web3 import Web3

ETH_RPC = "http://127.0.0.1:8545"
CONTRACT_ADDRESS = "0x..." 
ABI = [{"anonymous":False,"inputs":[{"indexed":True,"name":"from","type":"address"},{"indexed":True,"name":"to","type":"address"},{"indexed":False,"name":"value","type":"uint256"}],"name":"Transfer","type":"event"}]

w3 = Web3(Web3.HTTPProvider(ETH_RPC))
contract = w3.eth.contract(address=CONTRACT_ADDRESS, abi=ABI)

def relay_to_sui(user_address, amount):
    print(f"\n[BRIDGE]Event Detected!")
    print(f"[BRIDGE] User {user_address} burned {amount} IBT on Ethereum.")
    print(f"[BRIDGE]Action: Minting {amount} IBT on Sui for {user_address}")
    

    sui_cmd = f"sui client call --package <PKG_ID> --module ibt --function mint --args <TREASURY_CAP_ID> {amount} {user_address}"
    print(f"[BRIDGE] Executing: {sui_cmd}")

def watch_events():
    print("Relayer is watching Ethereum for Burn events...")

    event_filter = contract.events.Transfer.create_filter(from_block='latest')
    while True:
        for event in event_filter.get_new_entries():
            if event['args']['to'] == "0x7b2a759c8d1f3e4a5b6c7d8e9f0a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a":
                relay_to_sui(event['args']['from'], event['args']['value'])
        time.sleep(2)

if __name__ == "__main__":
    watch_events()