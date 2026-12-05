# Atmospheric Flight Status

Last updated: 2026-12-04 (America/Chicago)

## Current Phase

**First Corellia vertical slice deployed for gameplay validation.** Administrator-only launch and live-style land/store behavior are running on Kuat from the project branches in `dsrc`, `serverdata`, and `configs`. The runtime configuration include has been corrected after the first in-game attempt showed that the launch radial was hidden because the serverdata override was not loaded. The complete C++, Java, datatable, MIF, TPF, and template build passed. No server C++, client asset, or client executable changes have been made.

Next action: run the open-terrain launch/fly/store baseline on Corellia with the existing client. Only after that succeeds should testing progress toward Coronet while recording player, ship, observer, and building object lifecycles.

## Decisions

- Corellia is the first supported planet; Coronet is the required urban stress test.
- The fidelity target is final shutdown-era live behavior: Game Update 21, hotfixes 21.1 through 21.7, and Game Update 22.
- Live `Land Ship` and `/landShip` immediately land/store the ship; a persistent physically landed ship is not a restoration goal.
- Work will start from current masters rather than from an existing atmospheric branch.
- Existing public work is reference material and will be ported only in small, reviewed units.
- The first slice is administrator-only and limited to a non-POB, single-seat fighter.
- The server must provide a kill switch and planet support must be data-driven.
- Client compilation and installation are manual Release-mode steps performed by Russ.
- The cross-repository branch name is `feature/atmospheric-flight-corellia`.
- The `swg-main` project branch selects the matching `dsrc`, `serverdata`, and `configs` branches during Ant/Docker builds; unchanged components remain on `master`.
- Component branches will be created only when that repository receives its first project change.

## Repository Snapshot

| Repository | Working location | Snapshot branch | Snapshot commit | Project branch | State |
| --- | --- | --- | --- | --- | --- |
| `swg-main` | `D:\Git Repository\swg-main` | `master` base | `7f6b77e80896f5506d39d62b050372afb2375e3e` | `feature/atmospheric-flight-corellia` at `18d53b1` plus this status update | Published; selects the matching `dsrc`, `serverdata`, and `configs` project branches |
| `dsrc` | `D:\Git Repository\dsrc` | `master` | `f6643827be1e08d7b6f9b3e5ce3081c89df1e528` | `feature/atmospheric-flight-corellia` at `a4d556fc5` | Published; Corellia flight slice, all nine named pilot-squadron choices, and both Space GCW station-token grants on the character frog |
| `src` | `D:\Git Repository\src` | `master` | `e601edfae09763c34af9c00d10ab8ef78b51299e` | Not created | Clean; matches remote `master` |
| `serverdata` | `D:\Git Repository\serverdata` | `master` | `ddbb7881c1d11bd432d8402c9e80503088392477` | `feature/atmospheric-flight-corellia` at `d0b6023` | Published; kill switch enabled for administrator testing on Corellia with a 100-meter launch offset |
| `configs` | `D:\Git Repository\configs` | `master` | `4c5a76261b6dcb20a9f2e5b68e8a60404162adb9` | `feature/atmospheric-flight-corellia` at `c59e9c0` | Published; Linux server configuration loads the serverdata runtime override last |
| `client-assets` | `D:\Git Repository\client-assets` | `feature/crafting-qa-frog` | `33a83e3afe13e8c81e8acf1f297a2670966ddc58` | Not created | Clean; unrelated branch. Start project work from remote `master` at `6236f1d5335be0e448bf56310acbc756077a144e` after re-verification |
| `client-tools` | `E:\SWG Source Client Source Code\client-tools` | `master` | `949451032647e45e42c3aaef3f41b132c8af36e3` | Not created | Clean; matches remote `master` |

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
- Running image: `swg-swg:atmo-corellia-a4d5-c59e-d0b6`
- Image ID: `sha256:6054176d67541692588505bf5a358ecca9b83bb9f9f5d8ee47be6f1206e8f023`
- Deployed: 2026-12-04 21:25 America/Chicago
- Rollback images retained: `swg-swg:atmo-corellia-a4d5-d0b6`, `swg-swg:atmo-corellia-eac4-d0b6`, `swg-swg:atmo-corellia-6be1-d0b6`, and `swg-swg:all-master-f664-e601-ddbb-final`
- Image component revisions:
  - `swg-main`: `3fd8d37dc1f768e6127f6e037caf7dc0634feff0`
  - `dsrc`: `a4d556fc5ba73214319070736be162b384ea08fe`
  - `configs`: `c59e9c00fc57c8942ddb4a74f92d16f81ff131a1`
  - `src`: `e601edfae09763c34af9c00d10ab8ef78b51299e`
  - `serverdata`: `d0b60230a5fc6d78aa49b7e632126ab105335d71`
- Startup validation: Oracle remained healthy; database schema was already current at version 272; Corellia PlanetServer and GameServer joined; the SWG container remained running with zero restarts and no fatal startup errors.

### Client Build

- Source checkout: `E:\SWG Source Client Source Code\client-tools`
- Supported build: game client, Release mode, compiled manually
- Installed executable revision: not yet recorded
- Client asset package revision: not yet recorded
- Baseline atmospheric test result: not started

Every manual client build must record its `client-tools` commit, `client-assets` commit, build date, installed executable identity, and corresponding server image before testing.

## Established Findings

- Atmospheric flight shipped on live in Game Update 21 on September 15, 2011, not in 2009 or 2010. The final target includes the GU21 hotfix series and GU22 changes made before shutdown.
- The original final client archives at `E:\SWGSource Client v3.0` are the primary implementation artifact. `hotfix_59_shared_00.tre` contains the original atmospheric command list, including `inviteShip` and `landShip`.
- Live supported the original ten ground planets. The first implementation allowlist contains only Corellia.
- Live launch was initiated from the ship control device or toolbar. `Land Ship` and `/landShip` immediately stored the ship rather than creating a persistent grounded state.
- Above 6000 meters, live exposed the existing `ENTER SPACE` HUD button and a hyperspace-point selection flow.
- Live terrain impacts caused damage proportional to ship mass and speed. Current source remnants only reflect/correct the transform; the damage rule is not present and must be reconstructed separately.
- `serverdata` already contains the final atmospheric command allowlist and all ten airspace string keys. `client-assets` contains the `ENTER SPACE` HUD widget, and `client-tools` contains its dormant code hook.
- The official `dsrc:atmo` and `src:atmo` branches are old prototypes and substantially behind current masters.
- The old `dsrc` prototype's immediate pack/store landing behavior agrees with live, but its launch validation and hard-coded placement are incomplete. Its broad server collision patch remains unsuitable for direct reuse.
- The server terrain collision callback exists but is disabled on current `src/master`.
- Player ships are client-authoritative; server collision rejection can conflict with normal ship movement.
- Ground scenes keep occlusion culling enabled while space scenes disable it.
- Ground buildout clipping uses the player's world position, and atmospheric flight may expose incorrect player/ship observation or position tracking.
- The leading visibility hypothesis is that world observation remains associated with the contained player or launch location instead of following the piloted ship. Render/portal culling, buildout clipping, and the ground far plane remain secondary hypotheses.
- Current `serverdata` contains `datatables/command/command_table_atmospheric_flight.iff`.
- `serverdata/misc/override.cfg` is not loaded automatically; the Linux `configs` branch must include it from `servercommon.cfg` for its kill switch, planet allowlist, and launch altitude to reach Java `getConfigSetting()` calls.

## Build and Test Matrix

| Test ID | Server image | `client-tools` | `client-assets` | Scenario | Result |
| --- | --- | --- | --- | --- | --- |
| Baseline-00 | `swg-swg:all-master-f664-e601-ddbb-final` | `94945103` source baseline | Not recorded | Atmospheric flight disabled/current production behavior | Not run |
| Corellia-01 | `swg-swg:atmo-corellia-6be1-d0b6` | `94945103` source baseline | `6236f1d5` remote-master baseline | Administrator launches a single-seat non-POB ship over open Corellia, flies, then uses `Land Ship` or `/landShip` | Build and startup passed; awaiting in-game test |
| Corellia-02 | `swg-swg:atmo-corellia-eac4-d0b6` | `94945103` source baseline | `6236f1d5` remote-master baseline | Character frog assigns the test character to mastered CorSec, followed by the Corellia open-terrain launch/fly/land-store test | Build and startup passed; awaiting in-game test |
| Corellia-03 | `swg-swg:atmo-corellia-a4d5-d0b6` | `94945103` source baseline | `6236f1d5` remote-master baseline | Character frog grants station tokens, then an administrator attempts to launch a packed Vaksai on Corellia | Tokens and startup passed; launch radial absent because the serverdata override was not loaded |
| Corellia-04 | `swg-swg:atmo-corellia-a4d5-c59e-d0b6` | `94945103` source baseline | `6236f1d5` remote-master baseline | Administrator launches the same correctly owned and packed Vaksai after wiring the runtime override, then flies and uses `Land Ship` | Build, configuration validation, and startup passed; awaiting in-game retest |

Add one row per meaningful server deployment or manually installed client executable. Do not overwrite prior results.

## Risks and Blockers

- Client builds require manual Release compilation and manual EXE installation.
- Builds and deployments run on Kuat through the dedicated SSH key; the Windows workstation still has no Java, Ant, or active Docker engine.
- Most auxiliary projects in `client-tools` do not compile and are outside the supported build path.
- Server collision can remain active after the client stops rendering an object, making an observation defect appear to be purely graphical.
- Broad collision registration or forced chunk collision may reproduce the original pinball behavior.
- Forced object recreation may mask the root observation problem and should be used only as an instrumented experiment.
- The client executable and client asset package currently installed for the baseline have not yet been identified by commit.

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
