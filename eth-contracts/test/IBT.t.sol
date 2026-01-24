// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import {Test, console} from "forge-std/Test.sol";
import {IBT} from "../src/IBT.sol";
import {Ownable} from "@openzeppelin/contracts/access/Ownable.sol";

contract IBTTest is Test {
    IBT public ibt;
    address public owner = address(1);
    address public user = address(2);

    function setUp() public {
        vm.prank(owner);
        ibt = new IBT();
    }

    function test_InitialSupply() public {
        assertEq(ibt.totalSupply(), 1000 * 10**ibt.decimals());
        assertEq(ibt.balanceOf(owner), 1000 * 10**ibt.decimals());
    }

    function test_MintAsOwner() public {
        vm.prank(owner);
        ibt.mint(user, 500);
        assertEq(ibt.balanceOf(user), 500);
    }

    function test_MintAsUser_ShouldFail() public {
        vm.prank(user); 
        vm.expectRevert(
            abi.encodeWithSelector(Ownable.OwnableUnauthorizedAccount.selector, user)
        );

        ibt.mint(user, 500);
    }

    function test_Burn() public {
        vm.prank(owner);
        ibt.burn(100);
        assertEq(ibt.balanceOf(owner), (1000 * 10**ibt.decimals()) - 100);
    }
}