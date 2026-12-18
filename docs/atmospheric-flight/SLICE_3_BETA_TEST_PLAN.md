# Slice 3 community test plan

[Patch notes](SLICE_3_BETA_PATCH_NOTES.md) · [Copy the bug report](SLICE_3_BUG_REPORT.md)

**One test is enough.** Include the test ID and report passes as well as failures. Use ordinary equipment for balance feedback. Record any QA gear, server multipliers or custom key bindings. Coordinate with a willing opponent for PvP tests.

## Solo checks

| ID | Try this | Expected result |
| --- | --- | --- |
| S1 | Fly toward active Restuss as a Combatant. Try a low pass, then climb. | A warning and altitude correction keep you out of low combat. High flight works. |
| S2 | Outside Restuss, go ground Special Forces and register your ship for the same side. Wait for registration to finish. Enter low and try changing allegiance inside the inner region. | Low flight works. Allegiance stays unchanged inside. Outside, check stand-down and re-registration. |
| S3 | Find a living opposing patrol. Use T, Tab, Y and X. Turn away and back. Kill the selected soldier and cycle again. | The bracket, pointer and status agree. A dead contact clears. If there are no enemies, record what is visible before reporting empty selection. |
| S4 | Hold a target while stationary, then shoot while flying above 7 m/s. Use an eligible hostile soldier and compare GCW before and after a solo kill. | Selection works at either speed. Only the moving pass deals damage at default settings. One eligible kill pays once even if two chat tabs report it. |
| S5 | Approach hostile infantry within 200 m. Break a lock with countermeasures. On another pass, fly out of range during the warning. | Audible warning and time to react. No hit from a broken lock. Several soldiers should not start simultaneous locks on one ship. Record turret fire separately. |
| S6 | Join an active city invasion. Try soldiers, walkers, turrets, barricades, towers and vehicle points. Test both attacking and defending sides if possible. | Hostile targets take damage and report hits. Friendly or inactive targets stay protected. A destroyed vehicle point stops producing vehicles. Report any missing objective or quest credit separately. |
| S7 | Approach a battlefield from outside, then try launching while enrolled on foot. | No low fly-in, participant attack or launch from inside. Confirm normal operation after leaving. |
| S8 | Repeat a low pass over Restuss twice. Then use target keys and fire. | Record pause time, duration, drive type and whether the whole screen freezes or only NPCs jump. Compare first and repeat passes. Leave diagnostic logging off for the baseline. |
| S9 | Cycle and shoot womp rats on Tatooine, then fly in ordinary space. | Rat collection credit still works. Space targeting, reticle and damage behave normally. |

## S10 | Optional NPC targets

Use the [Kuat QA table and waypoints](SLICE_3_NPC_TARGETS.md#first-flight-on-kuat). The community defaults leave ordinary troops out of ship targeting.

1. Start with a Combatant pilot and a matching Combatant ship. Leave space PvP off. On Tatooine, fly an Imperial ship near -72, -5577 or a Rebel ship near 970, 2513. Confirm at least two eligible enemies are alive and in view before firing. At the first site look for a Rebel trooper and crackdown recruits.
2. Clear your target between key tests. Try T and Y repeatedly, then Tab and X with a soldier under the reticle. Record which targets each key selects and whether the HUD follows. Check that friendlies, recruiters and dead soldiers are skipped. One surviving enemy can make cycling appear stuck.
3. Check the missile warning and countermeasures within 200 m. Make a moving gun pass, kill one enemy, then select a surviving enemy. If the ordinary Rebel trooper is dead, its spawner uses a 3-4 minute delay. Other variants may have different timers.
4. Land and check the corpse. Kuat allows normal loot rolls for Rebel targets and suppresses loot for Imperial targets killed by ships. Compare a ground kill of the same type. Report the variant, key, surviving enemies, last shooter and corpse access.
5. Confirm that a Combatant cannot engage the hard Rebel guardsman or hard Imperial command security guard listed in the QA table. Repeat as matching Special Forces on ground and ship. Check reciprocal fire. Repeat as neutral, On Leave and with mismatched factions and expect no engagement.
6. During an active invasion, try an ordinary enabled soldier with either the ship or soldier inside the city boundary. Combatant fire must fail in both directions. Repeat outside the boundary, then after cleanup. Verify that Restuss, invasion troops, base turrets and player PvP still require Special Forces.

## S11 | Deep Space PvP

Enter Deep Space as a faction pilot with god mode off. Record ship allegiance and PvP status. Try `/spacePvpNeutral` as the pilot. Expect “Ship PvP is controlled by this zone.” Check that allegiance stays unchanged. Try both faction registration commands, then reconnect and repeat. In ordinary space, confirm stand-down works again.

With an opposing pilot, verify both ships remain attackable before and after the stand-down attempt. Repeat with a privateer registered for a faction. Use Deep Space for this test. Kessel blocks stand-down too, but does not force zone-wide PvP.

## Two or three players

**P1 · Restuss GCW at distance.** Use opposing Special Forces characters of similar level with positive GCW rank and daily rewards available. Register the ship outside Restuss. Keep both players inside the active PvP region. Avoid NPC interference. Record the shooter's points and PvP kill count.

1. Use a manual ship gun against the volunteer on foot. Damage or first incapacitation alone should not pay kill credit.
2. Complete a PvP death from **over 80 m and within 500 m**. If the player recovers, make the next pass during incapacitation weakness. Record distance at death, the points change, kill count and messages.
3. Repeat within 80 m. Expect one eligible award and one kill per death at either range. Reverse factions if possible. Report zero, duplicate or unexpected awards.
4. With a third player, use a manual gunner while the pilot holds fire outside 80 m. Verify the gunner receives credit. Separate nearby-player rewards from damage credit.

**P2 · Protections.** Try a friendly target and an enrolled battlefield participant from outside. Neither should take damage. Have a ground volunteer engage an enemy soldier and check that the soldier does not simultaneously launch at a ship.

## QA hosts only

Use a designated test server and god level 50 or higher for GCW Frog controls. Coordinate city changes with other testers.

- **Restuss - Communication Arrays** on Rori shows current owners. Record them. Set North and West Rebel and East and South Imperial. Check banners and defenders, repeat a choice, then check again after four minutes for duplicate spawns. Restore previous ownership. The Frog should give no hack credit.
- **City Invasions** lets you select a city and defenders, build to 100% and begin combat. Check the phase timer and cleanup. Avoid overriding a scheduled event on a shared server.
- **Battlefields** offers solo Massassi Isle QA on foot. Start ungrouped and outside combat. End the session from the Frog and check cleanup. Solo QA gives no match rewards.
