# Atmospheric launcher ground-attack fix

## Known issue: NPC conversation while launcher equipped

Reported by the user on 2026-12-12: equipping the atmospheric missile launcher causes clicks on NPCs to talk to do nothing. Fix deferred at the user's request. Root cause and workaround have not been verified.

Reproduction: equip the atmospheric missile launcher, then click an NPC that supports conversation. Expected: conversation opens. Reported result: no response. When addressed, verify conversation with the launcher equipped and ordinary weapons, and regress atmospheric missile firing.

## Ground-player damage follow-up - 2026-12-12

The user subsequently confirmed that shoulder-fired missiles now damage and destroy atmospheric player ships. Incoming-missile warnings and countermeasures are deliberately deferred pending feedback. The recruiter reward is deployed to Kuat as DSRC `f7c35e775` at Private (rank 1), for a 165,000-credit base price with normal recruiter modifiers; purchase testing remains pending; see [slice-one target practice and acquisition status](RAT_TARGET_PRACTICE.md).

The user confirmed the static rocket icon and travelling missile work. The launcher character does not animate; animation and projectile speed remain unchanged. Damage still failed because live logs showed `getShipPilot()` receiving the ground player's creature ID from `space_pilot_command.doNormalDamage` before any hit-point mutation.

DSRC `1cd49b086` removes the unused attacker-pilot lookup, gates ship AI tracking on a ship attacker, and gates shield/armor weapon-effectiveness lookups on a ship attacker. Ground players retain their identity and calculated payload through the existing shield, armor, component and chassis sequence. `intNoPlayerDamage` now recognizes ground players as well as player ships. Existing ship attackers retain AI tracking and weapon ratings; ordinary ground NPC immunity and ship-gun targeting are unchanged.

Validation: the two modified libraries compile in the release image. A temporary Java harness executes the three changed production methods with native calls stubbed to reject non-ship arguments. Twelve scenarios passed: ground shield/armor damage, overflow to components/chassis, lethal dispatch, ship shield/armor effectiveness and AI tracking, and invincible/no-player-damage/dead targets for both attacker types. Reintroducing each of the five old behaviors independently fails the harness. Component/chassis layers and native APIs are stubbed: this is not a live gameplay result. Harness source and negative variants are retained under `/opt/swg/dsrc-build/MissileDamageTest.java` and `missile-damage-regressions.tar`.

Remaining in-game checks: fire a valid missile and confirm measured damage in attacker/pilot feedback and target HP; test shields, armor penetration, depleted components/chassis and lethal handling; confirm invalid targets reject damage and normal ship combat still works. Review logs for ship-type exceptions. No client rebuild or protocol change is required.

Deployment: `swg-swg:missile-damage-1cd49b0`, image `sha256:ece926164786e34a05e17f4037668b4d0bab46d002c30d4adcc26f28697e264f`, active overlay `/opt/swg/dsrc-build/compose.launcher-fix.yml`. Saved shutdown completed in 51 seconds; post-save SWG schema export, chat integrity and backup checksums passed. Backup: `/opt/swg/backups/missile-damage-20261212-qRw4lu`. Cluster readiness passed with 38 GameServers, 37 PlanetServers, zero restarts/OOMs and healthy Oracle. Native source `26c3bb46`, serverdata `7ad386e1b` and the installed client remain unchanged. No schema/template changes were made. Compatible image rollback is `swg-swg:missile-impact-8bba25d`; retain the current database to preserve player progress.

## Missile impact follow-up — 2026-12-12

DSRC `8bba25d00` moves `applyAtmosphericGroundMissile` from the player-character script to `space.combat.combat_ship`, the script attached to the targeted ship. The launcher now requests a tracking rocket with a trail. At impact, the ship rechecks eligibility, applies damage through the existing ship damage routine, and reports measured shield, armor/component and chassis loss to attacker and pilot. Rejections produce a reason and a server log entry; launch acceptance alone is not reported as damage.

Legacy migration copies ammunition, ammunition type, damage range, refire and cooldown individually and verifies them before deleting the original. The previous root copy selected a scalar marker and omitted those child fields.

Client-tools `a05955d8b` replaces the nonexistent icon alias with the verified static rocket collection artwork (`ak_prime_rocket_01`). The user's VS2013 Release/Win32 build is published in client-assets `2b6944ea` and installed in `E:\SWGSource Client v3.0`. Build, published and installed executables are byte-identical: 29,042,176 bytes, SHA-256 `DFFC9F6FED3C0C9093F22DCB92FBF5677DA4C6F3112F26A8AB459084772F19CD`. The user confirmed the static icon displays correctly in-game. The test-client checkout is synchronized with the published commit, with no tracked modifications. A copy of the new executable is preserved at `E:\SWG-client-backups\icon-build-20261212-204213`.

The user confirmed that a freshly created launcher loses free targeting, ground NPCs no longer take launcher damage, and ship guns can damage an ungrouped ground player. Ordinary ground NPC immunity remains intentional. No ship-gun targeting or damage code changed in this follow-up; the reported difficulty acquiring players remains a separate usability observation.

Validation: all three modified Java scripts compile in an isolated container and the release image. `javap` confirms the handler on the ship class and its absence from the player class. Source whitespace checks pass. The user confirmed rocket travel and the rebuilt icon. Actual shield/component/chassis loss, impact feedback, rejection after a target becomes ineligible, and legacy-item migration/ammo preservation remain gameplay checks.

Deployment: `swg-swg:missile-impact-8bba25d`, image `sha256:49014f57517afb17f7f526d457942728ec0322c678f89a8907ee21d6db7ce415`, using `/opt/swg/dsrc-build/compose.launcher-fix.yml`. SWG saved and stopped in 60 seconds. Post-save schema export, SQLite integrity and backup checksums passed; Oracle stayed healthy. Backup: `/opt/swg/backups/missile-impact-20261212-MpD9s5`. The restarted cluster reports ready for players with 38 GameServers, 37 PlanetServers, zero restarts/OOMs and healthy Oracle. Native source remains `26c3bb46`; serverdata remains `7ad386e1b`. No template registry changes were needed. The previous image `swg-swg:launcher-release-09fb-7ad3` remains compatible for image rollback; preserve ongoing database progress.

## Earlier deployment

Deployed to Kuat on 2026-12-12 after the player reproduced free-targeted heavy-weapon damage against ground players and Meatlumps. The prior zero-base-damage workaround did not isolate the ordinary combat path. **Gameplay regression remains pending.** DSRC `09fb7b2cf`, serverdata `7ad386e1b`, client-tools `58ffec2d7`, and client-assets `ceaf89dc` are published.

The candidate rejects tagged atmospheric launchers at the common server combat entry point and weapon/ability validation. The dedicated template uses non-ground-targeting heavy-weapon type, zero ordinary damage/radius, and no stock rocket-launcher command mapping. Ordinary Commando weapons are unchanged. The client command browser exposes Fire Atmospheric Missile in Combat, with a draggable command and an existing rocket-launcher icon.

Old tagged launchers migrate on initialization/login into the owner's inventory. Migration verifies ammunition type/count, damage range, refire and cooldown before removing the original. A full inventory or failed creation retains the original, which remains blocked from ordinary attacks. Re-equip the replacement. The firing routine now requires equipment and Commando spacebomb eligibility both at warmup start and completion; ship validity remains checked at launch and impact.

## Validation completed

- Isolated build container on Kuat: `atmo-launcher-fix-build`, based on live image `sha256:5e537403a292229d5f1dbdf773eac801b5fcbcda31793bd36ccfc0528545124f`.
- Java compilation, command TAB compilation, both TPF compilations, template SQL generation and object/quest/planet CRC builds passed.
- Existing command localization entries were preserved; new entries and client copies verified.
- Client template CRC comparison adds only `shared_atmospheric_missile_launcher.iff` and removes no existing templates.
- The final clean build recompiled all 5,698 Java sources and all templates/tables/CRCs. Its generated client artifacts exactly match the published assets. Template catalog comparison adds two entries and removes or reassigns none.
- Published executable: 29,042,176 bytes, SHA-256 `233F9C7536C500F1FEB38643E21C32F80D5240B7BB5390569813A70F1F72AF0A`. The executable and all six matching client assets are installed at `E:\SWGSource Client v3.0`. Previous loose assets are preserved in `launcher-fix-backup-20261212-185324` within that directory.

## Deployment and recovery

- Image: `swg-swg:launcher-release-09fb-7ad3`, ID `sha256:afe677fbbf3a9d874156811035165e345dc951b65045471a1c8f822623f705d6`; active overlay `/opt/swg/dsrc-build/compose.launcher-fix.yml`.
- SWG completed its saved shutdown in 55 seconds. Oracle remained running and healthy. A consistent post-save SWG-schema Data Pump export completed successfully; chat backup integrity and backup checksums passed.
- Backup: `/opt/swg/backups/launcher-fix-20261212-HvPQPP`. Prior image tag: `swg-swg:rollback-launcher-20261212`.
- Guarded inserts added only server template `-1198625992` and shared template `897705476`. Before/after catalog snapshots confirm exactly those additions. The full DELETE/repopulate script was not executed.
- After any migration, rollback must retain the new template definitions and registry rows because persisted replacement items reference them. A full schema restore would discard subsequent progress and is not an automatic rollback action.
- Run the gameplay gate below before declaring the observed ground-damage bug resolved in play.

## Gameplay release gate

- Existing loaded launcher: log in, find replacement, verify ownership/ammunition/stats/cooldown, re-equip; no free-targeting circle. Repeat login without duplicate replacement. Test empty/full inventory and an unloaded launcher.
- Meatlumps and consenting hostile ground player: default/free-targeted attack, queued attack and heavy-weapon specials do no damage, apply no debuffs/procs and spend no attack resources. Ordinary Commando launchers still damage ground targets. Beast commands still work while holding the anti-air launcher.
- Combat browser: localized name/description, rocket icon, activation and toolbar drag work. Missing launcher, empty ammo and invalid targets report useful failures.
- Valid enemy atmospheric ship: radial, slash and toolbar each fire one missile after warmup, consume one round, respect cooldown and damage only that ship. Nearby ground players/NPCs receive no splash.
- Unequip/transfer during warmup cancels without consuming ammo. Non-Commando cannot load or fire spacebombs, including a launcher loaded by a Commando and transferred. Ordinary missile ammunition remains available to all professions.
- Verify range, LOS, friendly/non-consenting targets and ship landing/destruction during flight reject damage as before.
