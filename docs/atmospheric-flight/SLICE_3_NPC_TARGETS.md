# Atmospheric NPC targeting for server owners

Use this server-only table to let eligible Rebel and Imperial NPCs fight atmospheric ships. The shipped rows are disabled. Use the updated Slice 3 client for Combatant targeting. No client configuration change is required.

## Configure the table

Edit `dsrc/sku.0/sys.server/compiled/game/datatables/space/atmospheric_npc_targets.tab`. Keep both header rows. Use tabs between columns. Build the server datatables and scripts with the usual server build, then restart the game server. The server caches the rules and checks NPCs as they enter the world. Test a fresh spawn after changing a rule.

The [full Kuat QA table](../../tools/linux/qa/atmospheric_npc_targets.tab) contains 82 exact IDs. To reproduce Kuat, replace the entire table with that file before building. The excerpt below shows the two original rows and two crackdown examples. Avoid duplicate IDs.

```text
npc_id	can_attack	can_drop_loot	response	min_pvp_status
s	s	s	s	s
stormtrooper	1	0	launcher	combatant
rebel_trooper	1	1	launcher	combatant
crackdown_rebel_guardsman_hard	1	1	launcher	special_forces
crackdown_rebel_recruit	1	1	launcher	combatant
```

| Column | Accepted values |
| --- | --- |
| `npc_id` | Exact lowercase `creatureName` from `datatables/mob/creatures.tab`, or `social:imperial` or `social:rebel` for matching members of that social group with the soldier AI script. Display names and template paths do not select an NPC. |
| `can_attack` | `1` enables eligible aerial combat. `0` denies the override. |
| `can_drop_loot` | `1` keeps normal corpse loot rolls and winner permissions. `0` suppresses loot and harvesting on a ship kill. |
| `response` | `launcher` uses the existing infantry missile attack with no new inventory item. |
| `min_pvp_status` | `combatant` allows Combatant and Special Forces. `special_forces` requires Special Forces. Missing columns, blank entries and unknown values require Special Forces. |

An exact row takes precedence over the group, including an exact denial. The two disabled example rows therefore remain excluded when a group is enabled. Duplicate keys, invalid flags, loot without attack permission and unknown responses grant no access for that key. Prefer individual definitions until variants have been tested.

## Eligibility and loot

- Ship, pilot and manual gunner must meet the row minimum, share a faction and oppose the target. Neutral and On Leave cannot engage. A faction pilot can use a matching Combatant ship without declaring space PvP. Ground attack permissions still apply.
- The minimum applies to fire in both directions. During construction and combat, the existing invasion announcement radii around Bestine (450 m), Dearic (650 m) and Keren (700 m) keep the Special Forces requirement if the ship or target is inside. Altitude does not change the boundary. Restuss, battlefield restrictions, base defenses and invasion objectives keep their own rules. Normal range, line of sight, speed, battlefield and faction rules apply.
- Eligible outdoor humanoid NPCs need a ranged weapon. They use the shared infantry missile cooldown, warning and countermeasures. A ground fight takes priority over a ship launch.
- This table does not add attacks against players, vehicles, pets, bosses, unarmed civilians or creatures such as Krayt dragons. Womp rats retain their hardcoded collection and no-loot behavior. Invasions and Restuss retain their own registration rules. Keep custom quest NPCs explicitly excluded if they reuse ordinary soldier definitions.
- The killing blow determines whether the ship loot policy applies. A ship hit followed by a ground kill keeps normal ground loot. Loot permission does not guarantee an item or transfer it into a cockpit. Land and inspect the corpse with the eligible character. A distant winning pilot or gunner retains loot eligibility without receiving extra ground weapon XP.

## First flight on Kuat

Check ship allegiance with `/spaceFaction`. Navy pilots retain their Navy as Combatants after `/spacePvpNeutral`. Privateers, including CorSec pilots, return to neutral even when they are ground Combatants. From the pilot seat in unrestricted airspace, use `/spaceImperialHelper` or `/spaceRebelHelper` to match your ground faction. Wait 30 seconds and verify Combatant registration with `/spaceFaction` before testing. These helper commands leave space PvP off.

Kuat sets 80 rows to Combatant. The two Special Forces controls are `crackdown_rebel_guardsman_hard` and `crackdown_command_security_guard_hard`. Kuat enables 36 Rebel and 44 Imperial crackdown variants, including normal and hard variants. The table excludes androids, walkers and all 16 crackdown variants with recruiter scripts. A creature that owns itself can qualify. A separate owner or master disqualifies it. Eligibility is checked at spawn and again during combat.

These Tatooine waypoints identify spawners. Check the living NPCs present before firing. An Imperial pilot near the first waypoint can encounter both the ordinary trooper and crackdown Rebel recruits. The ordinary trooper has a 180-240 second respawn delay. See [S10](SLICE_3_BETA_TEST_PLAN.md#s10--optional-npc-targets) for the multi-target test.

| Pilot | Waypoint | Expected ship kill |
| --- | --- | --- |
| Imperial | `/waypoint -72 -5577` | Rebel trooper. Normal loot roll allowed. |
| Rebel | `/waypoint 970 2513` | Stormtrooper. No corpse loot. |

Fly within 200 m and check the faction soldier missile warning. Try a countermeasure. Verify that the NPC cannot fire at a ship while fighting on the ground. Compare a ship kill against a ground kill of the same definition. Repeat with a manual gunner and a hit beyond 190 m. Check protected targets, then repeat rat and event checks.

With `atmosphericBaseTurretReturnFireDiagnostics=true`, match `GCW_OVERRIDE_REGISTER` to `GCW_OVERRIDE_KILL` by NPC ID. Record the shooter and `allowLoot` value, plus actual corpse access. A single empty corpse cannot disprove an allowed loot roll. Use the [bug report template](SLICE_3_BUG_REPORT.md).
