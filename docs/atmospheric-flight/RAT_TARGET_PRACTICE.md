# Fixed atmospheric rat target practice

## Current implementation

DSRC `6d0dd86d4`; client-tools `9eb4ba559`; client-assets `c2fb2ccb5dab7737b52bfc982855dfe69c425999`. The user built and deployed the VS2013 Release/Win32 client. That executable is now published with server-authorized rat targeting; build output, installed client and published copy are byte-identical at 29,042,176 bytes, SHA-256 `313FB6CB1C207105B78CD1036333A2EBD9B864D6F0ACAA3E6C34C297E624C776`. In-game rat validation remains pending.

The live baseline is [Hotfix 21.5](https://swglegends.com/wiki/index.php?title=Hotfix_21.5): rats/womp rats may be shot with ship guns, excluding Storyteller and pets; qualifying hits require ship movement around character running speed; ship kills do not yield loot or harvestable resources; the Ship Gun Mastery collection awards badges and titles.

The server uses a fixed allowlist of the 14 ordinary rat creature-table identifiers, including scavenger and sewer rats. It rejects players, pets/beasts, mastered creatures, Storyteller creatures, invulnerable/dead/incapacitated targets, indoor targets, other scenes and distances over 500 meters. No target override table or configuration setting exists. The historical notes specify an approximate speed, not an exact number; this implementation uses strictly greater than 7 m/s, with a ten-second reminder throttle. Existing player PvP remains separate.

The existing AI script handles `OnShipWasHit`. Only manual ship guns qualify: missiles, auto-turrets and invalid/disabled weapon slots are rejected. Raw weapon damage, efficiency, armor effectiveness and weapon enhancements apply without the player-PvP reduction. Authoritative projectile collisions continue to enforce obstruction. The rat eligibility marker uses replicated condition `0x20000000`, mirrored by `TangibleObject::C_atmosphericTargetPractice` in the client. This reuses the existing condition field; it does not add a wire message or require native server changes.

Kill attribution is limited to the synchronous damage call. An AI incapacitation during that call marks the corpse once, disables harvesting/loot access and bypasses ordinary, Chronicle and scheduled loot generation. Later on-foot kills after nonlethal ship hits retain ordinary behavior. Collection credit is messaged to the firing player's authoritative GameServer rather than directly modifying a proxy player. Fighter pilots and POB gunners use the existing firing-station lookup.

`bdg_gunner_target_practice` already exists in both source and compiled collection data. Its five independent counter slots have maxima 25, 50, 100, 250 and 400. The code increments unfinished slots once per qualifying kill, uses the existing title/server-first metadata, and announces completed badges. No new collection, slot IDs, thresholds or reward items are introduced. UI titles and server-first behavior still require in-game confirmation.

## Fighter aiming and feedback follow-up

The user reported that fighter bolts passed beyond the crosshair, rats disappeared without an outcome message, and collection progress was not apparent. No live kill/collection success was established by that test.

Client-tools `bf23cb81c` corrects a code-level geometry mismatch for server-authorized rat targets: the HUD previously used all guns' average muzzle position and ship-forward orientation, with a smoothed distance measured from the ship. It now shares the fired projectile's per-weapon muzzle calculation (average muzzle position and first muzzle orientation), uses the selected projectile group's representative gun or occupied turret, and projects the crosshair immediately at the target's axial depth. Existing server shot directions, per-barrel visual paths, range checks and exact collision tests remain; this adds no auto-aim, enlarged hitbox or moving-creature lead prediction. Multi-gun groups still have one representative crosshair. Normal space and player-PvP HUD behavior are unchanged. The user must build VS2013 Release/Win32 and install the new executable before testing this correction.

DSRC `9aaf36bfb` adds measured nonlethal damage/remaining-health messages (at most one per second), explicit zero-health-damage feedback for a collision, and a message for every confirmed kill with the next Ship Gun Mastery milestone counter. Completed collections still receive kill confirmation. Failed counter updates produce a visible error and a dedicated log entry rather than claiming success. The existing synchronous kill attribution, player-authority message, badge thresholds and NPC protections remain. The >7 m/s rule still applies.

Validation: the production Java library compiles against the current server classes. `/opt/swg/dsrc-build/RatPracticeFeedbackTest.java` runs the production library against engine stubs and passes eligibility, exclusions, speed/range/weapon checks, attribution cleanup, duplicate kills, all five capped milestones over 400 kills, measured hit feedback, zero-damage and credit-failure feedback. `/opt/swg/dsrc-build/RatAimGeometryTest.cpp` exercises the extracted production muzzle helper against simplified geometry stubs: missing/single/multiple/fallback hardpoints, rotated ship and hardpoints, legacy shot equivalence, and target-depth alignment at 20/100/450 meters. These are not a full client build or native gameplay tests.

Gameplay acceptance: use one fighter gun first, a selected stationary rat and a pass above 7 m/s at several distances; verify aligned shots report actual damage or a confirmed kill and counter. Repeat with a moving rat, weapon-group changes, multiple muzzles and a POB turret. Confirm terrain/structures still block shots, slow passes give the speed reminder, protected NPCs remain immune, and normal space targeting/combat and player PvP regressions pass. A disappearing target alone does not count as a kill. Server deployment and user client build remain pending; the installed executable is still client-assets `c2fb2ccb5d`.

## Recruiter acquisition and frog tokens

The user corrected the acquisition specification on 2026-12-12: faction recruiters only, Private (GCW rank 1) or higher, 165,000 credits. This supersedes the earlier token/Aurilia assumption; no Aurilia or token-vendor entries are added.

The launcher is added to the existing shared `npc/faction_recruiter/perk_inventory/gcw_rewards.tab` credit rewards list: `requiredGcwRank=1`, `requiredFaction=Either`, `cost=165000`, no profession, skill or additional combat-level requirement, and no declared-status requirement. Both faction recruiters expose it in their Private reward tier to eligible members. Existing recruiter species/expertise/GCW price modifiers apply to the 165,000-credit base price; a fixed final price has not been specified.

The row uses the existing atmospheric launcher template directly. The normal purchase path checks current rank/faction, funds and inventory space. The template attaches the launcher script, which sets its name and marker; it starts empty and loads crafted space missile packs. No static-item registration, localization change or client build is needed. Existing recruiter faction-item handling remains unchanged.

The table compiled successfully in an isolated container based on the current Kuat image; its compiled output contains the launcher row. Deployed to Kuat on 2026-12-12 as DSRC `f7c35e775`; recruiter purchase gameplay validation remains pending. Gameplay acceptance: Rebel and Imperial Private and higher ranks can buy through the Private tier; rank-zero and opposing-faction players cannot buy; displayed price matches the deduction under normal recruiter modifiers; insufficient funds and full inventory do not grant an item; the delivered launcher starts empty, loads ammunition and fires at valid ships. Recheck rank/faction changes while the purchase dialog is open. Aurilia and token vendors must not list it.

The frog's development-testing menu still offers **Rebel GCW Tokens** and **Imperial GCW Tokens**, 1,000 per selection, for unrelated GCW testing. These are not launcher currency. The frog's heavy-weapon launcher option remains available for QA. The reported launcher-equipped NPC conversation issue remains deferred; see [launcher notes](LAUNCHER_FIX.md#known-issue-npc-conversation-while-launcher-equipped).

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

Recruiter reward deployment on 2026-12-12: image `swg-swg:launcher-vendor-f7c35e7`, ID `sha256:c5e8058a1c1051ad12da647009d3d53dbcfedab8a033b2e08179b7d12f8edc77`, DSRC `f7c35e77554f310aa340273486fab0ebbbd045f1`. The changed server reward table was compiled and its launcher entry verified in the live container. Saved shutdown completed in 42 seconds; post-save database export and chat backup integrity/checksums passed. Backup: `/opt/swg/backups/launcher-vendor-20261212-gGtB0a`. Cluster ready for players with 38 GameServers and 37 PlanetServers; Oracle healthy, zero SWG restarts/OOMs. No client, native server or schema changes. Immediate image rollback: `swg-swg:rat-practice-6d0dd86`, preserving the database and existing client. Recruiter purchase testing remains pending.

Prepared feedback image (not deployed): `swg-swg:rat-feedback-9aaf36b`, ID `sha256:ce57cf102ea9a4b4df62b111bbe87611ddbb3ad75428c3c7f45c9fb3a6947334`. `ant compile_java` compiled the changed library successfully; the image class contains the new hit/kill/credit messages. It inherits the deployed recruiter rewards. Live Kuat remains `swg-swg:launcher-vendor-f7c35e7`; no server restart or client executable replacement was performed for this follow-up.
