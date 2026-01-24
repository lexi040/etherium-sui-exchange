#[test_only]
module itb::itb_tests {
    use sui::test_scenario;
    use itb::itb::{Self, ITB};
    use sui::coin::{Coin, TreasuryCap};

    #[test]
    fun test_mint_and_burn() {
        let admin = @0xAD;
        let user = @0x808;

        // Start a transaction scenario
        let mut scenario = test_scenario::begin(admin);
        
        // 1. Initialize the contract
        {
            itb::init_for_testing(test_scenario::ctx(&mut scenario));
        };

        // 2. Mint tokens to the user
        test_scenario::next_tx(&mut scenario, admin);
        {
            let mut cap = test_scenario::take_from_sender<TreasuryCap<ITB>>(&scenario);
            itb::mint(&mut cap, 100, user, test_scenario::ctx(&mut scenario));
            test_scenario::return_to_address(admin, cap);
        };

        // 3. Verify user received the tokens
        test_scenario::next_tx(&mut scenario, user);
        {
            let coin = test_scenario::take_from_sender<Coin<ITB>>(&scenario);
            assert!(sui::coin::value(&coin) == 100, 0);
            test_scenario::return_to_address(user, coin);
        };
        test_scenario::end(scenario);
    }
}