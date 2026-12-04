# Atmospheric Flight Status

Last updated: 2026-12-03 (America/Chicago)

## Current Phase

**Project initialization and baseline capture.** The goals and status documents have been established. No atmospheric-flight implementation has started, and no component repository has an atmospheric-flight branch yet.

Next action: verify all component masters immediately before branching, then establish the smallest administrator-only Corellia call/pilot baseline. Begin in open terrain and progress toward Coronet while recording player, ship, observer, and building object lifecycles.

## Decisions

- Corellia is the first supported planet; Coronet is the required urban stress test.
- Work will start from current masters rather than from an existing atmospheric branch.
- Existing public work is reference material and will be ported only in small, reviewed units.
- The first slice is administrator-only and limited to a non-POB, single-seat fighter.
- The server must provide a kill switch and planet support must be data-driven.
- Client compilation and installation are manual Release-mode steps performed by Russ.
- The cross-repository branch name is `feature/atmospheric-flight-corellia`.
- Component branches will be created only when that repository receives its first project change.

## Repository Snapshot

| Repository | Working location | Snapshot branch | Snapshot commit | Project branch | State |
| --- | --- | --- | --- | --- | --- |
| `swg-main` | `D:\Git Repository\swg-main` | `master` base | `7f6b77e80896f5506d39d62b050372afb2375e3e` | `feature/atmospheric-flight-corellia` | Documentation branch created and published |
| `dsrc` | `D:\Git Repository\dsrc` | `master` | `f6643827be1e08d7b6f9b3e5ce3081c89df1e528` | Not created | Clean; matches remote `master` |
| `src` | `D:\Git Repository\src` | `master` | `e601edfae09763c34af9c00d10ab8ef78b51299e` | Not created | Clean; matches remote `master` |
| `serverdata` | `D:\Git Repository\serverdata` | `master` | `ddbb7881c1d11bd432d8402c9e80503088392477` | Not created | Clean; matches remote `master` |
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
- Running image: `swg-swg:all-master-f664-e601-ddbb-final`
- Image component revisions:
  - `dsrc`: `f6643827be1e08d7b6f9b3e5ce3081c89df1e528`
  - `src`: `e601edfae09763c34af9c00d10ab8ef78b51299e`
  - `serverdata`: `ddbb7881c1d11bd432d8402c9e80503088392477`

### Client Build

- Source checkout: `E:\SWG Source Client Source Code\client-tools`
- Supported build: game client, Release mode, compiled manually
- Installed executable revision: not yet recorded
- Client asset package revision: not yet recorded
- Baseline atmospheric test result: not started

Every manual client build must record its `client-tools` commit, `client-assets` commit, build date, installed executable identity, and corresponding server image before testing.

## Established Findings

- The official `dsrc:atmo` and `src:atmo` branches are old prototypes and substantially behind current masters.
- The old implementation can fly crudely and collide with invisible buildings, but lacks a complete landing, combat, and lifecycle model.
- The server terrain collision callback exists but is disabled on current `src/master`.
- Player ships are client-authoritative; server collision rejection can conflict with normal ship movement.
- Ground scenes keep occlusion culling enabled while space scenes disable it.
- Ground buildout clipping uses the player's world position, and atmospheric flight may expose incorrect player/ship observation or position tracking.
- The leading visibility hypothesis is that world observation remains associated with the contained player or launch location instead of following the piloted ship. Render/portal culling, buildout clipping, and the ground far plane remain secondary hypotheses.
- Current `serverdata` contains `datatables/command/command_table_atmospheric_flight.iff`.

## Build and Test Matrix

| Test ID | Server image | `client-tools` | `client-assets` | Scenario | Result |
| --- | --- | --- | --- | --- | --- |
| Baseline-00 | `swg-swg:all-master-f664-e601-ddbb-final` | `94945103` source baseline | Not recorded | Atmospheric flight disabled/current production behavior | Not run |

Add one row per meaningful server deployment or manually installed client executable. Do not overwrite prior results.

## Risks and Blockers

- Client builds require manual Release compilation and manual EXE installation.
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
