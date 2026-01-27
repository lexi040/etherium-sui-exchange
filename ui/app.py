import streamlit as st
import streamlit.components.v1 as components
from wallets import generate_eth_wallet, generate_sui_wallet
from database import get_eth_wallets, get_sui_wallets, save_eth_wallet, save_sui_wallet
#from bridge import eth_burn_and_sui_mint, sui_burn_and_eth_mint

st.set_page_config(page_title="ETH ⇄ SUI Bridge", layout="wide")

if "eth_address" not in st.session_state:
    st.session_state.eth_address = None
if "sui_address" not in st.session_state:
    st.session_state.sui_address = None
if "wallet_connected" not in st.session_state:
    st.session_state.wallet_connected = False

def wallet_auth_component():
    wallet_js = """
    <div style="display: flex; gap: 20px; justify-content: center;">
        <button id="eth_btn" style="padding: 10px 20px; background: #f6851b; color: white; border-radius: 5px;">Connect MetaMask</button>
        <button id="sui_btn" style="padding: 10px 20px; background: #6fbcf0; color: white; border-radius: 5px;">Connect Sui Wallet</button>
    </div>

    <script>
    const sendData = (type, addr) => {
        window.parent.postMessage({
            isStreamlitMessage: true,
            type: "streamlit:setComponentValue",
            value: {type: type, address: addr}
        }, "*");
    };

    document.getElementById('eth_btn').onclick = async () => {
        // Look for provider in parent window because Streamlit uses iframes
        const provider = window.ethereum || window.parent.ethereum;
        if (provider) {
            const accounts = await provider.request({ method: 'eth_requestAccounts' });
            sendData("ETH", accounts[0]);
        } else { alert("MetaMask not detected! Refresh page."); }
    };

    document.getElementById('sui_btn').onclick = async () => {
        const sui = window.suiWallet || window.parent.suiWallet;
        if (sui) {
            await sui.requestPermissions();
            const accounts = await sui.getAccounts();
            sendData("SUI", accounts[0]);
        } else { alert("Sui Wallet not detected! Refresh page."); }
    };
    </script>
    """
    data = components.html(wallet_js, height=120)
    return data

def connection_page():
    st.title(" Authenticate Wallets")

    auth_data = wallet_auth_component()

    if auth_data:
        if auth_data['type'] == "ETH":
            st.session_state.eth_address = auth_data['address']
        if auth_data['type'] == "SUI":
            st.session_state.sui_address = auth_data['address']

    col1, col2 = st.columns(2)
    with col1:
        st.write(f"**MetaMask Status:** { st.session_state.eth_address if st.session_state.eth_address else '❌ Not Connected'}")
    with col2:
        st.write(f"**Sui Status:** { st.session_state.sui_address if st.session_state.sui_address else '❌ Not Connected'}")

    if st.session_state.eth_address and st.session_state.sui_address:
        if st.button("Enter Bridge"):
            st.session_state.wallet_connected = True
            st.rerun()
    
    st.divider()
    st.subheader("Manual Wallet Management (Fallback)")

def bridge_page():
    st.title("Transfer IBT Tokens")
    
    st.sidebar.success("Wallets Authenticated")
    st.sidebar.write(f"**ETH:** {st.session_state.eth_address[:10]}...")
    st.sidebar.write(f"**SUI:** {st.session_state.sui_address[:10]}...")

    direction = st.radio("Bridge Direction", ["Ethereum → Sui", "Sui → Ethereum"])
    amount = st.number_input("Amount of IBT to Bridge", min_value=1)

    if st.button("Execute Bridge Transfer"):
        with st.spinner("Processing Bridge Transaction"):
            if direction == "Ethereum → Sui":
                st.success(f"Successfully burned {amount} IBT on Ethereum. Minting on Sui for {st.session_state.sui_address}...")
            else:
                st.success(f"Successfully burned {amount} IBT on Sui. Minting on Ethereum for {st.session_state.eth_address}...")
        st.balloons()

if not st.session_state.wallet_connected:
    connection_page()
else:
    bridge_page()