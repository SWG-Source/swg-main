# Atmospheric Flight Community Test Plan

## Candidate

- Client source: `client-tools` `feature/atmospheric-flight-corellia` at `5bf3ec2b1`; manual Release/Win32 rebuild is pending.
- Published candidate: client-assets `83958340` still contains the preceding executable and must not be treated as the NPC-override-removal candidate until the rebuilt executable is published.
- Server: `swg-swg:atmo-recovery-enabled-f506-5862-c1f7`, with PvP, POB, and atmospheric-space-bomb settings explicitly enabled only for the test server; collision self-damage remains disabled. The temporary NPC-gunnery override is absent.
- A feature-branch community beta may be distributed after the beta-entry gate below passes. Mandatory community coverage remains required before final merge or production release.
- Restuss, advanced PvP regions, battlefields, faction-base combat, and ground-to-air defense are unsupported in this beta. Do not interpret ordinary duel/faction PvP results as validation of those systems.

## Completed Local Validation

- Fighter and POB launch, flight, navigation, collision, landing, storage, relaunch, disconnect recovery, and one-way atmosphere-to-space transition pass.
- Passenger boarding, station changes, gunner observation, both Corellia authority crossings, escape-pod ejection, and POB landing pass.
- Fighter, POB pilot, and POB gunner firing paths were validated with a temporary ground-NPC override. That override and its configuration setting are now removed from both client and server.
- Atmospheric Mk I/Mk II space bombs launch, consume ammunition, use the stock zero-energy-per-shot launcher data, and display terrain-impact effects. They do not damage ground NPCs or any other object in this candidate.
- Ordinary guided missiles still acquire and damage NPC ships in space. Normal-space targeting, component selection, weapon damage, destruction, and cleanup pass.
- Consensual fighter combat applies stock shield, armor, component, and chassis damage and produces one destruction. The destroyed occupied fighter successfully transferred from Corellia to the separate `space_corellia` server process, completed the stock nearest-station tow and full PvP repair, and remained usable afterward.

## Beta Entry Gate

1. Build `client-tools` commit `5bf3ec2b1` in Release/Win32 and record the executable size and SHA-256 hash.
2. Install the byte-identical executable in the test client, confirm launch and landing once, then publish it to the atmospheric `client-assets` feature branch. Do not publish the older `E28BEFB6...8AF` executable as the override-removal candidate.
3. Confirm the retired atmospheric NPC-gunnery configuration key and QA override are absent and all production-facing atmospheric feature defaults remain fail-closed.
4. Publish the exact source, DSRC, serverdata, client-tools, client-assets, and documentation revisions with this test plan. Keep all changes on feature branches during beta.

## Mandatory Coverage

### ARC-170 and Additional Fighters

1. Confirm the ARC-170 pilot-controlled gun acquires and damages eligible ship targets.
2. Confirm its passenger stations, if present, retain normal targeting and firing behavior.
3. Repeat targeting and firing with at least one additional fighter chassis.

### Ground Players and PvP Safety

1. Attempt to acquire a nearby neutral or non-consenting player from a fighter pilot, POB pilot, and POB gunner station. The player must never become an attackable ship target without stock consent.
2. Fire directly at and near that player. No damage may apply without stock PvP authorization.
3. Repeat with duel and ordinary factional states outside Restuss, advanced PvP regions, and battlefields. Only ordinary SWG PvP rules may authorize player damage.
4. Confirm pets, mounts, structures, civic objects, installations, and player buildings remain excluded.

### Fighter PvP and Destruction

The basic consensual destruction, cross-scene transfer, station tow, PvP auto-repair, and ship-reuse path has passed locally. Community testing must broaden its timing, authority, and policy coverage:

1. Before consent, fire guns and a guided missile directly at the opposing fighter. Neither may apply damage.
2. Establish a reciprocal ship duel and verify guns consume shields, armor, components, and chassis through the stock combat path. End the duel and confirm further hits apply no damage.
3. On the two-GameServer Corellia configuration, establish valid PvP away from the Coronet-Tyrena boundary and verify targeting and damage before crossing.
4. Cross the boundary and verify uninterrupted control, target presentation, and combat after the destination GameServer assumes authority. Destroy the transferred fighter close to the boundary.
5. Confirm exactly one destruction notification, one transfer from the destination ground authority to `space_corellia`, one nearest-station tow, one stock PvP repair, and a usable ship afterward. A stranded or invisible pilot, duplicate or stale planetary ship, crash-site fallback, disconnect, repeated recovery, or server restart fails the test.
6. Repeat the authority-destruction test in the opposite crossing direction and once after the defending pilot reconnects.
7. Repeat the lethal test with a POB containing a pilot, gunner, and standing passenger. Every occupant must transfer and recover once at the nearest space station; report this community-only destructive test separately from fighter results.

### Post-PvP Ground Creature and Collection Regression

Run this phase only after the focused fighter PvP and destruction checks pass and after the NPC-override-removal client executable is rebuilt and published.

1. Activate the existing Chronicle objective `Kill any Womp Rats`, kill a womp rat on foot, and confirm normal targeting, combat, corpse handling, loot, and objective progress.
2. Place an ordinary targetable womp rat near an atmospheric fighter and POB. From the fighter pilot, POB pilot, and POB gunner positions, try X, Tab, next/previous enemy ship, and direct gunfire.
3. Confirm the creature is never acquired as a ship target, receives no ship-gun damage, and cannot advance the Chronicle objective through atmospheric ship combat.
4. Land, kill another womp rat on foot, and confirm the Chronicle objective continues to advance normally.
5. If `A Womp Rat Tusk` drops, consume it and confirm it updates the `Tusken Valuables` collection. Treat this rare-drop check as supplemental rather than an atmospheric-flight release blocker.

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

The next required combat implementation after beta packaging is the live shoulder-fired ground-to-air missile launcher. Restore its crafted missile packs, approximately 500-meter ground/air PvP range, atmospheric-ship acquisition, independent launcher cooldown, ammunition use, armor mitigation, line-of-sight/range rejection, and stock PvP authorization. It must never attack ground players, ordinary NPCs, structures, or non-consenting ships. Test fighter and POB targets, mixed crews, misses, authority crossings, destruction recovery, and regional eligibility before enabling Restuss atmospheric combat.

Atmospheric bomb damage, attackable anti-air turrets, faction-base damage, battlefield rules, GCW airspace combat/scoring, and optional ship-gun splash damage remain separate work. General ground-NPC hunting is not part of the candidate.
