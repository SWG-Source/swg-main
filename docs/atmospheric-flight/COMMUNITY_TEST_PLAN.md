# Atmospheric Flight Community Test Plan

## Candidate

- Client source: `client-tools` `feature/atmospheric-flight-corellia` at `5bf3ec2b1`; manual Release/Win32 rebuild is pending.
- Published candidate: client-assets `83958340` still contains the preceding executable and must not be treated as the NPC-override-removal candidate until the rebuilt executable is published.
- Server: `swg-swg:atmo-recovery-enabled-f506-5862-c1f7`, with PvP, POB, and atmospheric-space-bomb settings explicitly enabled only for the test server; collision self-damage remains disabled. The temporary NPC-gunnery override is absent.
- Distribution remains on feature branches until every mandatory safety test passes.

## Completed Local Validation

- Fighter and POB launch, flight, navigation, collision, landing, storage, relaunch, disconnect recovery, and one-way atmosphere-to-space transition pass.
- Passenger boarding, station changes, gunner observation, both Corellia authority crossings, escape-pod ejection, and POB landing pass.
- Fighter, POB pilot, and POB gunner firing paths were validated with a temporary ground-NPC override. That override and its configuration setting are now removed from both client and server.
- Atmospheric Mk I/Mk II space bombs launch, consume ammunition, use the stock zero-energy-per-shot launcher data, and display terrain-impact effects. They do not damage ground NPCs or any other object in this candidate.
- Ordinary guided missiles still acquire and damage NPC ships in space. Normal-space targeting, component selection, weapon damage, destruction, and cleanup pass.

## Mandatory Coverage

### ARC-170 and Additional Fighters

1. Confirm the ARC-170 pilot-controlled gun acquires and damages eligible ship targets.
2. Confirm its passenger stations, if present, retain normal targeting and firing behavior.
3. Repeat targeting and firing with at least one additional fighter chassis.

### Ground Players and PvP Safety

1. Attempt to acquire a nearby neutral or non-consenting player from a fighter pilot, POB pilot, and POB gunner station. The player must never become an attackable ship target without stock consent.
2. Fire directly at and near that player. No damage may apply without stock PvP authorization.
3. Repeat with duel, factional, and PvP-zone states available to the test group. Only ordinary SWG PvP rules may authorize player damage.
4. Confirm pets, mounts, structures, civic objects, installations, and player buildings remain excluded.

### Fighter PvP and Destruction

1. Before consent, fire guns and a guided missile directly at the opposing fighter. Neither may apply damage.
2. Establish a reciprocal ship duel and verify guns consume shields, armor, components, and chassis through the stock combat path. End the duel and confirm further hits apply no damage.
3. Re-establish the duel and destroy one fighter. Confirm one destruction effect and notification, transfer to the corresponding space zone, the stock nearest-station tow, retained repair consequences, and successful repair/relaunch.
4. Repeat destruction near a Corellia GameServer boundary and after one pilot reconnects. Recovery must occur exactly once without a stranded or invisible pilot, duplicate ship, planetary-origin warp, disconnect, or server restart.
5. Repeat the lethal test with a POB containing a pilot, gunner, and standing passenger. Every occupant must transfer and recover once at the nearest space station; report this community-only destructive test separately from fighter results.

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
6. When Restuss or another faction-restricted landing area is enabled for testing, attempt same-side, opposing, neutral, Combatant, and Special Forces passenger combinations. Deny the landing if any occupant fails that region's same-faction/PvP requirements, and leave the ship and every occupant airborne and recoverable.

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

Report the character, account count, ship/chassis, station, planet or space zone, PvP state, targeting action, expected result, observed result, and screenshots or logs for every failure. A crash, disconnect, player-damage bypass, stale cross-type target panel, or inability to land blocks release.

## Deferred Features

Atmospheric bomb damage, shoulder-fired ground-to-air missiles, attackable anti-air turrets, faction-base damage, battlefield rules, GCW airspace combat/scoring, and optional ship-gun splash damage are separate combat/PvP work and are not expected in this visual-flight candidate. General ground-NPC hunting is not part of the candidate.
