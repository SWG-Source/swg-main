# Atmospheric Flight Goals

## Vision

Restore atmospheric starship flight as a stable, maintainable SWG Source feature. Ships should behave consistently across gameplay scripts, the server engine, server data, client assets, and the game client without depending on stale experimental branches.

The first supported environment is Corellia. Initial tests will begin on open terrain and progress into Coronet so that terrain contact, object streaming, building visibility, and urban collision can be evaluated separately.

## First Playable Slice

The initial milestone supports one non-POB, single-seat fighter on Corellia for administrators only:

1. Call the packed ship from its ship control device.
2. Launch directly into atmospheric flight and pilot the ship in the ground scene.
3. Fly over open terrain and into Coronet.
4. Keep terrain, buildings, and other required world objects visible while flying.
5. Use the live `Land Ship` radial or `/landShip` command to return to terrain and store the ship safely.

Atmospheric flight must have a server-side kill switch. Planet support and tuning must be data-driven so additional planets can be enabled without duplicating Corellia-specific code.

## Acceptance Criteria

- A building that can collide with the ship is visible to its pilot.
- The player's observation and streaming state follows the piloted ship rather than remaining at the launch point.
- Static/buildout, server-controlled, and portallized buildings remain visible through approach, departure, and return flights around Coronet.
- Normal ground gameplay remains unchanged when atmospheric flight is disabled.
- Launching, piloting, landing/storing, logging out, and reconnecting do not duplicate or strand the ship or player.
- Invalid movement or collision correction does not cause uncontrolled bouncing, repeated loading, or client/server transform oscillation.
- Each tested server build, client asset package, and client executable is traceable to exact repository commits.

## Engineering Constraints

- Build new work from current repository masters; use earlier atmospheric branches only as references and sources of narrowly reviewed changes.
- Keep changes small and independently testable across repositories.
- Exhaust server-side observation and replication diagnostics before requesting a new client build.
- The game client can only be compiled manually in Release mode. Do not depend on Debug-only behavior or on auxiliary client-tools projects compiling.
- Each client experiment must isolate one hypothesis and have an exact commit, expected result, and rollback path.
- Preserve compatibility with the client's existing compiler and C++ language level.
- Do not hide an observation defect with forced resynchronization until the underlying object-lifecycle behavior is understood.

## Repository Responsibilities

| Repository | Responsibility |
| --- | --- |
| `dsrc` | Java gameplay scripts, commands, radial menus, ship lifecycle, AI/content logic, and source datatables |
| `src` | Server C++, movement and collision, observation, script bindings, and engine configuration |
| `serverdata` | Server-specific runtime data and deployable server files |
| `configs` | Server process configuration and inclusion of serverdata runtime overrides |
| `client-assets` | Client-facing datatables, strings, appearances, and packaged resources |
| `client-tools` | Game client C++, rendering, cameras, streaming, HUD, and supporting tools |
| `swg-main` | Cross-repository documentation, coordination, and tested component revision tracking |

## Deferred Work

The first playable slice does not include:

- Multiple planets
- POB ships or passengers
- Atmospheric weapons, PvE, PvP, or GCW airspace
- Space AI and atmospheric NPC encounters
- Atmosphere-to-space transitions through the live `ENTER SPACE` flow above 6000 meters
- Generalized launch facilities or public player access
- Polish beyond what is required to test the complete call-to-store lifecycle safely

These features should be reconsidered only after the Corellia slice is repeatable and the building-visibility defect is understood. Physical touchdown, persistent grounded ships, and entering or exiting a landed ship are not part of the original live workflow and are not restoration goals.
