# Atmospheric Flight Status

Last updated: 2026-12-06 (America/Chicago)

## Current Phase

**The administrator-only Corellia/Tatooine flight slice now passes launch, flight, navigation, terrain and structure collision, visibility, landing/store, relaunch, disconnect recovery, radial-menu refresh, gated collision self-damage, and the live-style one-way atmosphere-to-space transition.** Tatooine-13 confirmed that `ENTER SPACE` transitions the active fighter into space, ordinary space combat remains functional, normal space travel returns to the planet, and standard starport landing remains intact. Space-to-atmosphere entry remains excluded because the shutdown-era evidence documents only the outbound transition.

The administrator-only fighter slice is enabled and validated on all ten original live planets: Corellia, Tatooine, Naboo, Rori, Talus, Dantooine, Lok, Dathomir, Endor, and Yavin 4. Kashyyyk and Mustafar remain excluded.

The full planet sweep passed basic flight, terrain and structure collision, navigation, landing/store, and atmosphere-to-space launch. Every result used one GameServer per ground planet. The first two-GameServer Corellia crossing reproduced an invalid handoff: the client lost the ship HUD and rendered the contained pilot airborne at the ship's world position. Both GameServers remained healthy, but both attempted to add the incoming ship copy to network trigger volumes while it was not yet in the world.

A multi-server architecture review found that the engine's normal authority-transfer path already moves the ship containment hierarchy, pilot, controller, client control, and observation list. Source `fd9e100e` removed the client-presence dependency so authoritative and proxy copies could track trigger memberships, but the first crossing proved that transfer-baseline copies also passed that broad predicate before world insertion. The corrective candidate requires `isInWorld()` while retaining proxy eligibility and adds lifecycle/control diagnostics for the next crossing.

Tatooine-12 confirmed that terrain and registered-structure impacts damage only fighter chassis, never the struck structure, bypass shields and armor, stop at 1 HP, and persist safely through landing and reconnect. Normal repair decay was also observed.

Current client `061820d0f` retains the validated `94dd98286` collision policy: only terrain and registered-structure impacts report through the dormant live collision message, while all ship-contact callbacks are explicitly non-damaging. Server `2308e206` registers that message as client-authorized while retaining the controlled-object and fighter-policy checks. The default-off authorization regression and temporary enabled-damage test both passed on Kuat without disconnects or server instability.

Live GU21 terrain impacts damaged ships in proportion to current mass and speed. The fail-closed `atmosphericFlightCollisionDamageEnabled` setting remains explicitly `false` for development. When enabled, terrain and structure impacts damage only the fighter's own chassis; ramming cannot damage another ship or any NPC, civic, installation, or player structure. Destruction/ejection remains part of the later combat phase. Client weapon projectiles already strike ground structures and play impact effects.

## Decisions

- Corellia is the first supported planet; Coronet is the required urban stress test.
- The fidelity target is final shutdown-era live behavior: Game Update 21, hotfixes 21.1 through 21.7, and Game Update 22.
- Live `Land Ship` and `/landShip` immediately land/store the ship; a persistent physically landed ship is not a restoration goal.
- Work will start from current masters rather than from an existing atmospheric branch.
- Existing public work is reference material and will be ported only in small, reviewed units.
- The first slice is administrator-only and limited to a non-POB, single-seat fighter.
- Atmospheric collision damage is self-damage only: terrain and registered structures may damage the active fighter, while ship contact damages neither ship.
- Ramming never applies damage to the collided object, including player buildings and installations.
- The server must provide a kill switch and planet support must be data-driven.
- The game client supports Release-mode compilation only; executable installation remains a deliberate manual step performed by Russ.
- The cross-repository branch name is `feature/atmospheric-flight-corellia`.
- The `swg-main` project branch selects the matching `dsrc`, `serverdata`, and `configs` branches during Ant/Docker builds; unchanged components remain on `master`.
- Component branches will be created only when that repository receives its first project change.

## Repository Snapshot

| Repository | Working location | Snapshot branch | Snapshot commit | Project branch | State |
| --- | --- | --- | --- | --- | --- |
| `swg-main` | `D:\Git Repository\swg-main` | `master` base | `7f6b77e80896f5506d39d62b050372afb2375e3e` | `feature/atmospheric-flight-corellia` at `22217f3` plus this status update | Published; selects the matching `dsrc`, `serverdata`, `configs`, and `src` project branches |
| `dsrc` | `D:\Git Repository\dsrc` | `master` | `f6643827be1e08d7b6f9b3e5ce3081c89df1e528` | `feature/atmospheric-flight-corellia` at `0f3caf467` | Published and deployed; guarded atmosphere-to-space transition added to the established flight lifecycle |
| `src` | `D:\Git Repository\src` | `master` | `e601edfae09763c34af9c00d10ab8ef78b51299e` | `feature/atmospheric-flight-corellia` at `7d8b07ad` | Published corrective candidate; ground player-ship proxies remain trigger-eligible only after world insertion, with expanded lifecycle and control diagnostics |
| `serverdata` | `D:\Git Repository\serverdata` | `master` | `ddbb7881c1d11bd432d8402c9e80503088392477` | `feature/atmospheric-flight-corellia` at `10c83c7a5` | Published and deployed; all ten original live planets enabled for administrator testing while collision damage remains disabled |
| `configs` | `D:\Git Repository\configs` | `master` | `4c5a76261b6dcb20a9f2e5b68e8a60404162adb9` | `feature/atmospheric-flight-corellia` at `c59e9c0` | Published; Linux server configuration loads the serverdata runtime override last |
| `client-assets` | `D:\Git Repository\client-assets` | `master` | `6236f1d5335be0e448bf56310acbc756077a144e` | `feature/atmospheric-flight-corellia` at `badabdbfc` | Published and installed; ground command table includes `enterSpace` alongside the existing launch/land overrides |
| `client-tools` | `E:\SWG Source Client Source Code\client-tools` | `master` | `949451032647e45e42c3aaef3f41b132c8af36e3` | `feature/atmospheric-flight-corellia` at `061820d0f` | Published and installed; restores the 6,000-meter `ENTER SPACE` HUD and routes ground-scene hyperspace selection to `enterSpace` |

Update this table whenever a project branch is created, rebased, merged, built, deployed, or tested.

## Environment Snapshot

### Kuat

- Host: `russ-andrews@192.168.0.185`
- Superproject checkout: `/opt/swg/swg-main`
- Superproject state: detached at `7f6b77e80896f5506d39d62b050372afb2375e3e`
- Submodule gitlinks are not initialized in this checkout and point at older revisions. Do not use them as the deployed revision record.
- Existing unrelated untracked files must be preserved:
  - `docker/Dockerfile.codex`
  - `docker/docker-compose.yml.bak`
- Running server container: `swg-swg-1`
- Running image: `swg-swg:atmo-multiserver-corellia2-fd9e-2e92`
- Image ID: `sha256:d7e40afc85fdd22ebfea6a1cf5b5f2f5c96523ee061dc8b4f4941863b8266b3f`
- Running container ID: `28dc936a4c8f3895a8e0de33cd1f653dab44ebc4544354e4f22436d95905375f`
- Deployed: 2026-12-06 12:03 America/Chicago
- Immediate rollback: `swg-swg:rollback-pre-multiserver-20261206-110324`, image ID `sha256:4a830258a66454c5cd06fcc70971c5c5750f87ceb085fdd2894beff31a026cc6`
- Passing full-world target after multiserver validation: `swg-swg:atmo-multiserver-base-fd9e-2e92`, image ID `sha256:98d4fe5e0d5bbee8d36e2c1d962fa2956352cebed8d8f168a02b6450128dbbfa`
- Pre-multiserver rollback tag: `swg-swg:rollback-pre-multiserver-20261206-110324`, exact image ID `sha256:4a830258a66454c5cd06fcc70971c5c5750f87ceb085fdd2894beff31a026cc6`
- Stopped-container recovery image: `swg-swg:rollback-container-pre-multiserver-20261206-110324`, image ID `sha256:80d3bc7014b8077ae2d838afef1216e654d40378bc4b4cd5f4613ae610d1c22c`
- Full pre-multiserver backup: `/opt/swg/backups/pre-multiserver-20261206-110324`; the SWG save completed cleanly in 42 seconds, both live and copied chat databases passed SQLite integrity, and the stopped Oracle volume and exchange mount were archived. Both rollback image tags were subsequently exported together as a 3.0 GB shared-layer archive from Docker's 1 TB SSD to the physically separate 2 TB backup SSD. All 29 recorded files pass SHA-256 verification.
- Cutover backup: `/opt/swg/backups/multiserver-cutover-20261206-120155`; the post-sweep world save completed cleanly in 50 seconds, live and copied chat databases passed integrity and checksum comparison, and all 20 cutover records pass SHA-256 verification.
- Pre-deployment backup: `/opt/swg/backups/atmo-ten-planets-20261206-002625`; independent SQLite integrity is `ok`, raw/backup database and shutdown-log checksums passed, and the saved shutdown completed cleanly in 57 seconds.
- Prior transition backup: `/opt/swg/backups/atmo-enter-space-20261206-0012`; independent SQLite integrity is `ok`, the raw/backup database and shutdown-log checksums passed, and the saved shutdown completed cleanly in 41 seconds.
- Post-test backup: `/opt/swg/backups/atmo-collision-damage-passed-20261205-234052`; SQLite integrity and every recorded SHA-256 checksum passed.
- Retained test image: `swg-swg:atmo-collision-damage-enabled-2308-3e6d-b769`, image ID `sha256:fe960b1c72d48073c20fe014d29d6d3bf817bef22d6ae3056acc8122b9aa0455`.
- Older rollback images retained include `swg-swg:rollback-pre-collision-policy-20261205-223405`, `swg-swg:rollback-pre-damage-20261205-183105`, `swg-swg:rollback-pre-radial-20261205-180304`, `swg-swg:atmo-corellia-tatooine-6f99-c59e-fbb8`, `swg-swg:atmo-corellia-6038-c59e-d0b6`, `swg-swg:atmo-corellia-a4d5-c59e-d0b6`, `swg-swg:atmo-corellia-a4d5-d0b6`, `swg-swg:atmo-corellia-eac4-d0b6`, `swg-swg:atmo-corellia-6be1-d0b6`, and `swg-swg:all-master-f664-e601-ddbb-final`
- Image component revisions:
  - `swg-main`: `2e92f4e2c526d017ed81b37482cc314caf7e99aa`
  - `dsrc`: `0f3caf467624fff36356ea692936e103085757e6`
  - `configs`: `c59e9c00fc57c8942ddb4a74f92d16f81ff131a1`
  - `src`: `fd9e100e740e6f630d743c44c80a74c3b03594e6`
  - `serverdata`: `10c83c7a5d3b4b42da35cbe4a334594cc0b3486c`
- Startup validation: schema 272 was already current; the cluster reported ready for players; SWG remained running with zero restarts; Oracle remained healthy with zero restarts; the focused error scan was empty; all 12 published TCP/UDP bindings and both persistent mounts were unchanged; the live chat database passed integrity checking; and runtime inspection confirms collision damage remains disabled.
- Superseded undeployed candidate: `swg-swg:atmo-corellia-6f99-c59e-546f`, image ID `sha256:67cd643efe4b359d7003bccbd0fd5e3cc382e9f1525bdb782e9513ce1c2cfa42`.

### Client Build

- Source checkout: `E:\SWG Source Client Source Code\client-tools`
- Installed source revision: `feature/atmospheric-flight-corellia` at `061820d0f`
- Current source revision: `feature/atmospheric-flight-corellia` at `061820d0f`
- Supported build: `SwgClient`, Release/Win32 only; the solution target rebuilt the required dependencies and linked successfully
- Installed executable: `SwgClient_r.exe`, 29,019,648 bytes, built 2026-12-06 00:07:08 -06:00, SHA-256 `0264814ECC5FDE2B5327FBB6ECD079EB553CFA4B380FC7A0077B5FB4E9E7527D`; built from `061820d0f`
- Client asset package revision: loose overrides from `client-assets` `badabdbfc`; installed 2026-12-06
- Installed loose assets:
  - `string/en/space/space_interaction.stf` SHA-256 `87FC5C6015FB970264E719D46ADC5D7FFA0DB4AE697EE98E458DDE95CF1382F7`
  - `datatables/command/command_table_ground.iff` SHA-256 `54A0F0AEF774B7344C9034C12321F9CBE4D9FE1F35D14FC5E13A6E2D07ACD497`
- Previous executable and command table are recoverable under `E:\SWGSource Client v3.0\_codex_backups\atmo-enter-space-20261206-0010`.
- Current installed-client result: all Tatooine-12 behavior remains the regression baseline; Tatooine-13 passed the HUD, hyperspace selection, atmosphere-to-space transition, space combat, return travel, and normal Mos Eisley landing flow.

Every client build must record its `client-tools` commit, `client-assets` commit, build date, executable identity, installation state, and corresponding server image before testing.

### Multiserver-22 Deployment Procedure

Run this only after the ten-planet sweep and after preserving the current full-world image and database state.

1. Build a server candidate using source `fd9e100e` and the otherwise current deployed component revisions. Do not rebuild the client.
2. Create a temporary Corellia-focused configuration candidate that starts Corellia plus required login, connection, chat, database, and `space_corellia` services; leave the normal full-world configuration unchanged for rollback.
3. In that candidate set `loadWholePlanet=0`, `loadWholePlanetMultiserver=1`, and `maxGameServers=2` under `[PlanetServer]`.
4. Include both `nodes.cfg` and `multiserver.cfg` from `servercommon.cfg`: `nodes.cfg` declares `node0`, while `multiserver.cfg` supplies the preload-number placement rules.
5. Confirm startup creates exactly two Corellia `SwgGameServer` processes with preload numbers 1 and 2 after the preload table's server IDs are reduced by `maxGameServers=2`.
6. Use the Coronet-to-wilderness route for repeated boundary crossings and correlate each crossing with the `atmospheric_flight` authority release/acquire records.
7. Restore the normal full-world configuration after the test, regardless of result. Retain the two-server candidate and logs until the result is recorded.

## Established Findings

- Atmospheric flight shipped on live in Game Update 21 on September 15, 2011, not in 2009 or 2010. The final target includes the GU21 hotfix series and GU22 changes made before shutdown.
- The original final client archives at `E:\SWGSource Client v3.0` are the primary implementation artifact. `hotfix_59_shared_00.tre` contains the original atmospheric command list, including `inviteShip` and `landShip`.
- Live supported the original ten ground planets. The current administrator-only implementation allowlist contains Corellia, Tatooine, Naboo, Rori, Talus, Dantooine, Lok, Dathomir, Endor, and Yavin 4; Kashyyyk and Mustafar remain excluded.
- Live explicitly supported POB ships, passengers, and gunners through `/inviteShip`, `/escapePod`, the escape hatch, and `/kickFromShip`; POB restoration is a later compatibility phase rather than a speculative extension.
- Live launch was initiated from the ship control device or toolbar. `Land Ship` and `/landShip` immediately stored the ship rather than creating a persistent grounded state.
- Above 6000 meters, live exposed the existing `ENTER SPACE` HUD button and a hyperspace-point selection flow.
- The shutdown-era notes and recovered client hook document atmosphere-to-space only. No live evidence has been found for space-to-atmosphere entry; that reverse transition remains excluded for vanilla fidelity.
- Hotfix 21.6 restored a shoulder-fired missile launcher for ground defense against ships. It used crafted missile packs, had a 500-meter air/ground PvP range, and was later adjusted in GU22 for armor mitigation and independent launcher cooldowns.
- Live terrain impacts caused damage proportional to ship mass and speed. Current source remnants only reflect/correct the transform; the damage rule is not present and must be reconstructed separately.
- `atmosphericFlightCollisionDamageEnabled` is a server-side, fail-closed development switch. Missing, empty, malformed, and explicit `false` values disable damage. The initial consumer scales chassis damage by current/max mass and normal impact speed/max speed, rate-limits repeat contact to 500 ms, and stops at 1 HP until the combat phase defines atmospheric destruction/ejection.
- The baseline `logoutServer` command explicitly disallows the `pilotingShip` state, so typed airborne `/logout` doing nothing is vanilla command-table behavior. The Escape menu button displayed as `Logout` uses the client's disconnect-from-cluster path. Airborne lifecycle validation must use that menu action and wait 15 seconds at character selection before reconnecting, avoiding a connection-teardown race.
- `serverdata` already contains the final atmospheric command allowlist and all ten airspace string keys. `client-assets` contains the `ENTER SPACE` HUD widget, and `client-tools` contains its dormant code hook.
- The official `dsrc:atmo` and `src:atmo` branches are old prototypes and substantially behind current masters.
- The old `dsrc` prototype's immediate pack/store landing behavior agrees with live, but its launch validation and hard-coded placement are incomplete. Its broad server collision patch remains unsuitable for direct reuse.
- The server terrain collision callback exists but is disabled on current `src/master`.
- Player ships are client-authoritative; server collision rejection can conflict with normal ship movement.
- Kuat currently runs one GameServer per ground planet with `loadWholePlanet=1`; having many planet processes is not the same as partitioning one planet across multiple GameServers. The successful Corellia, Tatooine, and Naboo tests therefore do not exercise intra-planet authority transfer.
- The native no-scene-change authority path transfers the full ship containment hierarchy, sends the client transfer before authority, restores controlled objects on the destination, and resynchronizes the player ship controller. Atmospheric flight uses this standard path rather than a custom single-server movement channel.
- Ground player-ship trigger relevance must not depend on a local `Client`: the old GameServer retains a moving proxy after handoff. Source `fd9e100e` keeps both authoritative and proxy copies in the normal ground trigger-volume lifecycle and logs authority release/acquire state for deterministic boundary validation.
- Ground scenes keep occlusion culling enabled while space scenes disable it.
- Piloting adds the ship to the client's controlled-object collection, but the source baseline's ground trigger-volume relevance filter admitted only creature templates. A player ship therefore moved without refreshing ground observations, allowing previously observed player structures to expire after `clientOutOfRangeObjectCacheTimeMs` (20 seconds). The project source branch now admits authoritative and proxy copies of player ships in ground scenes, preserving normal 3D trigger-volume and object update ranges through both flight and authority handoff.
- A contained pilot's coordinate APIs are not interchangeable: the no-coordinate waypoint path preserves the character's launch coordinate even though ship observation and movement advance normally.
- Current `serverdata` contains `datatables/command/command_table_atmospheric_flight.iff`.
- `serverdata/misc/override.cfg` is not loaded automatically; the Linux `configs` branch must include it from `servercommon.cfg` for its kill switch, planet allowlist, and launch altitude to reach Java `getConfigSetting()` calls.
- The installed `swgsource_3.0.tre` lacks `launch_ship` and `land_ship` in `space_interaction.stf`, and its ground command table lacks `landShip`; loose client overrides are sufficient and do not require an executable rebuild.
- Launch must unpack at the ground/player position before moving the active ship to the configured altitude. Unpacking directly at altitude produced an invalid initial presentation even though the database later showed the player at the intended height.
- After unpack, the ship control device no longer contains the ship object. Land resolution must use the active piloted/containing ship and validate it against the control device's persistent `ship` objvar.
- The space-HUD `Zone Map` action is intentionally gated on `Game::isSpace()` in the source baseline, so it does nothing for a contained pilot in a ground scene. The normal planet-map action also incorrectly routes any contained player to the space zone map.
- Both spherical space-radar implementations already enumerate active waypoints and accept an `allowWaypointArrow` argument, but the source baseline ignores that argument and rejects every blip beyond the configured radar range.
- The source baseline writes fictional world Y directly into the space-radar height field. Hotfix 21.6 terrain-relative elevation can be restored using the loaded `TerrainObject` height without changing HUD assets.
- Ship movement collision uses a swept `CollisionProperty` root extent, while ship projectiles use `ClientWorld::collide()` against full appearance and child-object geometry. Player houses and factories can therefore play correct weapon impact effects while still allowing the ship itself to pass through. The Tatooine-03 client candidate preserves the root test and uses the projectile geometry path only as a ground-scene fallback for registered building and installation types.

## Build and Test Matrix

| Test ID | Server image | `client-tools` | `client-assets` | Scenario | Result |
| --- | --- | --- | --- | --- | --- |
| Baseline-00 | `swg-swg:all-master-f664-e601-ddbb-final` | `94945103` source baseline | Not recorded | Atmospheric flight disabled/current production behavior | Not run |
| Corellia-01 | `swg-swg:atmo-corellia-6be1-d0b6` | `94945103` source baseline | `6236f1d5` remote-master baseline | Administrator launches a single-seat non-POB ship over open Corellia, flies, then uses `Land Ship` or `/landShip` | Build and startup passed; awaiting in-game test |
| Corellia-02 | `swg-swg:atmo-corellia-eac4-d0b6` | `94945103` source baseline | `6236f1d5` remote-master baseline | Character frog assigns the test character to mastered CorSec, followed by the Corellia open-terrain launch/fly/land-store test | Build and startup passed; awaiting in-game test |
| Corellia-03 | `swg-swg:atmo-corellia-a4d5-d0b6` | `94945103` source baseline | `6236f1d5` remote-master baseline | Character frog grants station tokens, then an administrator attempts to launch a packed Vaksai on Corellia | Tokens and startup passed; launch radial absent because the serverdata override was not loaded |
| Corellia-04 | `swg-swg:atmo-corellia-a4d5-c59e-d0b6` | `94945103` source baseline | `6236f1d5` remote-master baseline | Administrator launches the same correctly owned and packed Vaksai after wiring the runtime override, then flies and uses `Land Ship` | Launch succeeded and database position confirmed Y=128, but the client showed raw `space/space_interaction:[launch_ship]`, no land radial, rejected `/landShip`, and rendered no distinguishable terrain/buildings |
| Corellia-05 | `swg-swg:atmo-corellia-6038-c59e-d0b6` | Existing installed executable; unchanged | `00f542c6` loose overrides | Retest the same Vaksai with ground-first unpack, robust active-ship landing, readable radials, and client-recognized `/landShip` | Launch/fly/land-store passed. Coronet buildings and low-altitude NPCs rendered. Terrain/building collision, planet map routing, long-range waypoint guidance, and terrain-relative elevation failed |
| Corellia-06 | `swg-swg:atmo-corellia-6038-c59e-d0b6` | `46743ef8b`; installed executable SHA-256 `73123796...05B1` | `00f542c6` loose overrides | Validate live planet map routing, active waypoint guidance beyond 2,048 meters, terrain-relative elevation, and existing Ship Autolevel behavior | Passed. Map and Ctrl+V worked; distant waypoints rendered; elevation tracked terrain; autolevel engaged after ten seconds; NPCs and landing cleanup remained correct |
| Corellia-07 | `swg-swg:atmo-corellia-6038-c59e-d0b6` | `2c1db0db8`; installed executable SHA-256 `7553DB02...F44F456` | `00f542c6` loose overrides | At low speed over open Corellia, test the existing client terrain response without enabling server correction | Passed; ground collision works |
| Corellia-08 | Undeployed `swg-swg:atmo-corellia-6f99-c59e-546f` | `2c1db0db8` | `00f542c6` loose overrides | Compile and inspect the default-off atmospheric collision-damage configuration seam | Build passed; setting is present as `false`, accessor compiled, running server unchanged |
| Corellia-09 | `swg-swg:atmo-corellia-6038-c59e-d0b6` | `65c55b6a6`; installed executable SHA-256 `2FC5B6D7...EC64A3F` | `00f542c6` loose overrides | Test client-only collision against a large municipal or portallized building and several ordinary buildings while preserving terrain collision | Passed; Pilots Guild Hall and several other buildings collided, terrain still worked, and occasional minor partial clipping was accepted |
| Tatooine-01 | `swg-swg:atmo-corellia-tatooine-6f99-c59e-fbb8` | `65c55b6a6`; installed executable SHA-256 `2FC5B6D7...EC64A3F` | `00f542c6` loose overrides | Enable Tatooine and test a player house, wearables factory installation, terrain collision, launch, and land/store | Launch/land worked; the house and factory disappeared after the cache delay while airborne and collision could not be validated reliably (AF-013) |
| Tatooine-02 | `swg-swg:atmo-observation-b2a7-6f99-c59e-fbb8` | `65c55b6a6`; installed executable SHA-256 `2FC5B6D7...EC64A3F` | `00f542c6` loose overrides | Hover over the player house and wearables factory for 45–60 seconds, rotate without thrust, then test collision and weapon impacts | Observation passed: both structures remained visible. Movement collision failed against both; weapon fire struck them and played sound/visual effects |
| Tatooine-03 | `swg-swg:atmo-observation-b2a7-6f99-c59e-fbb8` | `59156b1a3`; installed executable SHA-256 `6C3EF975...76718F3` | `00f542c6` loose overrides | Test appearance/child-geometry fallback against the player house, clothing factory, representative civic buildings, and a building-class garden; regress ordinary buildings and terrain | Civic structures collided; decorative geometry could partly clip. The house, factory, and other player structures disappeared after roughly ten seconds, did not return on close approach, and returned after landing, so their collision remains unverified |
| Tatooine-04 | `swg-swg:atmo-observer-log-e773` | `59156b1a3`; installed executable SHA-256 `6C3EF975...76718F3` | `00f542c6` loose overrides | Compare translated flight with a stationary launch held above visible player structures, then land after expiration | Diagnosed: translated flight entered 13 structure volumes; stationary flight entered only ship/pilot volumes, structures vanished after about 11 seconds, and landing restored them |
| Tatooine-05 | `swg-swg:atmo-observation-seed-df312-b769` | `59156b1a3`; installed executable SHA-256 `6C3EF975...76718F3` | `00f542c6` loose overrides | Launch above visible player structures, pitch down without translating, wait at least 30 seconds, then verify visibility, relaunch, and test house/factory collision | Stationary visibility passed for two minutes; large-house collision failed, then building appearances vanished while signs and the shuttle remained |
| Tatooine-06 | `swg-swg:atmo-observation-seed-df312-b769` | `68844a58c`; installed executable SHA-256 `348013C4...AA76743` | `00f542c6` loose overrides | Validate stationary visibility, direct house/factory collision, world-cell portal containment, ship-centered streaming, civic and terrain regression, then land/relaunch | Failed: player structures vanished; installed client hash matched the candidate, and stale server trigger membership prevented relaunch observations |
| Tatooine-07 | `swg-swg:atmo-trigger-lifecycle-345a-b769` | `68844a58c`; installed executable SHA-256 `348013C4...AA76743` | `00f542c6` loose overrides | Launch, wait two minutes, land/relaunch, repeat after reconnect, then test direct house/factory collision and out-and-back visibility | Structure visibility, collision, and relaunch passed. Airborne Escape-menu Logout failed: reconnecting after a 15-second wait returned the character to the active ship |
| Tatooine-08 | `swg-swg:atmo-immediate-logout-1ca7-345a-b769` | `68844a58c`; installed executable SHA-256 `348013C4...AA76743` | `00f542c6` loose overrides | Validate `OnImmediateLogout` land/store, reconnect containment, absence of duplicate ships, relaunch, and structure regression | Passed: airborne Escape-menu Logout stored the ship and reconnect returned the character to the ground; server remained stable |
| Tatooine-09 | `swg-swg:atmo-waypoint-c658-345a-b769` | `68844a58c`; installed executable SHA-256 `348013C4...AA76743` | `00f542c6` loose overrides | Fly away from launch, create name-only current-position waypoints at two locations, regress explicit coordinates and ground waypoints, then land and reconnect | Passed; current-position waypoints followed the atmospheric ship, including forms with and without an explicit Y coordinate |
| Tatooine-10 | `swg-swg:atmo-radial-3e6d-345a-b769` | `68844a58c`; installed executable SHA-256 `348013C4...AA76743` | `00f542c6` loose overrides | Open the SCD radial, launch, immediately reopen it and verify only `Land Ship`; land, immediately reopen it and verify only `Launch Ship`; repeat once without closing the datapad | Passed; stale launch/land entries no longer remain after transitions |
| Tatooine-11 | `swg-swg:atmo-damage-a0e7-3e6d-b769` | `8353563eb`; uninstalled candidate SHA-256 `0CE9F6A7...1DBD8D64` | `00f542c6` loose overrides | With damage still disabled, regress terrain/building collision and verify chassis HP is unchanged; only after a deliberate config-enable deployment, repeat low/medium/high-speed impacts and verify mass/speed scaling and the 1 HP floor | Full client/server builds and default-off deployment passed; client installation and both runtime stages pending |
| Tatooine-12 | `swg-swg:atmo-collision-damage-enabled-2308-3e6d-b769`, then restored to `swg-swg:atmo-collision-auth-2308-3e6d-b769` | `94dd98286`; installed SHA-256 `0E69F7EC...FB2A8728` | `00f542c6` loose overrides | Regress client authorization with damage disabled, then enable damage temporarily and verify terrain/building self-damage, unaffected structures/shields/armor, the 1 HP floor, landing, reconnect persistence, and repair | Passed: no disconnect; only fighter chassis changed, structures retained condition, damage stopped at 1 HP, landing/reconnect persisted the ship, repair worked with normal decay, and Kuat remained stable. Default-off image restored |
| Tatooine-13 | `swg-swg:atmo-enter-space-0f3c-2308-b769` | `061820d0f`; installed SHA-256 `0264814E...E9E7527D` | `badabdbfc` loose overrides | Confirm `ENTER SPACE` is hidden below 6,000 world-Y and appears at/above it; select a valid point, enter space, fight, return to Tatooine, and land normally | Passed: atmosphere-to-space transition retained the fighter, space combat worked, an NPC ship was destroyed, ordinary return travel worked, and the ship landed at Mos Eisley |
| Naboo-14 | `swg-swg:atmo-ten-planets-10c8-0f3c-2308` | `061820d0f`; installed SHA-256 `0264814E...E9E7527D` | `badabdbfc` loose overrides | Launch, fly, collide with terrain/buildings, and land/store at Theed | Passed; Theed terrain and building validation completed successfully |
| Rori-15 | `swg-swg:atmo-ten-planets-10c8-0f3c-2308` | `061820d0f`; installed SHA-256 `0264814E...E9E7527D` | `badabdbfc` loose overrides | Launch, fly, validate terrain/buildings, and land/store on Rori | Passed |
| Talus-16 | `swg-swg:atmo-ten-planets-10c8-0f3c-2308` | `061820d0f`; installed SHA-256 `0264814E...E9E7527D` | `badabdbfc` loose overrides | Launch, fly, validate terrain/buildings, and land/store at Dearic | Passed |
| Dantooine-17 | `swg-swg:atmo-ten-planets-10c8-0f3c-2308` | `061820d0f`; installed SHA-256 `0264814E...E9E7527D` | `badabdbfc` loose overrides | Validate basic flight, collision, navigation, landing/store, and space launch on Dantooine | Passed |
| Lok-18 | `swg-swg:atmo-ten-planets-10c8-0f3c-2308` | `061820d0f`; installed SHA-256 `0264814E...E9E7527D` | `badabdbfc` loose overrides | Validate basic flight, collision, navigation, landing/store, and space launch on Lok | Passed |
| Dathomir-19 | `swg-swg:atmo-ten-planets-10c8-0f3c-2308` | `061820d0f`; installed SHA-256 `0264814E...E9E7527D` | `badabdbfc` loose overrides | Validate basic flight, collision, navigation, landing/store, and space launch on Dathomir | Passed |
| Endor-20 | `swg-swg:atmo-ten-planets-10c8-0f3c-2308` | `061820d0f`; installed SHA-256 `0264814E...E9E7527D` | `badabdbfc` loose overrides | Validate basic flight, collision, navigation, landing/store, and space launch on Endor | Passed |
| Yavin4-21 | `swg-swg:atmo-ten-planets-10c8-0f3c-2308` | `061820d0f`; installed SHA-256 `0264814E...E9E7527D` | `badabdbfc` loose overrides | Validate basic flight, collision, navigation, landing/store, and space launch on Yavin 4 | Passed |
| Multiserver-22 | `swg-swg:atmo-multiserver-corellia2-fd9e-2e92` | `061820d0f`; no client rebuild | `badabdbfc` loose overrides | On a two-GameServer Corellia test deployment, repeatedly cross the Coronet/wilderness authority boundary and validate streaming, collision, landing, reconnect, and `ENTER SPACE` | Failed first boundary crossing: client lost ship control/HUD and rendered pilot airborne; server processes stayed healthy, but ship `1864568314` entered trigger volumes while not in world on both copies. Corrective server candidate in progress |
| Planets-01 | `swg-swg:atmo-ten-planets-10c8-0f3c-2308` | `061820d0f`; installed SHA-256 `0264814E...E9E7527D` | `badabdbfc` loose overrides | Enable Naboo, Rori, Talus, Dantooine, Lok, Dathomir, Endor, and Yavin 4 in one configuration layer; then validate each planet independently | Passed on all ten original live planets; basic flight, collision, navigation, landing/store, and atmosphere-to-space launch remained functional |

Add one row per meaningful server deployment or manually installed client executable. Do not overwrite prior results.

## Gameplay Findings

| ID | Finding | Status |
| --- | --- | --- |
| AF-001 | Ship passes through planetary terrain | Resolved and validated in Corellia-07 |
| AF-002 | Ship passes through Coronet buildings | Resolved and validated in Corellia-09; minor partial clipping remains acceptable |
| AF-003 | Ground NPCs appeared to vanish on one low approach | Intermittent; not reproduced at approximately `-167, 41, -5002` or after leaving and returning |
| AF-004 | Atmospheric `Zone Map` does nothing | Resolved and validated in Corellia-06 |
| AF-005 | No dependable visual horizon | Vanilla behavior retained; artificial horizon is out of scope, and terrain-relative elevation plus autolevel provide the live instruments |
| AF-006 | Radar height is raw world Y rather than elevation above terrain | Resolved and validated in Corellia-06; negative values correctly identify flight below terrain |
| AF-007 | Coronet building disappearance distance is unknown | Measurement pending after navigation is restored |
| AF-008 | No usable long-range planetary waypoint guidance | Resolved and validated in Corellia-06 beyond 3,300 meters |
| AF-009 | Persistent roll makes low-altitude flight difficult | Existing ten-second Ship Autolevel validated in Corellia-06 |
| AF-010 | Atmospheric ships cannot engage ground targets | Expected in the first slice; air-to-ground combat remains deferred |
| AF-011 | Airborne `/waypoint name` uses the contained character's stale launch coordinate | Resolved and validated in Tatooine-09 by DSRC `c65802b56`; current-position fallbacks use the active atmospheric ship while explicit and ordinary ground waypoints remain unchanged |
| AF-012 | The SCD can retain stale `Launch Ship` after launch or stale `Land Ship` after landing | Resolved and validated by dirtying the SCD menu after successful transitions |
| AF-013 | Tatooine player structures disappear together after a delay while hovering or rotating, do not recreate on close approach, and return only after landing | Resolved; stationary visibility passed in Tatooine-05 and the complete relaunch/out-and-back lifecycle passed in Tatooine-07 |
| AF-014 | Ship passes through a visible player house and wearables factory even though weapon fire strikes both and plays impact effects | Resolved and validated in Tatooine-07 with client `68844a58c`; minor partial clipping is accepted |
| AF-015 | After landing and relaunching, building appearances vanish while independent signs and the shuttle remain | Resolved and validated in Tatooine-07 by server trigger-lifecycle commit `345a39bf`; distant structures recreate normally on approach |
| AF-016 | Escape-menu Logout while airborne leaves the character in the active ship after reconnect | Resolved and validated in Tatooine-08 by DSRC `1ca7a278e` |
| AF-017 | Live-style mass/speed collision damage was absent | Resolved and validated in Tatooine-12. Client `94dd98286` limits reports to terrain/structures; server `2308e206` authorizes only the controlled active non-POB fighter. Enabled testing confirmed chassis-only damage, no struck-object damage, shield/armor bypass, and the 1 HP development floor; the runtime default remains off |
| AF-018 | The dormant live `ENTER SPACE` HUD and atmosphere-to-space transition were unavailable | Resolved and validated in Tatooine-13. Client `061820d0f` exposes the button at 6,000 world-Y and reuses the hyperspace map; DSRC `0f3caf467` validates the active owned non-POB fighter, administrator gate, planet, altitude, and destination before transitioning |

## Risks and Blockers

- Client builds support only Release/Win32 and executable installation must remain deliberate and independently fingerprinted.
- Builds and deployments run on Kuat through the dedicated SSH key; the Windows workstation still has no Java, Ant, or active Docker engine.
- Most auxiliary projects in `client-tools` do not compile and are outside the supported build path.
- Server collision can remain active after the client stops rendering an object, making an observation defect appear to be purely graphical.
- Broad collision registration or forced chunk collision may reproduce the original pinball behavior.
- Forced object recreation may mask the root observation problem and should be used only as an instrumented experiment.
- Ground trigger relevance and its stationary membership seed remain limited to a client-controlled player ship in a ground scene. Ship membership tracking itself mirrors the existing creature lifecycle for every trigger a ship legitimately enters; regress normal ground players, AI ships, and space flight.

## Activity Log

### 2026-12-03

- Selected Corellia and Coronet for the first atmospheric-flight slice.
- Confirmed the five repository responsibilities and the manual client Release-build constraint.
- Verified local `dsrc`, `src`, `serverdata`, and `client-tools` masters against their remote heads.
- Identified `client-assets` as clean but on the unrelated `feature/crafting-qa-frog` branch.
- Captured Kuat's running image and component revisions.
- Created and published the `swg-main` branch `feature/atmospheric-flight-corellia`.
- Added `GOALS.md` and `STATUS.md`.
- Reconstructed the final live feature specification from GU21 through GU22 and located the original final client patch archives.
- Corrected the project goal from physical touchdown to the live land/store lifecycle.
- Created and published `feature/atmospheric-flight-corellia` in `dsrc` and `serverdata`.
- Added an administrator-only, Corellia-only launch/fly/store slice with a server kill switch, planet allowlist, configurable launch altitude, and `/landShip` command hook.
- Deferred server collision and client changes until the baseline flight and observation behavior can be measured.
- Built `swg-swg:atmo-corellia-6be1-d0b6` on Kuat. The Release C++ server, chat server, 5,697 Java sources, command datatables, MIFs, TPFs, and generated templates all compiled successfully.
- Verified the built image contains `atmospheric_flight.class`, both compiled copies of `command_table_ground.iff`, the Corellia-only enablement configuration, and the exact project component revisions.
- Deployed the image through Kuat's existing candidate-image Compose overlay. The prior server image and Oracle data volume were preserved for rollback.
- Confirmed the database remained at schema version 272, Corellia's PlanetServer and GameServer joined the cluster, and the new SWG container remained healthy with zero restarts during startup validation.

### 2026-12-04

- Replaced the character frog's generic Imperial, Rebel, and Neutral master-pilot choices with all nine named JTL squadrons plus `Revoke Pilot`.
- Mapped each choice to its existing faction skill prefix and `space_flags` track, with Freelance CorSec first for the Atmospheric Flight test character.
- Set the squadron track before granting novice-to-master pilot skills so master-skill processing has the correct squadron context.
- Updated pilot revocation and switching to remove stale squadron-track membership while preserving earned badges.
- Built and deployed `swg-swg:atmo-corellia-eac4-d0b6`; all 5,697 Java sources and the complete content pipeline compiled successfully.
- Confirmed the database remained at schema version 272 and the cluster became ready for players with zero container restarts.
- Added separate `Rebel Station Battle Tokens` and `Imperial Station Battle Tokens` entries to the frog's Development Testing menu.
- Each station-token choice grants 1,000 tokens as two 500-count static-item stacks, respecting the existing static-item charge limit; also corrected the menu-index upper-bound check.
- Built and deployed `swg-swg:atmo-corellia-a4d5-d0b6`; the Release C++ server, chat server, all 5,697 Java sources, and the complete content pipeline compiled successfully.
- Verified the compiled frog contains both menu labels and static-item IDs. Kuat reached `Cluster swg is ready for players` with Oracle healthy, zero SWG container restarts, and no fatal startup errors; the previous images remain available for rollback.
- Investigated the missing `Launch Ship` radial in game. Database inspection confirmed the Vaksai was correctly owned by Liandra Rayne, packed under its control device, on Corellia, and had no interior; the defect was not player or ship state.
- Found that `serverdata/misc/override.cfg` existed in the image but was never included by the Linux server configuration, leaving atmospheric flight disabled at runtime.
- Created and published the matching `configs` project branch at `c59e9c0`, loading the serverdata override after all other Linux server includes, and updated the cross-repository selector.
- Extended Kuat's preserved Docker build helper with an explicit configs-branch build argument and built `swg-swg:atmo-corellia-a4d5-c59e-d0b6` from the exact configs, DSRC, serverdata, and server C++ revisions recorded above.
- Verified the runtime include and Corellia settings in the image, then deployed it with the previous image retained. Database schema 272 remained current; Oracle stayed healthy; the cluster became ready for players with zero SWG container restarts and no fatal startup errors.
- Ran Corellia-04. Launch became available and moved Liandra Rayne to Y=128, confirming the configured altitude was applied, but terrain/buildings were not visually distinguishable and landing was blocked by missing client strings/command data plus active-ship lookup after unpack.
- Changed launch sequencing to unpack at the player's ground position before moving the piloted ship to altitude, and made land resolution fall back from `getPilotedShip()` to the containing atmospheric ship.
- Moved the land radial outside the packed-ship-only menu block and validated the active ship against the control device's persistent `ship` objvar; both the radial and `/landShip` now share the same owner/pilot checks and pack/store path.
- Created and published `client-assets` branch `feature/atmospheric-flight-corellia`. Preserved all 368 installed STF entries, added IDs 372/373 for `Launch Ship` and `Land Ship`, and added the nine-row ground command table containing `landShip`.
- Installed both client assets as loose overrides under `E:\SWGSource Client v3.0`; decoded their semantics and verified their installed SHA-256 hashes without rebuilding or replacing `SwgClient_r.exe`.
- Built and deployed `swg-swg:atmo-corellia-6038-c59e-d0b6`. All server, Java, and content compilers passed; the cluster became ready for players with schema 272, Oracle healthy, and zero SWG container restarts. The Corellia-04 image remains the immediate rollback target.
- Ran Corellia-05. Launch, controlled atmospheric flight, and both land/store paths worked. Coronet buildings and low-altitude NPCs rendered, including after leaving and returning, but the ship passed through terrain and buildings.
- Confirmed the atmospheric `Zone Map` entry did nothing, active planetary navigation markers were unusable, the radar height remained raw world Y, and persistent roll made low-altitude testing difficult. Logged AF-001 through AF-010 in the gameplay findings table.
- Created and published `client-tools:feature/atmospheric-flight-corellia` at `46743ef8b`. The change routes both map actions to the planetary map for a contained pilot in a ground scene, keeps active planetary waypoints visible beyond the space-radar range, and displays elevation above loaded terrain. Normal space map and radar behavior are unchanged.
- Verified the existing Ship Autolevel preference and ten-second neutral-control roll-level path are present; no speculative artificial horizon or control changes were added. Corellia-06 now awaits Russ's manual Release client build and installation.
- Built and installed the `46743ef8b` Release client, recorded its executable identity, and ran Corellia-06. Planet map routing, Ctrl+V, long-range waypoint blips, terrain-relative elevation, and Ship Autolevel passed.
- Confirmed the character remains contained in the piloted ship, landing restores normal player state, nearby NPCs remain observable and interactive, and Coronet region messages follow flight. Source inspection confirmed ground observation tracks the added controlled ship rather than remaining at launch.
- Logged AF-011 after `/waypoint Test` created an airborne waypoint at the stale launch coordinate. Explicit `/waypoint x z name` and `/waypoint x y z name` forms correctly created markers at the ship.
- Published `client-tools` commit `2c1db0db8` for Corellia-07. It enables the existing client terrain-collision callback for the locally piloted ship only in a ground scene; server correction, collision damage, and building collision remain unchanged.

### 2026-12-05

- Ran Corellia-07 and confirmed ground collision works with the client-only terrain response. Recorded the installed executable identity for `2c1db0db8`; the running server image remained unchanged.
- Confirmed the original GU21 rule: terrain impacts damage the ship in proportion to current mass and speed.
- Published DSRC `6f994f0b7` with `atmospheric_flight.isCollisionDamageEnabled()` and serverdata `546fb98d4` with `atmosphericFlightCollisionDamageEnabled=false`. The accessor enables only for the literal value `true`.
- Built undeployed candidate `swg-swg:atmo-corellia-6f99-c59e-546f` on Kuat. Full Release server/chat compilation, all Java and content stages, and template processing passed; image inspection confirmed the disabled setting and compiled `atmospheric_flight.class`.
- Published client-tools `65c55b6a6` for Corellia-09. It registers the locally piloted fighter for the exact building, municipal/player/factional building, and factory/generator/harvester/turret/minefield installation object types, reusing the existing swept client ship/object collision response. Generic statics, server collision, portal experiments, and damage remain unchanged.
- Built and installed the `65c55b6a6` Release client. Corellia-09 passed against the Pilots Guild Hall and several other buildings while preserving terrain collision; occasional minor partial clipping was accepted.
- Published serverdata `fbb8edbce`, extending the administrator-only planet allowlist from Corellia to `corellia,tatooine` while retaining the 100-meter launch offset and disabled collision damage.
- Built and deployed `swg-swg:atmo-corellia-tatooine-6f99-c59e-fbb8` on Kuat. The 64-bit Release server, chat server, all 5,697 Java sources, datatables, MIFs, TPFs, and templates compiled successfully. Image inspection confirmed the exact component revisions, both enabled planets, disabled damage, and compiled atmospheric-flight class.
- Deployment preserved the existing Oracle container and data volume. Schema 272 remained current, the cluster became ready for players, and the new SWG container remained at zero restarts. The prior Corellia image remains the immediate rollback target.
- Ran the first Tatooine player-structure test. The house and wearables factory disappeared together after the client cache delay even while the ship hovered and merely pitched, yawed, or rolled; landing recreated both objects. The installation could trigger the disappearance by itself.
- Traced the behavior to `ServerWorld::isRelevantToTriggerVolumes()`: piloting correctly added the ship as a client-controlled object, but the ground relevance filter admitted only creature templates. The structures therefore remained from the pilot's launch-area observation until the 20-second out-of-range object cache expired.
- Created and published the `src` project branch at `b2a7fd978`. In a ground scene, the relevance filter now also admits a player ship that has a controlling client, allowing the existing trigger-volume and `ObserveTracker` paths to follow atmospheric movement without flattening altitude or broadening all ship/object observation. Observer-gated ship enter/exit diagnostics were added to `NetworkTriggerVolume`.
- Updated and published the `swg-main` component selector at `315be603` so Docker builds use the project `src` branch.
- Built `swg-swg:atmo-observation-b2a7-6f99-c59e-fbb8` from the exact project revisions. The modified C++ files compiled, `SwgGameServer` linked, chat and all 5,697 Java sources compiled, and the full datatable/MIF/TPF/template pipeline completed successfully.
- Deployed the observation candidate on Kuat with the existing Oracle container and data volume preserved. Oracle remained healthy, the cluster reported ready for players, the SWG container had zero restarts, and no fatal startup errors appeared. The prior Tatooine image remains the immediate rollback target.
- Ran Tatooine-02. The house and wearables factory remained visible while the ship hovered and rotated, validating the server observation fix. The ship still passed through both structures, while its weapon projectiles struck them and played sound and visual impact effects. Minor clipping against ordinary buildings remained acceptable.
- Traced the collision split to two client paths: swept ship movement intersects the target's root `CollisionProperty` extent, while ship projectiles call `ClientWorld::collide()` against full appearance and child-object geometry.
- Published client-tools `59156b1a3`. Registered building and installation categories keep the original root-extent response first; when it misses in a ground scene, the locally piloted fighter now tests the same full appearance and child geometry used by ship projectiles. Normal space collision and unrelated tangible objects are unchanged.
- Rebuilt the complete `clientGame` Release library successfully with the modified collision source, then rebuilt and linked `SwgClient_r.exe` successfully. The resulting 29,017,088-byte candidate has SHA-256 `6C3EF9752977F558C2ABAD3A197BE01408C8C10FE1CE453639C03160576718F3` and awaits manual installation for Tatooine-03.
- Installed the `59156b1a3` executable and ran Tatooine-03. Tested civic structures collided and decorative geometry partly clipped as expected, but the house, factory, and other player structures disappeared after roughly ten seconds, did not return on close approach, and returned only after landing. AF-013 was reopened and player-structure collision remains unverified.
- Published serverdata `e7736304f` with temporary `logObservers=true`. Built the configuration-only diagnostic image `swg-swg:atmo-observer-log-e773` over the exact prior binaries, gracefully saved and stopped only SWG, and backed up the chat database and shutdown log under `/opt/swg/backups/atmo-observer-log-20261205-142642`.
- Deployed the diagnostic image with ports and persistent mounts unchanged. The cluster reached ready with zero SWG restarts; Oracle remained healthy with zero restarts. The exact prior image is tagged `swg-swg:rollback-pre-observer-log-20261205` for restoration after the short Tatooine-04 capture.
- Captured both diagnostic paths. A translated flight entered 13 nearby structure trigger volumes with no exits, while the failing stationary launch entered only the ship's and pilot's volumes; buildings vanished after about 11 seconds and landing restored them. Archived full and filtered logs under `/opt/swg/backups/atmo-observer-log-20261205-142642` with checksums.
- Published `src` `df312a202`. `Client::addControlledObject()` now performs a zero-distance `ServerWorld::moveObject()` after attaching a client to a player ship in a ground scene, seeding trigger membership even when the pilot only pitches, yaws, or rolls.
- Published serverdata `b769f1270`, removing temporary `logObservers=true` while retaining Corellia/Tatooine enablement, 100-meter launch altitude, and collision damage disabled.
- Built `swg-swg:atmo-observation-seed-df312-b769`. Release server/chat, all 5,697 Java sources, datatables, MIFs, TPFs, templates, and CRC processing passed. The generated template catalog exactly matches the prior image.
- Gracefully saved and stopped only SWG in 50 seconds, backed up the chat database and shutdown log under `/opt/swg/backups/atmo-observation-seed-20261205-1502`, and verified SQLite integrity `ok`.
- Deployed the stationary-membership candidate with ports and persistent mounts unchanged. The cluster reported ready for players with zero SWG restarts; Oracle remained healthy with zero restarts, and the focused startup-error scan was empty. The exact prior image remains tagged `swg-swg:rollback-pre-observation-seed-20261205`.
- Ran Tatooine-05. Structures remained visible for two stationary minutes, validating the initial observation seed. After landing and relaunching, the ship passed through the large house and building appearances vanished while signs and the shuttle remained.
- Inspected the live trigger trace. The ship entered the house, factory, and civic network volumes and no structure-volume exits accompanied the disappearance, proving that the server continued observing them.
- Published client-tools `68844a58c`. Atmospheric player-ship transforms now suppress ground portal transitions and restore the world cell, ground snapshot/buildout streaming follows the ship, and a no-hit structure sweep uses polygon/child geometry without depending on the target's root collision broad phase.
- Built `clientGame` Release/Win32 successfully, then linked an isolated Release `SwgClient_r.exe` successfully. The 29,019,136-byte candidate has SHA-256 `348013C4E3FE137C21C0ABAE10CB89030618B6C5132BBCABE9B680171AA76743` and awaits installation for Tatooine-06.
- Installed client `68844a58c` and ran Tatooine-06. Structures still vanished, ruling out an obsolete executable; the installed and candidate SHA-256 hashes matched exactly.
- Diagnosed the relaunch-only failure in the server lifecycle. `ShipObject` inherited base trigger callbacks that warned but did not retain entered volumes, while world removal and observation replay both depend on `getTriggerVolumeEntered()`. The prior server therefore left the ship stale inside structure volumes and suppressed later enter events.
- Published `src` `345a39bf`. Ships now record trigger-volume entries and exits, expose the set to existing cleanup/replay code, and perform the same destructor safety cleanup used by creatures. Ground observation eligibility remains limited to client-controlled player ships.
- Built `swg-swg:atmo-trigger-lifecycle-345a-b769` on Kuat. Release server/chat, all 5,697 Java sources, datatables, MIFs, TPFs, templates, and CRC processing passed; the generated object-template catalog is byte-identical to the running predecessor.
- Preserved the prior image as `swg-swg:rollback-pre-trigger-lifecycle-20261205` and backed up the integrity-checked chat database and pre-deployment log under `/opt/swg/backups/atmo-trigger-lifecycle-20261205-1549`.
- Gracefully saved and stopped only SWG in 42 seconds, then deployed the lifecycle candidate. The cluster reached ready with schema 272, zero SWG restarts, an empty focused startup-error scan, all ports and mounts unchanged, and the existing Oracle container healthy with zero restarts.
- Ran the visibility, collision, and out-and-back portions of Tatooine-07. The large house collided with only accepted minor clipping; the wearables factory culled at distance and recreated on approach; player structures no longer remained missing after the relaunch lifecycle.
- Confirmed airborne `/logout` is rejected by the baseline command table because `logoutServer` disallows `pilotingShip`. Preserved that vanilla behavior. The Escape menu presents its disconnect-from-cluster action as `Logout`; after an immediate reconnect retained the airborne session, the remaining Tatooine-07 test now waits 15 seconds at character selection before reconnecting and relaunching.
- Repeated the airborne Escape-menu Logout with a 15-second character-selection wait. Reconnecting still returned the character to the active atmospheric ship, failing Tatooine-07 and opening AF-016.
- Published DSRC `1ca7a278e`. `OnImmediateLogout` now calls the existing atmospheric land/store path only for an active ship owned and piloted by the disconnecting player; ordinary space, POB, and non-owner paths are unchanged.
- Built `swg-swg:atmo-immediate-logout-1ca7-345a-b769` on Kuat. Release server/chat, all 5,697 Java sources, datatables, MIFs, TPFs, templates, and CRC processing passed; the generated object-template and quest CRC catalogs match the prior image byte-for-byte.
- Preserved the prior image as `swg-swg:rollback-pre-immediate-logout-20261205-165221` and backed up the integrity-checked chat database and shutdown log under `/opt/swg/backups/atmo-immediate-logout-20261205-165221` with verified checksums.
- Gracefully saved and stopped only SWG in 54 seconds, then deployed the immediate-logout candidate. Schema 272 remained current, the cluster reached ready with zero SWG restarts, Oracle remained healthy, both persistent mounts and all ports were unchanged, and the focused startup-error scan was empty.
- Ran Tatooine-08. Airborne Escape-menu Logout stored the active ship and reconnect returned the character to the ground; the running server remained stable with zero restarts and no focused-log errors, resolving AF-016.
- Published DSRC `c65802b56`. Both current-position waypoint fallbacks now use the active atmospheric ship's world location when present and retain the player's normal world location otherwise; explicit-coordinate and valid-target waypoint paths are unchanged.
- Built `swg-swg:atmo-waypoint-c658-345a-b769` on Kuat. Release server/chat, all 5,697 Java sources, datatables, MIFs, TPFs, templates, and CRC processing passed; image inspection confirmed the compiled waypoint helper and exact component revisions, and both generated CRC catalogs match the prior image byte-for-byte.
- Preserved the prior image as `swg-swg:rollback-pre-waypoint-20261205-172044` and backed up the integrity-checked chat database and shutdown log under `/opt/swg/backups/atmo-waypoint-20261205-172044` with verified checksums.
- Gracefully saved and stopped only SWG in 43 seconds, then deployed the waypoint candidate. Schema 272 remained current, the cluster reached ready with zero SWG restarts, Oracle remained healthy, all 12 port bindings and both persistent mounts were unchanged, and the focused startup-error scan was empty.
- Ran Tatooine-09 and confirmed current-position waypoints follow the atmospheric ship, resolving AF-011.
- Reclassified AF-012 after stale radial entries were observed on both launch and land transitions. The conditional SCD menu was not invalidated after its state changed.
- Published DSRC `3e6d0dd19`, which calls `sendDirtyObjectMenuNotification()` only after a successful launch or land transition.
- Built and deployed `swg-swg:atmo-radial-3e6d-345a-b769`. Release server/chat, all 5,697 Java sources, datatables, MIFs, TPFs, templates, and CRC processing passed. The cluster reached ready at schema 272 with zero restarts, Oracle healthy, all 12 port bindings and both mounts unchanged, and the focused startup-error scan empty.
- Preserved the prior image as `swg-swg:rollback-pre-radial-20261205-180304`; the saved shutdown completed in 41 seconds and the backup chat database, integrity result, logs, metadata, and checksums all verified.
- Published client-tools `8353563eb` and src `a0e71985` for the first default-off atmospheric collision-damage path. The client reports normal impact strength through the existing `CM_updateShipOnCollision` message; the server validates the active atmospheric objvar and configuration before applying rate-limited, mass/speed-scaled chassis damage capped at 1 HP.
- Rebuilt `clientGame` and linked `SwgClient_r.exe` in Release/Win32 successfully. The 29,019,136-byte candidate has SHA-256 `0CE9F6A798079888452A3F8F937697BB5A764944FF678C9D1FEADA5A1DBD8D64` and awaits manual installation.
- Built `swg-swg:atmo-damage-a0e7-3e6d-b769` on Kuat. Release server/chat, all 5,697 Java sources, datatables, MIFs, TPFs, templates, and CRC generation passed. Image inspection confirmed the exact component revisions and `atmosphericFlightCollisionDamageEnabled=false`; both generated CRC catalogs match the prior image byte-for-byte.
- Preserved the prior image as `swg-swg:rollback-pre-damage-20261205-183105`, backed up the integrity-checked chat database and logs under `/opt/swg/backups/atmo-damage-20261205-183105`, and verified every recorded checksum.
- Gracefully saved and stopped only SWG in 56 seconds, then deployed the damage-gated candidate. The cluster reached ready with zero SWG restarts, Oracle remained healthy with zero restarts, all ports and persistent mounts were unchanged, and the focused startup-error scan was empty.
- Confirmed the vanilla collision policy from the shutdown-era client: ordinary fighter contact is visual-only, while the live notes explicitly assign mass/speed damage to terrain impacts rather than ramming.
- Published client-tools `94dd98286`. Terrain and registered-structure collision responses may report an atmospheric impact; all ship, station, transport, asteroid, and other object collision responses remain non-damaging. The collision message remains targetless, so it cannot damage the struck structure or ship.
- Published src `820f781d`. The server now rejects collision-damage reports unless the owner is an active exact-type `GOT_ship_fighter` without a portal property, preserving the non-POB first slice.
- Rebuilt `clientGame` and linked `SwgClient_r.exe` in Release/Win32 successfully. The 29,019,136-byte candidate has SHA-256 `0E69F7ECA5E9CC9B948EFD8622418827EA4C1706BC8EAB8A83AC8810FB2A8728` and is not installed.
- Built the undeployed Kuat image `swg-swg:atmo-collision-policy-build` (`sha256:aa18c16924d30bc2d1500d7f78d6da287b0edd2e3df772065b67d772247b4489`). Release server/chat, Java, datatables, MIFs, TPFs, templates, and CRC generation all passed. The live container remained on the prior image with zero restarts.
- Verified Russ installed client `94dd98286`; `E:\SWGSource Client v3.0\SwgClient_r.exe` matches the 29,019,136-byte Release candidate with SHA-256 `0E69F7ECA5E9CC9B948EFD8622418827EA4C1706BC8EAB8A83AC8810FB2A8728`.
- Preserved the prior image as `swg-swg:rollback-pre-collision-policy-20261205-223405`, backed up the chat database and logs under `/opt/swg/backups/atmo-collision-policy-20261205-223405`, confirmed SQLite integrity `ok`, and verified every recorded checksum.
- Gracefully saved and stopped only SWG in 63 seconds, then deployed `swg-swg:atmo-collision-policy-820f-3e6d-b769`. Schema 272 remained current, the cluster reached ready with zero SWG restarts, Oracle remained healthy with zero restarts, all 12 port bindings and both persistent mounts were unchanged, the focused startup-error scan was empty, and runtime inspection confirmed collision damage remains disabled.
- Ran the first Tatooine-12 impact with damage disabled. The client immediately lost its connection while the server remained healthy; source inspection showed `CM_updateShipOnCollision` used the default disallow-from-client registration, causing the Release server's existing anti-hack path to kick the player before the collision handler ran.
- Published src `2308e206`, registering `MessageQueueUpdateShipOnCollision` with the existing allow-from-client macro. The server still requires the target to be controlled by that client before dispatch and retains all active atmospheric fighter, non-POB, rate-limit, and configuration gates.
- Built `swg-swg:atmo-collision-auth-build` (`sha256:77c3050b0163ff479d144592c1a95cd3cffa9a3172aad0a832c183ca7e546c76`) from the exact project revisions. Native server, chat, all 5,697 Java sources, datatables, MIFs, TPFs, and templates passed; object-template and quest CRC catalogs match the prior image byte-for-byte.
- Preserved the prior image as `swg-swg:rollback-pre-collision-auth-20261205-225602`, backed up the integrity-checked chat database and logs under `/opt/swg/backups/atmo-collision-auth-20261205-225602`, and verified every recorded checksum.
- Gracefully saved and stopped only SWG in 65 seconds, then deployed `swg-swg:atmo-collision-auth-2308-3e6d-b769`. Schema 272 remained current, the cluster reached ready with zero SWG restarts, Oracle remained healthy with zero restarts, all ports and mounts were unchanged, the focused startup-error scan was empty, and collision damage remains disabled.
- Created the thin temporary image `swg-swg:atmo-collision-damage-enabled-2308-3e6d-b769` (`sha256:fe960b1c72d48073c20fe014d29d6d3bf817bef22d6ae3056acc8122b9aa0455`) from the exact verified image, changing only `atmosphericFlightCollisionDamageEnabled=true` plus an audit label. Preserved the default-off base as `swg-swg:rollback-pre-collision-damage-20261205-231526` and backed up the integrity-checked database, logs, compose inputs, and deployment metadata under `/opt/swg/backups/atmo-collision-damage-enable-20261205-231526`.
- Deployed the temporary enabled image. Schema 272 remained current, the cluster reached ready with zero restarts, Oracle remained healthy, all 12 ports and both mounts were unchanged, and the focused error scan was empty.
- Completed Tatooine-12: repeated terrain and registered-building impacts damaged only the fighter chassis; buildings, shields, armor, and components remained unchanged; chassis stopped at 1 HP; the connection remained stable; landing and logout/login persistence passed; and repair worked with normal decay.
- Captured the passing-state backup under `/opt/swg/backups/atmo-collision-damage-passed-20261205-234052`, with SQLite integrity `ok` and all checksums verified, then gracefully restored `swg-swg:atmo-collision-auth-2308-3e6d-b769`. The cluster returned ready at schema 272 with zero restarts, Oracle healthy, 12 ports and both mounts unchanged, no focused startup errors, and runtime collision damage disabled.

### 2026-12-06

- Published client-tools `061820d0f`, restoring the existing `ENTER SPACE` button at or above 6,000 world-Y and routing its hyperspace-map selection to the new ground-scene command while retaining the ordinary space `hyperspace` path.
- Published DSRC `0f3caf467`. The guarded `enterSpace` path requires the enabled administrator-only atmosphere, an allowlisted ground planet, the active owned and piloted exact-type non-POB fighter, sufficient altitude, and a valid scene hyperspace point. It removes the atmospheric marker during transition, restores it if the delayed verification still finds the ship on the ground, logs begin/complete/recovery, and handles disconnects safely.
- Published client-assets `badabdbfc` with the generated 5,519-byte ground command table containing `enterSpace`; SHA-256 is `54A0F0AEF774B7344C9034C12321F9CBE4D9FE1F35D14FC5E13A6E2D07ACD497`.
- Built `SwgClient` and required dependencies successfully in Release/Win32. Installed the 29,019,648-byte `SwgClient_r.exe` with SHA-256 `0264814ECC5FDE2B5327FBB6ECD079EB553CFA4B380FC7A0077B5FB4E9E7527D` plus the matching command table. Preserved the prior installed pair under `E:\SWGSource Client v3.0\_codex_backups\atmo-enter-space-20261206-0010`.
- Built `swg-swg:atmo-enter-space-0f3c-2308-b769` (`sha256:4926e79a635bf06a2f25e2c9522faaf6bc69a09af27b4c123894d7d37c507165`) from the exact live parent and DSRC revision. Java and command-table compilation passed, and image inspection confirmed the new classes and `enterSpace` command.
- Preserved the prior image as `swg-swg:rollback-pre-enter-space-20261206-0012`, captured `/opt/swg/backups/atmo-enter-space-20261206-0012`, verified SQLite integrity and backup checksums, and completed the saved SWG-only shutdown in 41 seconds.
- Deployed the transition candidate. Schema 272 remained current, the cluster reached ready with zero SWG restarts, Oracle remained healthy with zero restarts, all 12 bindings and both mounts were unchanged, the live chat database passed integrity checking, the focused error scan was empty, and collision damage remained explicitly disabled. Tatooine-13 awaits in-game validation.
- Completed Tatooine-13. `ENTER SPACE` transitioned the atmospheric fighter into space; normal space combat worked and destroyed an NPC ship; ordinary travel returned the fighter to Tatooine; and standard landing at Mos Eisley completed successfully.
- Published serverdata `10c83c7a5`, expanding the administrator-only allowlist to all ten original live planets: Corellia, Tatooine, Naboo, Rori, Talus, Dantooine, Lok, Dathomir, Endor, and Yavin 4. Kashyyyk and Mustafar remain excluded; collision damage remains disabled.
- Built the thin configuration candidate `swg-swg:atmo-ten-planets-10c8-0f3c-2308` (`sha256:4a830258a66454c5cd06fcc70971c5c5750f87ceb085fdd2894beff31a026cc6`) directly over the exact running transition image. Its first 17 layers match the parent and its only new filesystem layer changes the allowlist; server, chat, and command-table hashes are byte-identical to the parent.
- Preserved the prior transition image as `swg-swg:rollback-pre-ten-planets-20261206-002625`, captured `/opt/swg/backups/atmo-ten-planets-20261206-002625`, verified SQLite integrity and checksums, and completed the saved SWG-only shutdown in 57 seconds.
- Deployed the ten-planet candidate. Schema 272 remained current, the cluster reached ready with zero SWG restarts, Oracle remained healthy with zero restarts, all 12 bindings and both mounts were unchanged, chat integrity passed, the focused error scan was empty, and runtime inspection confirmed the exact ten-planet allowlist with collision damage still disabled.
- Completed the Rori planet-validation slice. Talus/Dearic is next.
- Captured `/opt/swg/backups/pre-multiserver-20261206-110324` before any multiserver configuration change. Tagged the exact running image, committed the stopped container layer, completed a clean 42-second world save, verified live and copied chat databases, cold-archived the Oracle volume, archived the exchange mount, saved Compose/container/image metadata and restore notes, and verified all 26 checksummed files.
- Restarted the unchanged containers. Docker initially reversed their internal addresses when Oracle was started first; stopping both and starting SWG before Oracle restored the generated configuration's expected `swg=172.20.0.2` and `oracle=172.20.0.3` layout. The original image returned ready for players with schema 272, SWG at zero restarts, and Oracle healthy at zero restarts.
- Completed the Talus/Dearic planet-validation slice. Dantooine/Mining Outpost is next.
- Exported both 11 GB rollback tags together to `/opt/swg/backups/pre-multiserver-20261206-110324/rollback-images.tar.gz`. Shared layers compressed to 3.0 GB; the archive resides on the 2 TB KLEVV SSD while live Docker data resides on the 1 TB Kingston SSD. Compression integrity, both embedded tag names, image metadata, and all 29 backup checksums passed. The running cluster was unchanged and remained healthy with zero restarts.
- Completed Dantooine, Lok, Dathomir, Endor, and Yavin 4. The ten-planet sweep now passes basic flight, terrain and structure collision, navigation, landing/store, and atmosphere-to-space launch. Multiserver-22 is the next milestone.
- Built full-world image `swg-swg:atmo-multiserver-base-fd9e-2e92` (`sha256:98d4fe5e0d5bbee8d36e2c1d962fa2956352cebed8d8f168a02b6450128dbbfa`) from `swg-main 2e92f4e`, `src fd9e100e`, `dsrc 0f3caf467`, `serverdata 10c83c7a5`, and `configs c59e9c0`. Release native server, chat, Java, datatables, MIFs, templates, and CRC generation passed; image inspection confirmed the authority diagnostics and collision damage remained disabled.
- Derived thin test image `swg-swg:atmo-multiserver-corellia2-fd9e-2e92` (`sha256:d7e40afc85fdd22ebfea6a1cf5b5f2f5c96523ee061dc8b4f4941863b8266b3f`). Its only added filesystem layer limits active scenes to Corellia and `space_corellia`, sets `loadWholePlanet=0`, `loadWholePlanetMultiserver=1`, and `maxGameServers=2`, and includes both `nodes.cfg` and `multiserver.cfg`.
- Captured `/opt/swg/backups/multiserver-cutover-20261206-120155`, completed a clean 50-second save, and deployed the two-GameServer Corellia profile while leaving Oracle running. Schema 272 remained current; Corellia started preload numbers 1 and 2, `space_corellia` started its normal single GameServer, the cluster reached ready with zero restarts, Oracle remained healthy with zero restarts, all 12 ports and both mounts remained intact, chat integrity passed, collision damage remained disabled, and the focused startup-error scan was empty.
- Reproduced the multiserver handoff defect on the first Coronet/wilderness crossing. The client lost the Vaksai and ship HUD and displayed Liandra airborne at approximately `(-1003, 248, -4207)`. Ship `1864568314` and pilot `809005437` remained associated in the logs, while both GameServer copies warned that the ship was not in world as it was added to network trigger volumes. The containers stayed healthy with zero restarts. The corrective candidate restricts atmospheric trigger processing to in-world ship copies and records world, authority, pilot, client-control, position, and trigger state.
