# Fixed atmospheric rat target practice

## Current implementation

DSRC `6d0dd86d4`; client-tools `9eb4ba559`; client-assets `c2fb2ccb5dab7737b52bfc982855dfe69c425999`. The user built and deployed the VS2013 Release/Win32 client. That executable is now published with server-authorized rat targeting; build output, installed client and published copy are byte-identical at 29,042,176 bytes, SHA-256 `313FB6CB1C207105B78CD1036333A2EBD9B864D6F0ACAA3E6C34C297E624C776`. In-game rat validation remains pending.

The live baseline is [Hotfix 21.5](https://swglegends.com/wiki/index.php?title=Hotfix_21.5): rats/womp rats may be shot with ship guns, excluding Storyteller and pets; qualifying hits require ship movement around character running speed; ship kills do not yield loot or harvestable resources; the Ship Gun Mastery collection awards badges and titles.

The server uses a fixed allowlist of the 14 ordinary rat creature-table identifiers, including scavenger and sewer rats. It rejects players, pets/beasts, mastered creatures, Storyteller creatures, invulnerable/dead/incapacitated targets, indoor targets, other scenes and distances over 500 meters. No target override table or configuration setting exists. The historical notes specify an approximate speed, not an exact number; this implementation uses strictly greater than 7 m/s, with a ten-second reminder throttle. Existing player PvP remains separate.

The existing AI script handles `OnShipWasHit`. Only manual ship guns qualify: missiles, auto-turrets and invalid/disabled weapon slots are rejected. Raw weapon damage, efficiency, armor effectiveness and weapon enhancements apply without the player-PvP reduction. Authoritative projectile collisions continue to enforce obstruction. The rat eligibility marker uses replicated condition `0x20000000`, mirrored by `TangibleObject::C_atmosphericTargetPractice` in the client. This reuses the existing condition field; it does not add a wire message or require native server changes.

Kill attribution is limited to the synchronous damage call. An AI incapacitation during that call marks the corpse once, disables harvesting/loot access and bypasses ordinary, Chronicle and scheduled loot generation. Later on-foot kills after nonlethal ship hits retain ordinary behavior. Collection credit is messaged to the firing player's authoritative GameServer rather than directly modifying a proxy player. Fighter pilots and POB gunners use the existing firing-station lookup.

`bdg_gunner_target_practice` already exists in both source and compiled collection data. Its five independent counter slots have maxima 25, 50, 100, 250 and 400. The code increments unfinished slots once per qualifying kill, uses the existing title/server-first metadata, and announces completed badges. No new collection, slot IDs, thresholds or reward items are introduced. UI titles and server-first behavior still require in-game confirmation.

## Frog tokens and vendor gate

The frog's development-testing menu now offers **Rebel GCW Tokens** and **Imperial GCW Tokens**, 1,000 per selection. These use the existing `item_gcw_rebel_token` and `item_gcw_imperial_token`; they do not replace Station Battle tokens. Heroic-token options already exist.

Launcher vendor publication remains blocked on exact live prices, as explicitly agreed. [Hotfix 21.6](https://swglegends.com/wiki/index.php?title=Hotfix_21.6) confirms faction recruiters and the Aurilia token vendor but gives no price. No guessed, free or temporary-price rows have been deployed. The launcher remains available from the frog for testing.

Prepared integration mapping:

| Source | Currency | Integration |
| --- | --- | --- |
| Rebel recruiter | Existing Rebel GCW token (`token17`) | `gcw_rebel_recruiter_vendor.tab` |
| Imperial recruiter | Existing Imperial GCW token (`token18`) | `gcw_imperial_recruiter_vendor.tab` |
| Aurilia token vendor | Existing heroic tokens; exact historical quantity/mix unresolved | Existing token-vendor purchase path; do not substitute the buff vendor |

Once prices are evidenced, register the dedicated launcher as a static item with its existing template/script and matching name/description localization, then add the verified purchase rows. Newly purchased launchers must be empty, tagged, scripted and loadable. This is outstanding work, not a completed vendor restoration. The similarly named TCG buff launcher is not this item.

## Validation

- Modified Java scripts compile in the isolated container and release image.
- The harness at `/opt/swg/dsrc-build/RatPracticeTest.java` exercises the production library with stubbed engine APIs: all 14 rat types; 11 exclusions; marker set/clear; speed boundary and invalid floats; warning throttling; scene/cell/range/attackability/weapon guards; nonlethal-to-on-foot transition; duplicate kill callbacks; and 400 kills producing exactly five completed, capped counters. This does not substitute for live native/client tests.
- Source whitespace checks pass. The user completed the manual VS2013 build and deployment; executable equality is verified across build, installation and publication. This does not establish gameplay correctness.
- Gameplay gate: fighter/POB selection and cycling; stationary versus moving shots; ground obstruction; eligible kill damage, credited player and collection counters; suppressed loot and harvesting; pet/Storyteller/other-NPC immunity; ordinary on-foot hunts; reconnect and authority crossings; milestone titles/server-first; normal space targeting and player PvP; both frog GCW token types.

## Scope boundaries

General target overrides, optional NPC loot and armed humanoid retaliation belong to slice three. Craftable launchers on the sample server remain separate. Missile warning/countermeasure behavior is deferred pending feedback. No broad NPC hunting switch is enabled.

## Deployment and recovery

Deployed to Kuat on 2026-12-12, image `swg-swg:rat-practice-6d0dd86`, ID `sha256:91c4733e4975fc7a2fcee3397b3f931fdf09ee031b9f9b5b3f6be6444f2c0903`, using `/opt/swg/dsrc-build/compose.launcher-fix.yml`. SWG saved and stopped in 60 seconds; post-save schema export, chat integrity and backup checksums passed. Backup: `/opt/swg/backups/rat-practice-20261212-XUVPyW`. Oracle remained healthy. Cluster ready: 38 GameServers, 37 PlanetServers, zero restarts/OOMs. No native server, schema, template catalog or client assets changed in this deployment.

Compatible image rollback: `swg-swg:missile-damage-1cd49b0`. Preserve the current database. Existing collection progress must not be reset. If rolling the server back, also use the prior client-assets executable (`2b6944ea`): previously persisted rat condition markers may remain, and the prior AI script does not clear them. The prior client ignores that marker.

Client publication on 2026-12-12: client-assets `c2fb2ccb5d` publishes the user-built executable. The installed checkout was advanced to that commit without replacing its executable; tracked files are clean. A verified executable backup is at `E:\SWG-client-backups\rat-targeting-build-20261212-220624`. No server restart was required.
