from eth_account import Account
import secrets
from nacl.signing import SigningKey
from database import save_eth_wallet, save_sui_wallet

def generate_eth_wallet():
    private_key = "0x" + secrets.token_hex(32)
    account = Account.from_key(private_key)
    save_eth_wallet(account.address, private_key)
    return account.address, private_key

def generate_sui_wallet():
    sui_key = SigningKey.generate()
    private_key = sui_key.encode().hex()
    public_key = sui_key.verify_key.encode().hex()
    save_sui_wallet(public_key, private_key)
    return public_key, private_key
