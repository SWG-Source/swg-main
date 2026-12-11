# Atmospheric Flight Community Test Plan

## Candidate

- Client source: `client-tools` `feature/atmospheric-flight-corellia` at `9299ff253`.
- Published candidate: client-assets `dd72e232`, 29,026,304-byte `SwgClient_r.exe`, SHA-256 `E28BEFB6D006FF4A9D8472D9C017A39C761D22742B248B1BBDCB8E22F9EF78AF`.
- Server: `swg-swg:atmo-spacebomb-enabled-7ba6-f5be-decd`, with the default-off NPC-gunnery and atmospheric-space-bomb settings explicitly enabled only for the test server.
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

### Atmospheric Space Bombs

1. Equip a fighter with the stock Player Spacebomb Mk I or Mk II launcher and its matching ammunition. Record the launcher slot, initial ammo count, and reactor energy.
2. Launch on a supported planet, point at unobstructed terrain within 400 meters, hold the missile trigger through the stock two-second acquisition period, and fire. Confirm the original projectile and terrain-impact effects appear at the aimed location.
3. Confirm one accepted shot consumes the expected ammunition and energy. A rejected or out-of-range shot must not consume either.
4. Repeat against rising terrain and with a building closer than the sampled terrain. Record whether the visual path intersects the building; this first server slice resolves authoritative terrain only and applies no damage.
5. Confirm the bomb cannot damage creatures, players, atmospheric ships, civic objects, installations, or player structures in this candidate.
6. Land normally, enter space with the same ship, and regress ordinary target-guided missile acquisition, firing, impact, ammo use, and damage against an NPC ship.

## Reporting

Report the character, account count, ship/chassis, station, planet or space zone, PvP state, targeting action, expected result, observed result, and screenshots or logs for every failure. A crash, disconnect, player-damage bypass, stale cross-type target panel, or inability to land blocks release.

## Deferred Features

Atmospheric bomb damage, shoulder-fired ground-to-air missiles, attackable anti-air turrets, GCW airspace combat/scoring, and optional ship-gun splash damage are separate combat/PvP work and are not expected in this visual-flight candidate.
