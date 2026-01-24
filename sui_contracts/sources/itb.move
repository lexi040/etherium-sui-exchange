module itb::itb {
    use sui::coin::{Self, TreasuryCap, Coin};

    public struct ITB has drop {}

    fun init(witness: ITB, ctx: &mut TxContext) {
        let (treasury_cap, metadata) = coin::create_currency(
            witness, 
            9,                             
            b"ITB",                        
            b"Introduction to Blockchain", 
            b"Sui version of ITB Token",   
            option::none(),               
            ctx
        );
        transfer::public_freeze_object(metadata);
        transfer::public_transfer(treasury_cap, tx_context::sender(ctx));
    }

    public entry fun mint(
        cap: &mut TreasuryCap<ITB>, 
        amount: u64, 
        recipient: address, 
        ctx: &mut TxContext
    ) {
        let coin = coin::mint(cap, amount, ctx);
        transfer::public_transfer(coin, recipient);
    }

    public entry fun burn(cap: &mut TreasuryCap<ITB>, coin: Coin<ITB>) {
        coin::burn(cap, coin);
    }

    #[test_only]
    public fun init_for_testing(ctx: &mut TxContext) {
        init(ITB {}, ctx);
    }
}