# Slice 3 release handoff | December 18, 2026

**Local PR preparation complete.** The solo gameplay pass is complete. Kuat is running the feature build with the existing Oracle database. No merge or master build has been verified. After the release smoke test, move directly to the separate Java access errors that break gameplay.

## What worked on Kuat

- **Bestine.** Tested invasion combat from both sides, including attacks on troops, walkers and objectives. Destroying vehicle points stopped reinforcements. Observed cleanup. Community testers still need to compare quest credit, rewards and balance with ordinary equipment.
- **Massassi Isle.** Verified solo enrollment, launch blocking, low fly-in correction and cleanup. Multiplayer and cross-boundary damage checks remain open.
- **Restuss.** Verified low-flight restrictions, target selection, soldier GCW credit and protection for the Emperor's Hand. Opposing-player kill credit needs two players.
- **Open-world Combatants.** On Tatooine near `/waypoint -72 -5577`, an Imperial Combatant pilot with an Imperial Combatant ship killed a crackdown Rebel recruit and an ordinary Rebel trooper. The trooper acquired a lock and launched a missile. Both targets reached zero health and logged `allowLoot=true`. This confirms loot permission only. Corpse contents, winner access and missile damage remain unverified.

## Reproduce the last pass

Use `SwgClient_KeysQA_r.exe` with the Kuat QA image `swg-swg:slice3-pveaccess-12c78fa9f`. Kuat uses [82 explicit QA rows](../../tools/linux/qa/atmospheric_npc_targets.tab), 80 Combatant and two Special Forces-only, with 25x outgoing damage against selected PvE targets. The community defaults are disabled sample rows and 1x damage. Keep QA settings out of the release defaults.

1. Set ground status to Imperial Combatant. Check `/spaceFaction`. After `/spacePvpNeutral`, a privateer needs `/spaceImperialHelper` and a 30-second wait. Use `/spaceRebelHelper` for the opposite faction. Verify the ship allegiance before firing.
2. With multiple living enemies, test T, Y, X and Tab before shooting. Fly within 200 m for retaliation. Move faster than 7 m/s to deal gun damage. Check selection again after a kill. The ordinary trooper spawner takes 180–240 seconds.
3. Follow [S10 and S11](SLICE_3_BETA_TEST_PLAN.md) for both factions, protected areas, loot and Deep Space. Deep Space rejects stand-down and forces zone PvP in the deployed code and table. A live two-pilot test remains pending.

## Release checklist

Use `feature/atmospheric-flight-slice-3` against `master` in each repository. Keep the server, shared command table and client together for deployment. Review the component PRs before the parent build. The standard Docker build follows the master branch settings in `build.properties`. Check the resulting `BUILD-REVISIONS.txt` after merging.

| Repository | Suggested PR title | Review focus |
| --- | --- | --- |
| src | Enforce battlefield and Restuss flight boundaries | Verify terrain clearance, patrol movement, cover and invasion objective collision handling at `9e5c6b1e`. |
| dsrc | Add atmospheric GCW combat and optional NPC retaliation | Check target ownership, allegiance, GCW credit, event cleanup and public cross-script access at `12c78fa9f`. Include the shared command and server-only NPC tables. |
| serverdata | Ship atmospheric combat tuning at standard damage | Verify `d2a6a61d9` keeps flight enabled, the minimum speed at 7 m/s and all three damage factors at 1. No QA diagnostics or event overrides are needed. |
| client-tools | Align ground target selection and HUD with server eligibility | Review ship-relative radar, patrol movement, Combatant selection and clearing dead contacts at `7755d3ca0`. |
| client-assets | Package the Slice 3 client, combat messages and ship commands | `ceca0ea5` includes the regular executable from client-tools `7755d3ca0`. Confirm the shared command table and incoming and outgoing combat colors. |
| swg-main | Publish the Slice 3 beta notes, tests and server guidance | Link the [patch notes](SLICE_3_BETA_PATCH_NOTES.md), [test plan](SLICE_3_BETA_TEST_PLAN.md) and [bug report](SLICE_3_BUG_REPORT.md). Keep the QA table under test tooling. |

- [x] Verify release defaults and disabled ordinary NPC samples. Recheck the 189 automated checks in an isolated container with the community configuration and table.
- [x] Match the client-assets executable to the tested Release binary. Its SHA-256 before the master rebuild is `de840bb7a2967dc4687b17e9352cfa0924497055c5a439270399f5876a619762`.
- [ ] Refresh remote branches, review diffs, push the feature branches and open linked PRs. Include the scope and remaining tests above.
- [ ] Review CI and merge the component changes. Verify the parent repository references the intended merged revisions. Sync master across repositories.
- [ ] Build the regular `SwgClient_r.exe` from merged source, verify its hash against the packaged copy and check the shared command table. Build the server from merged master. Preserve the database and chat state on Kuat.
- [ ] Smoke-test login, ordinary space combat, atmospheric launch, womp rats, protected encounters and default NPC exclusions. Repeat the Combatant pass with the explicit QA table. Verify server health, client version and logs before distributing the beta.
- [ ] Hand multiplayer PvP, loot, manual gunner, event reward, equipment balance and regression checks to community testers. Record actual results separately from planned checks.

## Next priority | Gameplay-blocking Java access errors

The atmospheric incident is fixed. Other reported gameplay failures still need their own traces and reproduction steps.

- Ordinary creatures initialize their owner to themselves. DSRC `be8f3e18f` permits self-ownership while rejecting another owner or master.
- The Combatant build recorded 21 hit-handler failures and 10 firing-pulse failures. Both reached `atmospheric_base_turret.getTargetFailure` and threw `IllegalAccessError` calling `space_transition.shipCombatantFaction`. Game scripts can use different class loaders even within the same Java package. DSRC `12c78fa9f` made that shared method public.
- The compiled access test failed on the previous image and passed on the replacement. The candidate passed 75 NPC checks, 26 status and boundary checks, 87 tuning checks and the compiled access check. Run from swg-main with Java 11 or later.

```bash
bash tools/linux/test-atmospheric-npc-targets.sh /path/to/dsrc /path/to/data/sku.0/sys.server/compiled/game
bash tools/linux/test-atmospheric-tuning.sh /path/to/dsrc
```

For each remaining gameplay blocker, capture the trigger, caller, first underlying exception, inaccessible member and loader identities. Reproduce the failing action before changing access. Expose only the required shared entry point, add a compiled regression test and repeat the action in game. Keep these fixes separate from the Slice 3 release.

## Later refinements

Track the [full backlog](SLICE_3_PLAN.md) after community feedback. It includes guided ground attacks, optional bombs, separate bomber bonuses against players and non-players, impact radius, independent PvE and PvP countermeasure timers, existing quest credit, the Firespray HUD duplicate, occasional pauses and the equipped launcher blocking NPC conversation.
