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

On a server with the [Kuat test rows](SLICE_3_NPC_TARGETS.md) enabled, fly an Imperial ship near Tatooine -72, -5577 or a Rebel ship near 970, 2513. Check hostile selection, missile warning and countermeasures. Land after a kill and check the corpse. Normal loot rolls are allowed for Rebel troopers and blocked for stormtroopers. Compare the same NPC type on foot. Report the exact variant and who fired the last shot.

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
