# Atmospheric Flight Goals

## Vision

Restore atmospheric starship flight as a stable, maintainable SWG Source feature. Ships should behave consistently across gameplay scripts, the server engine, server data, client assets, and the game client without depending on stale experimental branches.

The first supported environment is Corellia. Initial tests will begin on open terrain and progress into Coronet so that terrain contact, object streaming, building visibility, and urban collision can be evaluated separately.

## Slice 2 — Player faction bases

The [Slice 2 beta](SLICE_2_BETA_PATCH_NOTES.md) covers player-built HQs, installed defenses, atmospheric combat, repairs and base credit. Use the [community plan](SLICE_2_GCW_TEST_PLAN.md) for independent checks. Reserve a coordinated assault and end-to-end reward verification for a populated server.

## Slice 3 — GCW warfare

Start in Bestine with one tester. Add god-mode invasion controls to the GCW Frog using the existing city controller. Show the city, phase and defending faction. Support starting construction, advancing build progress, beginning combat and cleaning up the test. Keep the normal schedule and regional faction selection intact outside QA.

1. Verify the existing ground invasion and cleanup with one tester before changing atmospheric participation. Check that a scheduled event can still run afterward.
2. Integrate invasion defenses and faction NPC retaliation. Keep unrelated NPCs protected. Define server-owner targeting overrides and loot rules while preserving the existing womp rat exception.
3. Review atmospheric bombing, eligible objectives, participation and GCW rewards. Record what can be checked solo and what requires other players.
4. Invite community coverage for Dearic and Keren. Defer coordinated assaults, opposing teams and mixed-crew reward comparisons until enough players are available.

Plan at least one refinement pass after community feedback. Revisit Special Forces donations during vulnerability, targeting and visual feedback, combat balance and known interaction issues.

## First Playable Slice

The initial milestone began with one non-POB, single-seat fighter on Corellia. With its lifecycle and safety gates validated, atmospheric launch and the one-way space transition are now available to ordinary players:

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
- Mixed-faction group members may crew a POB. The ship retains one pilot-controlled combat identity, individual crew retain personal faction/reward eligibility, and mixed crews cannot bypass faction-restricted landing rules.
- Crossing an intra-planet GameServer boundary preserves uninterrupted control, ship/pilot identity, observation streaming, collision behavior, landing, reconnect recovery, and the atmosphere-to-space transition.
- Authoritative and proxy copies of a ground player ship keep trigger-volume membership current before, during, and after authority transfer, without repeated transfers or stale observer state.
- Invalid movement or collision correction does not cause uncontrolled bouncing, repeated loading, or client/server transform oscillation.
- Terrain and registered-structure impacts may damage only the active non-POB fighter's chassis; collision reports never damage the struck object.
- Fighter-to-fighter contact damages neither ship, and ramming cannot damage NPC, civic, installation, or player structures.
- Atmospheric ship weapons damage another player ship only when the server PvP switch and stock SWG consent/faction rules both authorize the attack.
- A destroyed atmospheric ship transfers to its planet's corresponding space zone and completes the stock nearest-station tow and repair path exactly once. Ground crash-site unpacking is an emergency fallback only if that transfer fails.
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

## Restoration Roadmap

The first playable slice deliberately excluded the following final-live systems. With its observation, collision, navigation, and recovery defects resolved, restore them in this order:

1. Finish transition polish and live mass/speed collision damage behind the existing default-off server switch.
2. Restore the one-way live `ENTER SPACE` flow above 6000 meters. Do not add space-to-atmosphere entry without new live-era evidence.
3. Validate and enable the remaining eight original planets. Kashyyyk and Mustafar remain excluded.
4. Harden and validate intra-planet GameServer authority transfer on a controlled two-server Corellia deployment before expanding the flight model.
5. Restore live POB, passenger, gunner, invite, kick, and escape behavior.
6. Restore ship-to-ship, air-to-ground, ground-to-air, PvE, PvP, and GCW airspace behavior together, including the live shoulder-fired missile launcher counterplay and the documented GU 22.2 pilot-fired ground space bombs with 32-meter distance-falloff AOE.
7. Remove the god-mode launch requirement while retaining the kill switch, planet allowlist, ownership, chassis, altitude, collision, and transition safeguards. **Implemented in DSRC `d601262b0`; ordinary-player launch and ground observation are validated.**

Physical touchdown, persistent grounded ships, and entering or exiting a landed ship are not part of the original live workflow and are not restoration goals.

## Beta Combat Boundary

- The feature-branch beta supports ordinary duel/faction ship PvP outside special PvP regions. Restuss, advanced PvP regions, battlefields, faction-base combat, and GCW airspace scoring remain unsupported until their region controllers and ship-state behavior are positively restored and tested.
- Current Restuss content contains player entry/exit handling for `restuss_event_pvp_region`, but the static Restuss map region is normal and the special region creation path is absent from the compiled content inspected. Atmospheric landing currently performs no special-region or whole-crew eligibility check.
- The live shoulder-fired ground-to-air launcher is required counterplay before Restuss atmospheric combat is enabled. A feature-branch candidate now restores crafted missile-pack loading, the 500-meter PvP envelope, live target actions, warmup/cooldown rules, ammunition, and authoritative ship damage; focused validation remains a beta-entry requirement.
- Until that work passes, beta documentation—not a hardcoded Restuss coordinate rule—defines the unsupported region boundary. The global atmospheric and PvP configuration switches remain the enforceable fail-closed controls for server operators.

## Required Post-Beta Combat Work

1. Validate the restored shoulder-fired launcher against fighters and POBs, non-consenting ships, creatures and structures, Corellia authority transfer, and destruction recovery; then replace its QA-only acquisition and temporary text with the confirmed production path and localized presentation.
2. Restore or positively identify Restuss and other special PvP region controllers, then synchronize eligible atmospheric ships with pilot/region combat state without changing passenger faction identities.
3. Deny ineligible special-region launch or landing for the entire crew, leaving the active ship and all occupants airborne and recoverable on failure.
4. Validate same-side, opposing, neutral, Combatant, Special Forces, and mixed-faction crews; GCW credit; fighter/POB destruction; authority transfer; and region entry/exit behavior before production enablement.

## Post-Beta Optional Extensions

- Vanilla ship guns remain single-impact weapons; missed bolts may physically strike a different object but do not apply radial damage.
- A private-server ship-gun splash mode may be considered only after beta behind a new default-off configuration setting. Its initial design would be restricted to eligible ground NPCs and must never bypass player PvP consent or damage pets, mounts, civic objects, installations, or player structures.
- The temporary general ground-NPC targeting and damage override used to validate atmospheric guns is removed before beta. Fixed GU21.5 rat/womp-rat ship targeting is part of slice one, with movement, pet/Storyteller exclusion and no-loot rules. Broader NPC overrides and armed retaliation belong to slice three.
- Ordinary guided missiles remain ship-target weapons. Atmospheric space-bomb damage will not reuse the NPC-gunnery override; any later implementation must independently reproduce the documented GCW/PvP eligibility, battlefield, falloff, and protection rules.
