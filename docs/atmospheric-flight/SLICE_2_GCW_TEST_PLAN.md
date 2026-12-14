# Atmospheric flight • Slice 2 GCW community test plan

**Pick one check and share the result.** One pilot can test a prepared base. One person with two characters can set up and test in separate sessions. No coordinated assault is required. See the [Slice 2 patch notes](SLICE_2_BETA_PATCH_NOTES.md) for engagement rules. City invasions belong to Slice 3. The first priority is confirming that a low pass cannot consume mines while ground defenders can still use them.

## Choose a solo test

Use the GCW test client and server. The reference build uses client-assets `f97fc738` (client-tools `c02e84155`), server `79165117` and DSRC `250e4a8b4`. Record your own build if it differs. The [Slice 1 plan](SLICE_1_BETA_TEST_PLAN.md) covers general flight and space regressions.

### One character at a prepared HQ

Ask the host for coordinates, defending faction and installed defenses. No god mode is required to fly. If you only have access to a friendly HQ, try the friendly exclusion check.

- **Pilot** — Use ordinary shields and a fighter with manual guns and countermeasures. For hostile checks, declare Special Forces on the ground and match the ship to your faction with `/spacepvprebel` or `/spacepvpimperial`. Wait for launch protection to expire and open Combat chat.
- **Short flight** — Select an opposing installed turret within 500 m. Turn away and back. Check the white pointer and selected-target panel. Make a clear gun pass above 7 m/s and look for a drop in turret HP. Record incoming bolts and Combat chat separately. Leave the turret standing unless the host approves destruction.
- **Other options** — Try the missile warning or minefield targeting checks below. A pilot can report visible effects without access to the HQ terminal. Leave unobserved stock counts blank.

### One tester switching characters

Prepare a disposable standard Forward Outpost as the defender. Save its coordinates, log out, fly as an opposing pilot, then return as the defender to check the results. The roles below can be played at different times. Run repair before destruction if using the same turret.

- **Host** — Use the GCW Frog in god mode at level 50 or higher. Choose Rebel Bases or Imperial Bases, issue a deed and place the HQ. Choose XG Mine, DRX-55 Mine or SR-88 Cryo-mine from the same menu. The HQ creates its own field with a GM-only marker. Stock it through Donate > Deed. Choose Small Block Turret from the frog for a standard HQ. Confirm the HQ terminal and defense slots work before inviting pilots.
- **Defender** — Use a same-faction character with HQ admin access. Check Management → Defense Status and record the mine count, turret health and repair reserve. Use the HQ donation menu for deeds and resources. Close the status panel after reading it so the next check uses fresh values.
- **Opposing pilot** — Use the flight setup above. For stock checks, keep other ground traffic out of the field between logins. For damage checks, record any special QA equipment that could mask shield loss.

## Share base coverage

Each box represents a separate placement and terminal check. Check available lots before placing another HQ. Record the displayed deed name, building, faction, available defenses and any missing menus. Testers can split the four columns across groups.

| Base | Rebel standard | Rebel Special Forces | Imperial standard | Imperial Special Forces |
| --- | --- | --- | --- | --- |
| Forward Outpost | ☐ | ☐ | ☐ | ☐ |
| Field Hospital | ☐ | ☐ | ☐ | ☐ |
| Tactical Center | ☐ | ☐ | ☐ | ☐ |
| Detachment Headquarters | ☐ | ☐ | ☐ | ☐ |
| HQ S05 (experimental) | ☐ | ☐ | ☐ | ☐ |

S05 has compiled deeds and incomplete defense data. Report missing slots separately. Special Forces HQs currently reject turret donations. Record that result and continue with the available checks.

## Mines and ground defenses

Use a stocked HQ with a known mine count. Keep ground traffic out of the field during the flight checks. Reopen Defense Status as the defender after each check that needs a count.

- [ ] **Stock the field.** Record the count, donate a mine deed, and verify the count increases by one and the deed leaves inventory. At capacity, a rejected donation should preserve the deed.
- [ ] **Fly low.** Cross the field several times, entering and leaving its perimeter. Record the count before and after. Expect no mine consumption, mine effects or mine damage to the ship or occupants. Use Combat chat to distinguish turret fire.
- [ ] **Check targeting.** Cycle enemies and use the reticle over the field. The minefield should never become a ship target. Fire ship guns across the field and confirm the count and field persist.
- [ ] **Repeat after turret destruction.** Confirm the field remains active with the same count even after the last turret disappears. The HQ should still require ground objectives.
- [ ] **Ground control.** With the ship clear, have an eligible opposing player cross on foot while upright. Record attempts, effects, damage and count changes. Detonation is chance-based. Wait at least 21 seconds between attempts. Report an inconclusive result if no detonation occurs and include the stock level.

## Turrets and repairs

- [ ] **Exchange fire.** Approach within 500 m with clear sight. Check the target pointer, health display, visible bolt and Combat chat. Fly faster than 7 m/s at impact. A direct gun hit should lower turret HP. Repeat while hovering and behind solid cover. Neither should damage the turret. Check that friendly and undeclared ships are excluded from combat.
- [ ] **Missile warning.** The pilot confirmed the tone on the reference build. Please check timing and countermeasures on other setups. Keep one turret engaged with one ship and no competing ground targets. On its fifth shot attempt, expect a warning message and the incoming missile tone together. Let the first lock complete. Record missile visual and damage. On another lock, use countermeasures within three seconds. Expect a lock-break message and no missile damage from that attempt. Record any simultaneous bolt damage separately.
- [ ] **Repair.** With one damaged turret, no incoming fire and an empty reserve, donate 10 resource units. Reopen status after about 10 seconds. Expect up to 20 HP restored, capped at maximum. Each pair of restored HP costs one unit, rounded up for an odd final HP. Record any unused balance. Cancel a second donation and verify both inventory and reserve.
- [ ] **Replace.** Destroy a test turret, confirm it despawns and stops firing, then check its slot. During the one-hour lockout an ordinary donor should retain the deed. In god mode use **End Attack** on the HQ terminal, then leave god mode. Retry as an eligible ordinary donor and verify the replacement appears, fires and takes damage. In a separate run, verify a god-mode donation alone leaves the lockout active for ordinary players.

- [ ] **Cleanup.** Only on a disposable HQ, store pets and droids before demolition. Ordinary HQ guards should not produce the pet-storage warning.

## Optional group checks for a future live server

Mark these **Deferred** until players are available. Solo reports are complete without them.

- **Crew eligibility.** Compare a declared, aligned manual gunner with an undeclared or mismatched crew member. Only the aligned, declared gunner should damage the hostile turret. Record each character's faction, seat and ship declaration.
- **Ground objectives and GCW credit.** Use a disposable test HQ for the final check. Record starting GCW totals. Destroying a turret alone should grant no base-destruction award. Complete the HQ objectives on foot. At detonation compare an eligible opposing pilot or gunner within 120 m with a pilot outside that radius and a defending player. Check the nearby eligible participant receives one award and the controls receive none. Record distances, declarations, crew roles and before/after totals.

## Report one result per check

Use **Pass**, **Fail**, **Blocked** or **Inconclusive**. Include the server, build, time and time zone, planet and coordinates, faction, base type and variant, and check name. Add the steps, expected and actual results, before/after counts or HP, and any screenshot or Combat chat excerpt. For a missing tone, include whether other game sounds played. For blocked checks, name the missing setup or menu so another tester can pick up the case.

`Check | Result | Server/build | Time and zone | Planet/coordinates | Base/faction | Role | Expected | Observed | Evidence`
