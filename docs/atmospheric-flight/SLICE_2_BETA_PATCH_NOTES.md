# Atmospheric Flight — Slice 2 Beta Patch Notes

## Player faction bases

Pilots can now fight the defenses of player-built Rebel and Imperial headquarters (HQs). A pilot can take out an installed turret and open a route for ground troops. Minefields stay active, and players still have to complete the HQ objectives on foot.

**Start with a standard Forward Outpost.** For a short test, find a friendly or hostile HQ on the beta server and pick one check from the [community test plan](SLICE_2_GCW_TEST_PLAN.md). You can participate without organizing a base assault.

## Who can engage?

- Use an opposing faction pilot declared Special Forces on the ground. Match the ship's PvP declaration to the pilot with `/spacepvprebel` or `/spacepvpimperial`. A manual gunner must also be declared and aligned with the ship.
- Wait for the launch protection countdown to expire. Keep the ship within **500 m** of the turret with a clear line of sight. Terrain and buildings can block a shot.
- Select the installed turret and use a manually fired pilot or gunner weapon. Keep the ship moving **above 7 m/s at impact**. Hovering prevents outgoing gun damage to the turret. It does not protect the ship from incoming fire.

| Target | What to expect |
| --- | --- |
| Hostile installed HQ turret | Manual ship guns can damage and destroy it. Guided ship missiles and automatic ship turrets cannot damage it. |
| Friendly HQ turret or a turret approached by an undeclared pilot | No atmospheric exchange of damage. |
| HQ minefield | Ships cannot target, trigger or clear the field. Eligible ground players can still trigger mines. |
| HQ building and objectives | Destroying the last turret leaves the HQ standing. Ground objectives determine the outcome. |

## In the cockpit

- The atmospheric target panel shows the selected ground target's name, distance and health. Use the white direction pointer to bring the target back into view.
- Installed HQ turrets can fire visible bolts at hostile ships. Check the Combat chat tab and ship status for damage. A turret can fire even if its model appears stationary.
- During sustained fire, watch for **HQ turret missile lock!** and listen for the incoming missile alarm. Fire countermeasures within **three seconds** to break the lock. Other turrets can still hit you.
- Eligible opposing pilots and gunners within **120 m** of the HQ at detonation can receive base destruction credit. Taking out a turret alone earns no base destruction award. Group reward checks are pending.

## For base owners

Use **Donate → Deed** at the HQ terminal to install an eligible turret or stock the existing minefield. Check **Management → Defense Status** for turret health, mine count and repair resources. Donated resources restore damaged defenses over time. Reopen the panel to see updated values.

Destroying a turret frees its slot. The one-hour attack lockout can delay ordinary deed donations. The demolition check now ignores ordinary faction HQ NPCs while retaining pet and droid checks.

## Beta limitations and QA tools

- Special Forces HQs currently reject turret donations. HQ S05 is experimental and has incomplete defense data. Use a standard base for the first flight test.
- Authorized QA hosts can use the **GCW Frog** in the usual frog bundle. Rebel and Imperial menus include base deeds, the Small Block Turret and three mine types. The HQ terminal's god-mode **End Attack** action clears the donation lockout for everyone.
- City invasions, broader faction NPC combat and atmospheric bombing are planned for [Slice 3](GOALS.md#slice-3--gcw-warfare). Existing [Slice 1 flight and targeting rules](SLICE_1_BETA_PATCH_NOTES.md) still apply outside these changes.
