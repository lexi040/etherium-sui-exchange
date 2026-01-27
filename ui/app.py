import streamlit as st
from wallets import generate_eth_wallet, generate_sui_wallet
from database import get_eth_wallets, get_sui_wallets, save_eth_wallet, save_sui_wallet
#from bridge import eth_burn_and_sui_mint, sui_burn_and_eth_mint

st.set_page_config(page_title="ETH ⇄ SUI Bridge", layout="wide")

if "wallet_connected" not in st.session_state:
    st.session_state.wallet_connected = False
if "wallet_type" not in st.session_state:
    st.session_state.wallet_type = None
if "wallet_address" not in st.session_state:
    st.session_state.wallet_address = None

def connection_page():
    st.title("Connect or Create Wallet")

    st.subheader("Connect Existing Wallet")
    eth_wallets = get_eth_wallets()
    sui_wallets = get_sui_wallets()

    eth_choice = st.selectbox("Choose ETH Wallet", ["None"] + [w[1] for w in eth_wallets])
    sui_choice = st.selectbox("Choose SUI Wallet", ["None"] + [w[1] for w in sui_wallets])

    if st.button("Connect"):
        if eth_choice != "None":
            st.session_state.wallet_connected = True
            st.session_state.wallet_type = "ETH"
            st.session_state.wallet_address = eth_choice
        elif sui_choice != "None":
            st.session_state.wallet_connected = True
            st.session_state.wallet_type = "SUI"
            st.session_state.wallet_address = sui_choice
        else:
            st.warning("Select a wallet first!")

    st.subheader("Or Create New Wallet")
    wallet_type = st.radio("Wallet Type", ["ETH", "SUI"])

    if st.button("Create Wallet"):
        if wallet_type == "ETH":
            address, private_key = generate_eth_wallet()
            save_eth_wallet(address, private_key)
            st.success(f"ETH Wallet Created! Address: {address}")
        else:
            public_key, private_key = generate_sui_wallet()
            save_sui_wallet(public_key, private_key)
            st.success(f"SUI Wallet Created! Public Key: {public_key}")

def bridge_page():
    st.title("ETH ⇄ SUI Bridge")

    st.write(f"Connected Wallet ({st.session_state.wallet_type}): {st.session_state.wallet_address}")

    recipient = st.text_input(f"Enter recipient address for the other currency")
    amount = st.number_input("Amount to burn/mint", min_value=0.0, step=0.01)

    if st.button("Execute Bridge"):
        if st.session_state.wallet_type == "ETH":
            eth_burn_and_sui_mint(
                from_wallet=st.session_state.wallet_address,
                to_sui_address=recipient,
                amount=amount
            )
            st.success(f"Burned {amount} ETH → Minted SUI to {recipient}")
        elif st.session_state.wallet_type == "SUI":
            sui_burn_and_eth_mint(
                from_wallet=st.session_state.wallet_address,
                to_eth_address=recipient,
                amount=amount
            )
            st.success(f"Burned {amount} SUI → Minted ETH to {recipient}")

if not st.session_state.wallet_connected:
    connection_page()
else:
    bridge_page()
