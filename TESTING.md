# In-game checks

Agents can't launch the game, so a person runs these. Enable **Large Diving Suit Locker** from `LocalMods`, with Home & Harbor on. Mark each line pass or fail.

| # | Area | Do | Expect |
|---|---|---|---|
| 0 | Load | Start the game with the mod enabled and open the console. | No red or yellow lines mentioning `Large Diving Suit Locker`, `ldsl_largedivingsuitlocker` or `ldsl_largeoxygentankshelf`. |
| 1 | Editor | Open the submarine editor and search for "Large Diving Suit Locker". | It's listed under Diving, with the five-row rack art and the name and description shown. Place one: the five frames line up with the five rows. |
| 2 | Catalog | In a campaign, get a Device Catalog and open the Storage category. | "Large Diving Suit Locker" is listed at 400 marks, 10 iron and 6 rubber. |
| 3 | Placing | Place one in your outpost and one in your submarine. | It attaches to the wall in both, the materials and marks are taken, and it can't be placed on top of another container. |
| 4 | Storage | Open it and put in five diving suits (try a normal, a combat and an abyss suit). Try an exosuit. | Five slots in one row; each suit shows on its own shelf row, not overlapping. The exosuit is refused. The inventory window isn't cut off or oversized. |
| 5 | Power | Wire `power_in` to a junction box. Put in a suit with a part-used oxygen tank. | The tank refills while powered and stops when the power is cut. The locker draws 30. |
| 6 | Oxygen link | Check the link to the oxygen generator (editor: link it; catalog-placed: see whether it behaves like the normal locker next to it). | It refills the same way a normal locker does in the same room. |
| 7 | Bots | Give a bot Clean up items with loose suits on the floor. | Bots put suits into the large locker. |
| 8 | Save | Save, quit and reload. | The locker and its suits are still there. |
| 9 | Limit | Place more than five in one outpost. | The sixth is refused. |
| 10 | No expansion | Disable Home & Harbor, keep the mod on, start the game. | No errors; the Large Diving Suit Locker and the Large Oxygen Tank Shelf are both in the submarine editor. |
| 11 | Assigned Suits | With Assigned Suits and home lockers on, assign a suit while it's in the large locker, have its owner wear it, and send a bot to clean up spare suits. | The bot fills four slots and leaves one empty for the assigned suit. |
| 12 | Shelf: editor | Submarine editor, search "Large Oxygen Tank Shelf". | Listed under Diving with the tall two-column legacy shelf art. |
| 13 | Shelf: storage | Put in ten oxygen tanks, then a welding fuel tank in place of one. | Ten slots; each tank shows in its own place, two columns of five, not overlapping. Welding fuel is accepted. The window isn't cut off. |
| 14 | Shelf: refill | Wire `power_in`; put in part-used tanks. Then cut the power. | Tanks refill while powered, about as fast as in the three-tank shelf (not twice as fast), and stop without power. Draws 50. |
| 15 | Shelf: catalog | Device Catalog, Storage. | "Large Oxygen Tank Shelf" at 150 marks, 3 iron and 3 rubber; a sixth in one outpost is refused. |
| 16 | Shelf: save | Put ten tanks in a placed shelf, save, quit and reload. | All ten tanks are still in their slots, including slots 4-10. |

## Descendant add-on

Enable **Large Diving Suit Locker - Descendant** from `LocalMods`, with Home & Harbor on. The base package may be on or off; run D1-D4 once with each.

| # | Area | Do | Expect |
|---|---|---|---|
| D0 | Load | Start the game and open the console. | No red or yellow lines mentioning `Large Diving Suit Locker - Descendant`, `ldsl_descendantlargedivingsuitlocker` or `ldsl_descendantlargeoxygentankshelf`. |
| D1 | Editor | Submarine editor, search "Descendants". | The locker's tile shows the navy crate shelf, the shelf's tile the Descendant three-tank shelf. "Large Diving Suit Locker (Descendants)" is listed under Diving (Descendants). Navy posts and five shelf rails over a dark panel wall, a narrow cubby on the left of each row and a blue plate on the top rail. Flip it horizontally: the art mirrors cleanly. |
| D2 | Storage | Put in five diving suits. | Five slots in one row; each suit lies on its own shelf, helmet in the left cubby, behind the rails. |
| D2b | Shelf | Search "Large Oxygen Tank Shelf (Descendants)", place it beside the locker and a Descendant three-tank shelf ("Oxygen Tank Shelf (Descendants)"), put part-used tanks in both, power both. | Same navy posts and rails; tanks in two columns of five, each on a rail. Its tanks refill about as fast as in the Descendant three-tank shelf (1.5 times the normal shelf). It draws 50, and is in the Device Catalog at 150 marks, 3 iron and 3 rubber. |
| D3 | Power and catalog | Repeat checks 2, 5 and 6 above for the Descendant locker. | 400 marks, 10 iron, 6 rubber; draws 30; refills like the normal locker. |
| D4 | Save | With five suits in the Descendant locker and ten tanks in the Descendant shelf, save, quit and reload. | Both items and all their suits and tanks are still there. |
| D5 | No expansion | Disable Home & Harbor, keep this package on, start the game. | No errors; both Descendant items are simply absent. |
