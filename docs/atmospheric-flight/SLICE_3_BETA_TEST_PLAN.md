# Slice 3 community test plan

[Patch notes](SLICE_3_BETA_PATCH_NOTES.md) · [Copy the bug report](SLICE_3_BUG_REPORT.md)

**One test is enough.** Pick S9 for a quick solo flight, S6 for an active invasion or P1 if you have an opposing player. Report a pass, failure or blocked test with its ID, build, planet, coordinates and time zone. Use [one report per issue](SLICE_3_BUG_REPORT.md).

## Before takeoff

1. Install the matching release executable, command table and strings. Use a fighter with working manual guns, ordinary shields and countermeasures. Crew tests require a server with atmospheric ships with interiors enabled. Disable god mode and QA invulnerability. Save your starting GCW points and kill count for credit checks.
2. Confirm your server is using the [community defaults](SLICE_3_BETA_PATCH_NOTES.md#server-defaults). Atmospheric flight and PvP are enabled, all three damage multipliers are 1× and ordinary faction soldiers are disabled. Report custom settings separately. Kuat’s accelerated 25× PvE test results cannot establish release balance.
3. For invasion combat and low flight in active Restuss, go Special Forces on the ground. Outside restricted airspace, use `/spacePvpImperial` or `/spacePvpRebel` for the same side. Wait for confirmation and check `/spaceFaction`. Coordinate player attacks with a willing opponent.
4. For S3–S5 use an active invasion or Restuss soldier. For S10 follow the separate setup below. If an event is inactive, record that and choose another test. Do not change a public event for a test.

## Release smoke test

| ID | Action | Pass condition |
| --- | --- | --- |
| R1 | Launch a fighter from an unrestricted site, land, store and relaunch. Enter space and return. | No server setting change is required. The atmospheric aiming circle appears only in atmosphere. Ground and space transitions leave one controllable ship. |
| R2 | Approach an ordinary opposing trooper away from events with the stock NPC table. Try selecting and firing from the ship. Repeat near a recruiter. | Neither becomes a ship combat target or launches an atmospheric missile. Confirm S9 still works. |
| R3 | Try a registration that conflicts with your ground faction. Then request a valid registration and immediately use `/spacePvpNeutral`. Wait 45 seconds. | The wrong faction is rejected. The cancelled request never completes. Ground allegiance is unchanged. Navy pilots return to Combatant and privateers to neutral. A passenger cannot change the ship’s status. |
| R4 | With stock equipment, record one outgoing hit and one incoming bolt or missile, including shield and target health changes. | Damage agrees with the combat messages after defenses. Report ship components, speed and target type. For server hosts, verify all three damage factors are 1 before comparing results. |

## Solo checks

| ID | Try this | Expected result |
| --- | --- | --- |
| S1 | Fly toward active Restuss as a Combatant. Try a low pass, then climb. | Within 700 m, expect a warning and correction below 550 m above terrain or one ship diameter, whichever is greater. High flight works. |
| S2 | Outside Restuss, go ground Special Forces and register your ship for the same side. Wait for registration to finish. Enter low and try changing allegiance inside the inner 400 m region. | Low flight works. Allegiance stays unchanged inside. Outside, check stand-down and re-registration. |
| S3 | Find a living opposing patrol. Use T, Tab, Y and X. Turn away and back. Kill the selected soldier and cycle again. | The bracket, pointer and status agree. A dead contact clears. If there are no enemies, record what is visible before reporting empty selection. |
| S4 | Shoot the same target at rest, at exactly 7 m/s and above 7 m/s. Use an eligible hostile soldier and compare GCW before and after a solo kill. | Selection works at all three speeds. Only the pass above 7 m/s can deal damage. One eligible kill pays once even if two chat tabs report it. |
| S5 | Approach hostile infantry within 200 m. Break a lock with countermeasures. On another pass, fly out of range during the warning. | Audible warning and time to react. No hit from a broken lock. Several soldiers should not start simultaneous locks on one ship. Record turret fire separately. |
| S6 | Join combat in Bestine, Dearic or Keren. Try soldiers, walkers, turrets, barricades, towers and vehicle points. Test both attacking and defending sides if possible. | Hostile targets take damage and report hits. Friendly or inactive targets stay protected. A destroyed vehicle point stops producing vehicles. Report any missing objective or quest credit separately. |
| S7 | Approach a battlefield from outside, then try launching while enrolled on foot. | A low pass is corrected to clear the 500 m floor. No participant attack or launch from inside. Confirm normal operation after leaving. |
| S8 | Repeat a low pass over Restuss twice. Then use target keys and fire. | Record pause time, duration, drive type and whether the whole screen freezes or only NPCs jump. Compare first and repeat passes. Leave diagnostic logging off for the baseline. |
| S9 | Cycle and shoot womp rats on Tatooine, then fly in ordinary space. | An eligible wild rat kill advances unfinished Ship Gun Mastery once, with no loot. Space targeting and gun damage work without the atmospheric circle. |

## S10 | Optional NPC targets

**Opt-in server only.** Ask the host whether the [QA table and waypoints](SLICE_3_NPC_TARGETS.md#first-flight-on-kuat) apply. If ordinary targets are disabled, run R2 instead. On a privateer after stand-down, use `/spaceImperialHelper` or `/spaceRebelHelper` to match your ground faction. Allow 30 seconds and confirm Combatant status with `/spaceFaction`.

1. Start with a Combatant pilot and a matching Combatant ship. Leave space PvP off. On Tatooine, fly an Imperial ship near -72, -5577 or a Rebel ship near 970, 2513. Confirm at least two eligible enemies are alive and in view before firing. At the first site look for a Rebel trooper and crackdown recruits.
2. Clear your target between key tests. Try T and Y repeatedly, then Tab and X with a soldier under the reticle. Record which targets each key selects and whether the HUD follows. Check that friendlies, recruiters and dead soldiers are skipped. One surviving enemy can make cycling appear stuck.
3. Check the missile warning and countermeasures within 200 m. Make a moving gun pass, kill one enemy, then select a surviving enemy. If the ordinary Rebel trooper is dead, its spawner uses a 3-4 minute delay. Other variants may have different timers.
4. Land and check the corpse. The QA table allows normal loot rolls for Rebel targets and suppresses loot for Imperial targets killed by ships. An empty corpse alone cannot prove loot suppression. Compare a ground kill of the same type. Report the variant, key, surviving enemies, last shooter and corpse access.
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

**P3 · Base defenses.** With opposing Special Forces players, repeat the [Slice 2 turret test](SLICE_2_GCW_TEST_PLAN.md). Check turret return fire, incoming warning, damage and destruction. Verify minefields remain protected from aircraft. Repeat as a Combatant and confirm the base cannot be attacked from the ship.

## QA hosts only

Check `serverdata/misc/override.cfg` against the [release defaults](SLICE_3_BETA_PATCH_NOTES.md#server-defaults). Confirm the deployed NPC table uses the two disabled sample rows before R2. For S10 only, use an isolated test instance with the opt-in table. Restore the community table and repeat R2 afterward. Keep the community build at 1×.

**Regression check for Java access errors.** For S10, match the same NPC ID in `GCW_OVERRIDE_REGISTER`, `GCW_SOLDIER_LAUNCH` and `GCW_PATROL_HIT`. Confirm a health change and check `GCW_OVERRIDE_KILL` on death. If contact logs show hits without damage, capture the first underlying exception from `OnShipWasHit` or `atmosphericBaseTurretPulse`.

Use a designated test server and god level 50 or higher for GCW Frog controls. Coordinate city changes with other testers.

- **Restuss - Communication Arrays** on Rori shows current owners. Record them. Set North and West Rebel and East and South Imperial. Check banners and defenders, repeat a choice, then check again after four minutes for duplicate spawns. Restore previous ownership. The Frog should give no hack credit.
- **City Invasions** lets you select a city and defenders, build to 100% and begin combat. Check the phase timer and cleanup. Avoid overriding a scheduled event on a shared server.
- **Battlefields** offers solo Massassi Isle QA on foot. Start ungrouped and outside combat. End the session from the Frog and check cleanup. Solo QA gives no match rewards.
