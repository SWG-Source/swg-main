# Atmospheric Flight Community Test Plan

For Slice 3, see the [patch notes](SLICE_3_BETA_PATCH_NOTES.md), [solo and multiplayer checks](SLICE_3_BETA_TEST_PLAN.md) and [bug report template](SLICE_3_BUG_REPORT.md).

For player faction bases, see the [Slice 2 beta patch notes](SLICE_2_BETA_PATCH_NOTES.md) and [community test plan](SLICE_2_GCW_TEST_PLAN.md). Pick one check and share partial results.

For the merged-`master` Slice 1 beta, use the [current beta test plan](SLICE_1_BETA_TEST_PLAN.md) and [patch notes](SLICE_1_BETA_PATCH_NOTES.md). This page records the earlier feature-branch candidate and its test history.

## Candidate

- Client source: `client-tools` `feature/atmospheric-flight-corellia` at `5a9e00052`; manual Release/Win32 compilation is pending. It adds hostile-consenting ground-player acquisition and correct ground-player bracket/status presentation without treating a character as a ship.
- Published candidate: client-assets `00a9f5b2` retains the last validated 29,037,568-byte executable and publishes the generated 10,126-byte ground command IFF, SHA-256 `FE5488BE3A12CAC674137E079CE0CE41EDE3AAB656D7FEE80E970E3C66954615`. Replace the executable after the `5a9e00052` build passes.
- Server: `swg-swg:atmo-ground-missile-enabled-f506-3cbf-c1f7` (`sha256:5e537403a292...5124f`), built from source `26c3bb46`, DSRC `928aee87a`, configs `6f5e8514`, and serverdata `c1f7074e5`. The compose tag is retained for deployment compatibility; image labels are authoritative. PvP, POB, and atmospheric-space-bomb settings are explicitly enabled only for Kuat testing; collision self-damage remains disabled. The temporary NPC-gunnery override is absent.
- A feature-branch community beta may be distributed after the beta-entry gate below passes. Mandatory community coverage remains required before final merge or production release.
- Restuss, advanced PvP regions, battlefields, and faction-base combat are unsupported in this beta. A live-style ground-to-air launcher candidate is included for focused testing, but its success does not validate those regional systems.

## Completed Local Validation

- Fighter and POB launch, flight, navigation, collision, landing, storage, relaunch, disconnect recovery, and one-way atmosphere-to-space transition pass.
- Passenger boarding, station changes, gunner observation, both Corellia authority crossings, escape-pod ejection, and POB landing pass.
- Fighter, POB pilot, and POB gunner firing paths were validated with a temporary ground-NPC override. That override and its configuration setting are now removed from both client and server.
- Atmospheric Mk I/Mk II space bombs launch, consume ammunition, use the stock zero-energy-per-shot launcher data, and display terrain-impact effects. They do not damage ground NPCs or any other object in this candidate.
- Ordinary guided missiles still acquire and damage NPC ships in space. Normal-space targeting, component selection, weapon damage, destruction, and cleanup pass.
- Consensual fighter combat applies stock shield, armor, component, and chassis damage and produces one destruction. The destroyed occupied fighter successfully transferred from Corellia to the separate `space_corellia` server process, completed the stock nearest-station tow and full PvP repair, and remained usable afterward.

## Beta Entry Gate

1. Build `client-tools` commit `5a9e00052` in Release/Win32 and record the executable size and SHA-256 hash. **Pending manual build.**
2. Publish the byte-identical executable to the atmospheric `client-assets` feature branch, then install it with the generated command IFF from `00a9f5b2` and confirm launch and landing once. Command-IFF publication passed; executable publication and gameplay smoke testing are pending.
3. Confirm the retired atmospheric NPC-gunnery configuration key and QA override are absent and all production-facing atmospheric feature defaults remain fail-closed.
4. Publish the exact source, DSRC, serverdata, client-tools, client-assets, and documentation revisions with this test plan. Keep all changes on feature branches during beta.
5. Pass the focused ground-to-air launcher checks below before opening the wider community beta.

## Mandatory Coverage

### ARC-170 and Additional Fighters

1. Confirm the ARC-170 pilot-controlled gun acquires and damages eligible ship targets.
2. Confirm its passenger stations, if present, retain normal targeting and firing behavior.
3. Repeat targeting and firing with at least one additional fighter chassis.

### Ground Players and PvP Safety

1. Attempt to acquire a nearby neutral or non-consenting player from a fighter pilot, POB pilot, and POB gunner station. The player must never become an attackable target without stock consent.
2. Establish duel or ordinary factional consent outside Restuss, advanced PvP regions, and battlefields. Confirm an eligible hostile ground player inside 500 meters can be acquired by closest/next/previous enemy and variable-reticle ship targeting, receives a red character bracket and ordinary creature status, and never displays ship shields, armor, components, or chassis.
3. Fire pilot and manually operated gunner weapons. Confirm ship-weapon minimum/maximum damage, general efficiency, armor efficiency, and the stock PvP reduction apply to the character; ground armor, buffs, and abilities do not mitigate this live-style path. Auto turrets and missiles remain out of scope.
4. Remove consent, group the characters, cross 500 meters, enter a battlefield, incapacitate the target, and place a friendly/neutral character nearby in separate trials. Acquisition or damage must fail closed in every case.
5. Confirm pets, empty mounts, vehicles, structures, civic objects, installations, and player buildings remain excluded. Repeat with the hostile player mounted: the rider may be damaged, but the mount itself must remain immune.

### Fighter PvP and Destruction

The basic consensual destruction, cross-scene transfer, station tow, PvP auto-repair, and ship-reuse path has passed locally. Community testing must broaden its timing, authority, and policy coverage:

1. Before consent, fire guns and a guided missile directly at the opposing fighter. Neither may apply damage.
2. Establish a reciprocal ship duel and verify guns consume shields, armor, components, and chassis through the stock combat path. End the duel and confirm further hits apply no damage.
3. On the two-GameServer Corellia configuration, establish valid PvP away from the Coronet-Tyrena boundary and verify targeting and damage before crossing.
4. Cross the boundary and verify uninterrupted control, target presentation, and combat after the destination GameServer assumes authority. Destroy the transferred fighter close to the boundary.
5. Confirm exactly one destruction notification, one transfer from the destination ground authority to `space_corellia`, one nearest-station tow, one stock PvP repair, and a usable ship afterward. A stranded or invisible pilot, duplicate or stale planetary ship, crash-site fallback, disconnect, repeated recovery, or server restart fails the test.
6. Repeat the authority-destruction test in the opposite crossing direction and once after the defending pilot reconnects.
7. Repeat the lethal test with a POB containing a pilot, gunner, and standing passenger. Every occupant must transfer and recover once at the nearest space station; report this community-only destructive test separately from fighter results.

### Shoulder-Fired Ground-to-Air Launcher

1. Use the character-builder frog's heavy-weapon menu to issue a `Shoulder-Fired Missile Launcher (Atmospheric)`. Use the crafting QA path to make ordinary crafted space missile packs. The frog remains the QA path. After deploying the recruiter reward table, also verify acquisition from Rebel/Imperial recruiters at Private (rank 1) or higher for a 165,000-credit base price with normal recruiter modifiers, including denied rank-zero/opposing-faction purchases, insufficient funds, full inventory, and an empty, loadable launcher. No tokens or Aurilia sale apply.
2. With the launcher empty, use its radial and select one crafted missile pack. Confirm the pack is consumed, its count becomes launcher ammunition, and its damage/refire attributes appear on the launcher. Repeat with at least two missile-pack types. A space-bomb pack must require a mastered Commando; ordinary packs have no profession requirement.
3. Launch a consenting hostile fighter. From the ground, run `/ui action targetClosestEnemyShip`, `/ui action targetNextEnemyShip`, and `/ui action targetPreviousEnemyShip`. Confirm the commands select only attackable atmospheric player ships, order them by distance, and never acquire a ground player, creature, structure, landed/packed ship, NPC ship, or non-consenting player ship.
4. Fire through the launcher radial, from a toolbar slot, and with `/fireAtmosphericMissile`. The command must use only the tagged launcher equipped in `hold_r` and must share the radial's target, warmup, cooldown, ammunition, and impact validation. Confirm the shared 2.5-second warmup, ammunition consumption, visible launch/impact effects, pack-derived refire time, permanent Weapon Overload 2.5 damage multiplier, and stock shield/armor/component/chassis damage path.
5. Move the target during warmup, behind solid cover, and across the 500-meter boundary. Invalid shots must cancel without consuming ammunition. Repeat at 499 and 501 meters and with PvP consent removed.
6. Load three launchers. Confirm each launcher has an independent cooldown but no more than two launchers may cool down concurrently. A third firing attempt must be rejected until one cooldown expires.
7. Confirm ordinary use of the tagged launcher cannot damage a womp rat, another ground NPC, a player, a pet, a mount, a civic object, an installation, or a player structure. Repeat the womp-rat Chronicle checks below after the launcher test.
8. Repeat against a POB with pilot, gunner, and standing passenger, then against a fighter across both Corellia authority directions. Target selection, damage, destruction, one recovery transfer, crew recovery, ammunition, and cooldown state must remain correct.
9. Repeat once after both characters relog and once after the fighter crosses a Corellia GameServer boundary. The ship must restore its declared PvP state without requiring another faction command. Record the exact rejection message for any failed selection or shot.
10. Negative policy checks are mandatory: group the shooter with the pilot, use the same faction, set either pilot covert, and remove the ship's declared space-faction state in separate trials. Each state must block acquisition or firing without ammunition loss; ungrouping and restoring opposing Special Forces state must make the ship attackable again.

### Fixed Rat Target Practice and Collection Regression

Use client-tools `9eb4ba559` or newer and DSRC `6d0dd86d4` or newer. See [implementation and remaining gates](RAT_TARGET_PRACTICE.md).

1. Kill a rat on foot and verify normal loot, harvesting and existing ground objectives.
2. From a fighter pilot, POB pilot and POB gunner, acquire eligible rats through reticle, closest-target and next/previous cycling; verify creature brackets and health presentation.
3. Fire while stationary, at 7 m/s, and above 7 m/s. Only the moving-above-threshold shots should damage rats; slow-shot reminders must be throttled.
4. Kill with ship guns. Only the firing player gains Ship Gun Mastery credit, once per kill; no loot or harvesting is available. Check all five milestones, titles, reconnect persistence and server-first handling.
5. Nonlethally shoot a rat, then kill it on foot: ordinary loot must remain available. Verify pets, Storyteller rats, unrelated NPCs, indoor targets and targets behind ground obstructions remain protected.
6. Regress normal space targeting/combat and existing ship/player PvP. Repeat relevant tests across a GameServer boundary.
7. Get Rebel GCW Tokens and Imperial GCW Tokens from the frog and confirm the correct item names/counts (1,000 each); existing Station Battle and heroic-token choices remain separate.

### Mixed-Faction POB Crews

1. Record the pilot and passenger characters' ground faction, pilot track, and PvP status, then accept an atmospheric POB group launch with opposing or neutral factions represented.
2. Confirm boarding, pilot/gunner/interior station use, both Corellia authority crossings, `ENTER SPACE`, ordinary return, landing, and disembarkation without altering either character's personal faction.
3. Confirm the ship retains one combat identity established by the launch pilot or an explicit ship override. Changing stations must not silently rewrite that identity, and a non-pilot faction command must be rejected.
4. Confirm ship attacks are authorized as attacks by the ship. GCW rewards must be granted only to individually eligible same-side crew members; an opposing-faction crew member must not receive credit for defeating their own faction.
5. Outside restricted regions, mixed faction alone must not reject a consensual group launch or ordinary landing.

### Unsupported PvP Regions

1. Do not use this beta to validate or operate atmospheric combat in Restuss, advanced PvP regions, battlefields, or faction-restricted landing areas.
2. The current landing path does not validate every occupant against regional faction and PvP requirements, and atmospheric ships have not been proven to inherit a contained pilot's special-region PvP state.
3. If a ship enters one of these areas during beta, report the planet, coordinates, crew factions/statuses, region messages, targetability, and landing result. Do not treat any observed combat result as supported behavior.
4. Final support requires positive region/controller identification, ship combat-state synchronization, fail-closed mixed-crew launch and landing rules, GCW reward validation, and live-style ground-to-air counterplay.

### Atmospheric Player Ships

1. Launch a fighter and POB on separate accounts; acquire each ship from fighter, POB pilot, and POB gunner views.
2. Confirm stock ship bracket, predicted lead, range, shields, armor, systems, chassis, and component targeting.
3. Switch repeatedly among the fighter, POB, and ordinary space targets; no presentation may remain stale.
4. Land and relaunch both ships, reacquire them, and repeat across a GameServer boundary.

### Normal Space Regression

1. With two space clients, confirm ordinary player-ship acquisition and PvP restrictions.
2. Switch between player ships, NPC ships, and components; confirm that the locally passed stock ship MFD, lead, damage, destruction, and cleanup behavior remains intact.

### Atmospheric Space-Bomb Edge Coverage

1. Repeat the locally passed shot against rising terrain and with a building closer than the sampled terrain. Record whether the visual path intersects the building; this first server slice resolves authoritative terrain only.
2. Confirm rejected and out-of-range shots consume neither ammunition nor energy.
3. Confirm bombs cannot damage creatures, players, atmospheric ships, civic objects, installations, faction bases, or player structures in this candidate.
4. Confirm ordinary guided missiles cannot acquire or damage ground NPCs and still work against ships after entering space.

## Production-Default Verification

Before distributing a beta server profile, verify that `atmosphericFlightPvpEnabled`, `atmosphericFlightSpaceBombsEnabled`, `atmosphericFlightCollisionDamageEnabled`, and `atmosphericFlightPobEnabled` are all `false` unless that beta explicitly includes the corresponding feature. Also verify that the retired NPC-gunnery configuration key is absent. A QA image may override individual settings, but its override file must not be distributed as the production profile.

## Reporting

Report the character, account count, ship/chassis, station, planet or space zone, PvP state, targeting action, expected result, observed result, and screenshots or logs for every failure. For authority tests also record the crossing direction, approximate boundary location, timestamps, and relevant source GameServer, destination GameServer, and space-server logs. A crash, disconnect, player-damage bypass, stale cross-type target panel, duplicate recovery, or unusable ship blocks final release.

## Deferred Features

The shoulder-fired launcher candidate restores the live mechanical core, but its production acquisition path and localized presentation remain deferred until the focused beta checks pass. Restuss atmospheric combat still requires positive region/controller restoration, mixed-crew eligibility rules, GCW credit validation, and launcher validation inside that region.

Atmospheric bomb damage, attackable anti-air turrets, faction-base damage, battlefield rules, GCW airspace combat/scoring, and optional ship-gun splash damage remain separate work. General ground-NPC hunting is not part of the candidate.
