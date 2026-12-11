# Atmospheric Flight Community Test Plan

## Candidate

- Client source: `client-tools` `feature/atmospheric-flight-corellia` at `c254e5459`.
- Installed candidate: 29,025,792-byte `SwgClient_r.exe`, SHA-256 `FF8E74E982F1424CD4303C86E0D11F886FC548B5943035FF9DCE39E52116E8CE`.
- Server: current atmospheric NPC-aim QA image with the default-off NPC-gunnery setting explicitly enabled only for the test server.
- Distribution remains on feature branches until every mandatory safety test passes.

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

### Atmospheric Player Ships

1. Launch a fighter and POB on separate accounts; acquire each ship from fighter, POB pilot, and POB gunner views.
2. Confirm stock ship bracket, predicted lead, range, shields, armor, systems, chassis, and component targeting.
3. Switch repeatedly among a living NPC, corpse, fighter, and POB; no creature or ship presentation may remain stale.
4. Land and relaunch both ships, reacquire them, and repeat across a GameServer boundary.

### Normal Space Regression

1. Acquire and destroy NPC ships with X, Tab, next, and previous targeting actions.
2. Confirm stock ship MFD, lead, component targeting, weapon damage, destruction, and selection cleanup.
3. If two space clients are available, confirm ordinary player-ship acquisition and PvP restrictions.

## Reporting

Report the character, account count, ship/chassis, station, planet or space zone, PvP state, targeting action, expected result, observed result, and screenshots or logs for every failure. A crash, disconnect, player-damage bypass, stale cross-type target panel, or inability to land blocks release.

## Deferred Features

Pilot-fired ground bombs, shoulder-fired ground-to-air missiles, attackable anti-air turrets, GCW airspace combat/scoring, and optional ship-gun splash damage are separate post-targeting work and are not expected in this beta.
