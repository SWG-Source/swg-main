# Atmospheric Flight Community Test Plan

## Candidate

- Client source: `client-tools` `feature/atmospheric-flight-corellia` at `9299ff253`.
- Published candidate: client-assets `dd72e232`, 29,026,304-byte `SwgClient_r.exe`, SHA-256 `E28BEFB6D006FF4A9D8472D9C017A39C761D22742B248B1BBDCB8E22F9EF78AF`.
- Server: `swg-swg:atmo-spacebomb-enabled-7ba6-f5be-decd`, with the default-off NPC-gunnery and atmospheric-space-bomb settings explicitly enabled only for the test server.
- Distribution remains on feature branches until every mandatory safety test passes.

## Completed Local Validation

- Fighter and POB launch, flight, navigation, collision, landing, storage, relaunch, disconnect recovery, and one-way atmosphere-to-space transition pass.
- Passenger boarding, station changes, gunner observation, both Corellia authority crossings, escape-pod ejection, and POB landing pass.
- Fighter, POB pilot, and POB gunner ground-NPC gun targeting and lethal damage pass under the explicit QA switch. Players and player-controlled targets are rejected server-side; the switch defaults to `false` on client and server.
- Atmospheric Mk I/Mk II space bombs launch, consume ammunition, use the stock zero-energy-per-shot launcher data, and display terrain-impact effects. They do not damage ground NPCs or any other object in this candidate.
- Ordinary guided missiles still acquire and damage NPC ships in space. Normal-space targeting, component selection, weapon damage, destruction, and cleanup pass.

## Mandatory Coverage

### ARC-170 and Additional Fighters

1. From the ARC-170 pilot station, acquire living ground NPCs with X, Tab, next enemy, and previous enemy.
2. Confirm creature name, level, range, health, yellow bracket, corrected aim cue, direct hits, three-meter selected-target tolerance, and terrain/building obstruction.
3. Kill a target and confirm zero health, gray corpse bracket, no lead indicator or ship MFD, and corpse exclusion from subsequent cycles.
4. Repeat acquisition and firing with at least one additional fighter chassis.

### Ground Players and PvP Safety

1. Attempt to acquire a nearby neutral or non-consenting player from a fighter pilot, POB pilot, and POB gunner station. The player must never enter the debug creature target pool.
2. Fire directly at and near that player. The debug NPC damage path must apply no damage.
3. Repeat with duel, factional, and PvP-zone states available to the test group. Only ordinary SWG PvP rules may authorize player damage.
4. Confirm pets, mounts, structures, civic objects, installations, and player buildings remain excluded.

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
3. Switch repeatedly among a living NPC, corpse, fighter, and POB; no creature or ship presentation may remain stale.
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

Before distributing a beta server profile, verify that `atmosphericFlightDebugNpcGunneryEnabled`, `atmosphericFlightSpaceBombsEnabled`, `atmosphericFlightCollisionDamageEnabled`, and `atmosphericFlightPobEnabled` are all `false` unless that beta explicitly includes the corresponding feature. A QA image may override individual settings, but its override file must not be distributed as the production profile.

## Reporting

Report the character, account count, ship/chassis, station, planet or space zone, PvP state, targeting action, expected result, observed result, and screenshots or logs for every failure. A crash, disconnect, player-damage bypass, stale cross-type target panel, or inability to land blocks release.

## Deferred Features

Atmospheric bomb damage, shoulder-fired ground-to-air missiles, attackable anti-air turrets, faction-base damage, battlefield rules, GCW airspace combat/scoring, and optional ship-gun splash damage are separate combat/PvP work and are not expected in this visual-flight candidate. General ground-NPC hunting remains a default-off gun-only private-server facility and will not be extended to missiles.
