# Atmospheric flight — Slice 3 plan

Slice 3 covers city invasions, battlefields, Restuss, NPC combat, player PvP refinements and expanded attacks on base defenses. The starting point is the merged [Slice 2 beta](SLICE_2_BETA_PATCH_NOTES.md). This is a development plan. Kuat confirmed solo enrollment and manual cleanup at Massassi Isle. Kuat also confirmed Restuss low-flight restrictions and soldier GCW awards. Ground-player kill credit is pending community verification.

## 1. Make the events testable

Start with Bestine. Add a god-mode **City Invasions** menu to the GCW Frog using the existing city controller. Show city, phase, remaining time and defending faction. Start construction, advance it to half or full, begin combat and clean up a QA event. Keep QA overrides local to that event. Allow a level 50+ god-mode host to end a scheduled invasion only after explicit confirmation. Leave future scheduling intact. Verify normal scheduling resumes. Use the same approach for Dearic and Keren.

For one tester, verify a complete ground event and cleanup first. Capture the state before and after each transition. Leave coordinated assaults, opposing teams and mixed-crew reward comparisons for community sessions or a populated server.

### Massassi Isle solo ground test

Server candidate `slice3-massassi-25fe15e2d` uses the queued GCW controller in `systems/gcw/pvp_battlefield.java`. It looks up `massassi_isle` through the cluster registry. No client rebuild is required. This check covers ground enrollment and cleanup. Flight permissions and weapon eligibility remain separate work.

1. Use a god-mode character with god level 50 or higher. Choose a Rebel or Imperial, leave any group and battlefield queue, and stand outdoors on foot outside combat.
2. Open **GCW Frog → Battlefields → Refresh status**. Expect a controller ID, Reviewing Queue, and no active or queued players. If the controller is missing or still initializing, record the message and check its registration and terminals.
3. Choose **Start solo QA**. Expect the usual battlefield warp to the faction spawn on Yavin IV. Check Rebel coordinates near -2188, -7305 or Imperial near -2812, -6695. The standard warp requests covert status. Confirm the timer counts down from 15 minutes, only your side has an active player, and no normal invitation or match reward appears.
4. Test a terminal on foot. Check that captures grant no QA terminal points. Confirm a second tester cannot take over the session. Check that a real queue blocks a new QA start.
5. Choose **End my solo QA** and verify the normal faction exit, cleared membership and terminal reset. Repeat on the opposite side and allow automatic expiry. Verify the controller resumes normal queue processing, including entries received during QA. Check `GCW_MASSASSI_QA` for confirmation and cleanup with the same request ID.

### Battlefield ground protection

Massassi Isle has two bases and six capture terminals. Solo QA supplies no opposing NPC team. Live [Hotfix 21.6](https://swglegends.com/wiki/index.php?title=Hotfix_21.6) excluded ground players inside battlefields from air-to-ground PvP.

- On foot, use **GCW Frog → Battlefields → Refresh status** to check protection at your current position. Check outside the battlefield before joining, at your faction spawn after joining and near the center of Massassi Isle on Yavin IV (-2500, -7000). Expect protection at the enrolled spawn and in the named battlefield. Recheck outside after exit.
- The check uses the same region decision as ship gun damage. It does not simulate an incoming hit. With two testers, verify no health loss from either a pilot or a gunner, including shots from outside and a target entering the region before impact. Verify ordinary eligible targets still take damage elsewhere.
- Preserve the legacy battlefield region checks. GCW matches also require the named `pvp_battlefield_` regions, which use the normal region type. Protect active participants separately because faction spawns can lie outside the named region. A nearby no-build zone alone does not make a bystander a participant.

### Restricted battlefield airspace

The 500 m minimum is a server design choice. It uses height above local terrain. It does not apply to Restuss. Named battlefield boundaries remain restricted between matches.

1. On foot, check **Refresh status** at a faction spawn during solo QA. Verify atmospheric launch is unavailable and the character cannot board another pilot's atmospheric group launch. End QA and confirm launch works outside the area.
2. Approach Massassi Isle from outside. Fly across the center above 500 m, then repeat below 500 m. A low ship should be moved to 525 m above terrain with a warning. Verify steering resumes and the cockpit remains responsive. Repeat across a ridge.
3. Attempt landing over the field with a fighter and a crewed ship. Confirm the entire crew remains aboard. Leave the boundary and land normally. Test logout over the field and confirm recovery at the original launch point or outside the boundary.
4. With community testers, verify both directions of air and ground combat are blocked, including gunner fire and delayed impacts. Check that ordinary ground combat, space and Restuss are unaffected.

### Restuss airspace on Rori

Kuat confirmed the Massassi launch restriction and low fly-in correction. Restuss has separate rules based on [Hotfix 21.2](https://swglegends.com/wiki/index.php?title=Hotfix_21.2) and [Hotfix 21.6](https://swglegends.com/wiki/index.php?title=Hotfix_21.6). The exact floor formula is a tuning choice. The existing ground minimum level of 75 also applies to landing.

1. On Rori use **GCW Frog → Restuss - Airspace Status** at god level 50 or above. If the region is inactive, confirm normal flight and landing. Defer restricted cases until the controller creates the region. Check again after restart and event cleanup.
2. Fly in without matching pilot and ship Special Forces declarations. Expect no forced ground declaration. The minimum is 550 m above local terrain or one ship collision diameter, whichever is greater. This gives 50 m of clearance beyond the 500 m combat range over level terrain. In a fighter, check that holding 550 m is allowed. Descend below it and expect a warning and correction to 575 m. Check the height above terrain with the GCW Frog. Fighter impact damage follows the existing collision damage switch, disabled on Kuat.
3. Try both allegiance commands inside the 400 m PvP region. Start registration just outside and cross slowly before completion. Expect registration to stop. Confirm an existing declaration survives crossing.
4. Declare a factional ship outside and enter on a matching ground Special Forces character. Verify low flight, denial above 150 m over terrain and successful landing at or below 150 m. Walk out and verify normal ground PvP exit. Repeat with the opposite faction.
5. Test a crewed ship with a passenger under level 75, undeclared or on the opposite side. Each should block landing for everyone. Repeat with an eligible crew. Test logout and crash recovery outside the restricted area.
6. With community testers, verify ordinary PvP damage for eligible opponents and protection for ineligible targets.

#### Restuss flight boundary QA

Only the altitude check extends to 700 m horizontally from the active event center. Ground PvP, registration, landing checks and the Frog's region status still follow the original 400 m radius. The outer ring can therefore trigger an altitude warning while the Frog reports that you are outside the PvP region.

On Kuat, approach from the north at X 5295 with a ground Combatant pilot. The event center is at 5295, 5690. Stay low at Z 6400, then cross Z 6390 and check for correction to 575 m above terrain in a fighter. The previous launch point at 5308, 6207 is inside the flight restriction. The ground PvP region begins at Z 6090 along that approach. Repeat with matching Special Forces declarations and verify low flight is allowed.

#### Ship allegiance QA

1. In both space and atmosphere, launch as an ordinary pilot with god mode off. Check that Imperial and Rebel Navy pilots start as Combatants for their Navy and privateers start neutral. Register Special Forces, then use `/spacePvpNeutral` as the pilot. Expect an immediate return to the starting status, including for a privateer with a ground faction. Verify ground PvP, pilot career and normal NPC relationships remain unchanged. Repeat during the countdown and wait 45 seconds to confirm no delayed registration. Verify passengers cannot change the ship's status and the command is blocked in Deep Space and space battlefields.
2. Outside Restuss, verify an Imperial ground character cannot use `/spacePvpRebel` and a Rebel cannot use `/spacePvpImperial`. Repeat in space and change faction during registration. Check that a neutral privateer can still register either way.
3. Fly over Restuss as a ground Combatant with a declared ship. Expect the altitude restriction. Repeat with matching ground and ship Special Forces and check low flight. Inside the 400 m region, try `/spacePvpNeutral`, both ship registrations, faction helper commands and `/pvp`. Verify each leaves existing status intact. Fly into the outer ring, clear ship PvP while low and verify the server moves the ship up.
4. Start registration outside, wait for the 15-second acceleration message and cross into the 400 m region before activation. Verify registration cancels and no delayed promotion occurs. Also test a ground PvP countdown that expires while flying inside. Confirm both commands work again after leaving.
5. With a second tester outside Restuss, verify ordinary opposing player ships can exchange fire as Special Forces and cannot initiate new PvP attacks after either pilot stands down. Check how immediate stand-down affects an active engagement and record any issues for refinement.

#### Restuss soldier combat QA

Kuat recorded four Rebel trooper kills at 25 GCW each after the credit fix. The Emperor's Hand stayed protected. Check `GCW_RESTUSS_KILL` alongside `GCW_PATROL_AWARD` for the same target. Verify a nonlethal hit grants nothing and a contested kill stays with normal ground credit processing.

On a QA server, use **GCW Frog → Restuss - Communication Arrays** on Rori. Set North and West to Rebel and leave East and South Imperial for repeatable tests. Record the original owners and restore them afterward. Check that each switch replaces only its own banner and defenders, gives no hack credit and leaves no duplicate defenders after the four-minute respawn interval. Verify T, Y, X and Tab against live enemies, then check that a dead target clears from the HUD.

Kuat confirmed the ship allegiance command was blocked inside Restuss. Ground Special Forces status and ship registration are separate. Verify both before entering for combat. Keep high overflight available to neutral ships.

- Require a declared ship and matching ground Special Forces pilot and shooter for Restuss air-to-ground combat. Check both ends of the shot to cover fire across the boundary. Verify changing only ground status inside cannot qualify an unregistered ship.
- Allow only opposing Restuss troopers and commandos from the event encounters. Start with `restuss_rebel_trooper_st3`, `restuss_elite_rebel_commando`, `restuss_imperial_stormtrooper_st3` and `restuss_elite_dark_trooper`. Exclude the Emperor's Hand and other bosses from aerial cycling, direct damage and splash. Preserve their ground encounters.
- Give eligible troops missile retaliation with the invasion soldier limits, warnings, countermeasures and shared lock cooldown. Never engage a ship while fighting a ground target. Keep launchers out of loot.
- Verify the random missile profile at launch when diagnostics are enabled. Light travels at 100 m/s, standard at 87.5 m/s and heavy at 75 m/s. Each uses one third of the configured NPC damage range, from lowest to highest, before the multiplier. With defaults the bands are 350–450, 450–550 and 550–650. All use the same projectile art. Invasion and base defense missile tuning stays separate.
- Stay within 200 m and in sight of an idle opponent. Verify the three-second warning, countermeasures and a shared 24–36 second soldier lock interval per ship. Fly out of range during a lock and verify no damage. Repeat when the soldier engages a ground target.
- Trigger the south gate on foot near 5339, 5585 on Rori. Test each faction, protected bosses, ground combat priority, countermeasures and shots from outside the region.

#### Community check for Restuss ship-to-ground PvP credit

Use a server with DSRC `c81fbd9b5` or later. Recruit two opposing Special Forces players of similar level and positive GCW rank who have not exhausted their daily rewards against each other. Use an ungrouped pilot and a volunteer on foot. Register the ship for the pilot's faction outside Restuss. Keep both players inside the active region and avoid NPC crossfire.

1. Record the shooter's GCW points and PvP kill count. Fly faster than 7 m/s and use a manually fired ship gun. Check that a nonlethal hit or first incapacitation alone gives no kill award.
2. Complete a PvP death with the shooter more than 80 m from the victim and within 500 m. If the victim recovers from incapacitation, make the second pass during incapacitation weakness. Check for one positive GCW adjustment, one PvP kill and matching System and Combat messages. Two messages should describe the same award.
3. Repeat inside 80 m to catch duplicate credit. Reverse factions. With a third tester, repeat using a manual gunner while the pilot holds fire outside 80 m. Verify the gunner receives the damage credit. Track any proximity rewards separately.
4. Confirm a friendly player and a protected battlefield participant take no ship damage. Report time, location, distance at death, factions, ranks, shooter seat, before/after totals, messages and any other attackers. Keep NPC kill awards separate.

### First solo check on a QA server

The initial server script change adds the menu. It still needs in-game verification. Use a test server where a city-wide event will not disrupt other players. The normal invasion sequence spawns real NPCs and can send event announcements. The Frog skips final victory payouts for QA events.

1. Take the GCW Frog to central Bestine on Tatooine. With god mode and a god level of at least 50, choose **Use → City Invasions → Bestine**. Confirm the displayed status. For a scheduled event, select **Override scheduled invasion...**. First test **Keep current invasion** and verify progress is preserved. On a disposable QA event, repeat and explicitly choose **End scheduled invasion for QA**. This clears city-wide progress without victory awards. Wait about six seconds for the defender menu to reopen. If needed, reopen the Frog manually.
2. Choose **Start with Imperial defenders**. Reopen the city menu after the camp and construction sites appear. Allow at least ten seconds for startup. Verify the defending side and construction timer.
3. Choose **Build to 50%** and inspect a site. Repeat at **100%**. A later 50% selection should leave completed sites intact. Reopen the menu between actions.
4. Choose **Begin combat**. Check the ground patrols, defending general and phase timer. This first check covers the ground event. NPC launcher behavior is a later change.
5. Choose **End QA invasion and clean up**. Verify event objects disappear and the menu returns to idle. Repeat with Rebel defenders. Confirm the original schedule is unchanged. A QA event should close before the next scheduled start.

### QA timer checks

Use **Refresh status** on the GCW Frog to read the remaining minutes and seconds. The menu is a snapshot. The map updates less frequently. QA cleanup skips the scheduled event's victory payout.

1. As a Rebel, start with **Imperial defenders** in Bestine. Advance construction to 100% and select **Begin combat** after the camp appears. Check for a fresh 30-minute combat countdown, even if construction only lasted a minute. Verify the previous construction warning and timeout do not disrupt combat.
2. Keep the defending general alive. Check for a nonzero seconds display in the last minute, then confirm cleanup and an idle menu after timeout. A general death or manual cleanup may end combat earlier.
3. Start a separate run with **Rebel defenders**. Allow construction to run for 30 minutes and verify the automatic switch to combat. Check that callbacks from the first run do not affect the second.
4. If **Early QA cleanup** appears, verify the shorter countdown ends at the reserved cutoff. The city must be free at least 30 seconds before the next scheduled start. Verify the regular invasion schedule is unchanged.

## 2. Make atmospheric target cycling match combat eligibility

Use one server decision for the acting pilot or gunner, ship, target, region and attack type. Expose enough information to the client to filter eligible targets without duplicating server data. Apply it to next, previous, nearest and reticle combat selection, including airborne player targets. Remove invalid selections and stale HUD indicators when eligibility changes. Preserve ordinary space targeting and noncombat interaction.

The current client function `ClientShipTargetingNamespace::isAtmosphericGroundTarget` uses an enemy check for players. Compare it with server checks for consent, faction, group, protection, life state, range and event participation. Test changes while a target is selected. Recheck eligibility at fire and impact, including unintended hits. A stale client selection must never authorize damage.

**Proposed behavior for review.** Skip targets that the actor cannot legally attack with any supported installed weapon. Keep a valid contact selectable while lining up a pass, recharging or accelerating. Show a reason when a shot is temporarily unavailable. Check weapon-specific eligibility separately for missile locks.

### Bestine flight check

**Confirmed on Kuat.** A Rebel pilot in a Firespray could cycle to Imperial invasion turrets and reduce their health after the client fix. The pilot reported heavy incoming fire. Revisit difficulty during refinement using ordinary shields.

Use client-tools `fec70e4a7` and DSRC `45fda065a` or later. These changes need a rebuilt client and a server running the corresponding scripts. A single pilot can run this check.

1. Use the Frog setup above with Imperial defenders and a Rebel pilot. During construction, confirm the sites do not appear in atmospheric combat cycling. Complete construction and begin combat. Allow the invasion defenses to spawn.
2. Leave god mode for the flight check. Use a Rebel Special Forces character and match the ship declaration with `/spacepvprebel`. Wait for protection to expire. The client should skip installations when the pilot or ship is undeclared. A declared ship can have a ground PvP faction of zero and must still cycle hostile defenses. The server checks the separate space faction and rejects mismatched attacks.
3. In combat, check next, previous, nearest enemy and reticle selection within 500 m. Player-only cycling should skip installations and wildlife. Check the health panel and pointer. Friendly and group controls remain available separately.
4. Compare Combat chat, ship status and character health. The pilot should remain protected inside the fighter. Ground engagements take priority, so a busy defense may not respond immediately. Confirm a moving manual gun pass above 7 m/s can reduce the selected defense's health.
5. After cleanup, check that the old targets disappear and no outstanding event hit resolves against the ship. Repeat the friendly exclusion with Rebel defenders if time allows. Leave extra cities and crew variations to community testers.

**Pending at the end of Slice 3.** Repeat the Bestine check with an Imperial Special Forces pilot, `/spacepvpimperial` and Rebel defenders. Use the same construction level and a comparable ship and shield loadout. Verify hostile turret cycling, turret HP loss, incoming fire, warning tone and pilot protection. Compare the two factions and record any differences.

This first pass uses replicated eligibility information. Line of sight, speed, current event session and final damage decisions remain server checks. The current NPC test covers city invasion soldier patrols only. Battlefield and Restuss rules and broader weapon eligibility remain separate work.

### Invasion vehicle damage checks

Run both cases with a fresh invasion and repeat at the end of Slice 3. Bestine's vehicle patrols belong to the attackers, so choose the pilot's faction as the defending side for these checks. Use the same construction progress and comparable ship loadouts.

| Status | Pilot and ship | Bestine defenders | Hostile patrol |
| --- | --- | --- | --- |
| Pending | Rebel | Rebel | Imperial AT-ST |
| Pending | Imperial | Imperial | Rebel AT-XT |

For each case, cycle to the spawned vehicle itself. Record its name, tier and HP before and after a confirmed ship hit. Verify the HP loss came from the pilot's hit using Combat chat or an isolated pass away from ground fighting. Target selection and visual effects alone do not count as a pass. Check that friendly vehicles are excluded from hostile cycling and take no damage from friendly ships.

Use the GCW Frog to complete construction at 100%. Match the pilot’s Special Forces faction and space declaration. Allow about two minutes from regular patrol controller initialization for the first spawn check. Use manual ship guns above the normal minimum speed and within 500 m. Check the AT-AT and Hailfire droid if the event spawns them.

- Confirm a free patrol can fire bolts at a hostile ship. While attacking a tower, player or ground NPC, it should stop firing at ships. Check that switching to ground combat cancels pending ship damage.
- Check that dead patrols, player-owned vehicles and unrelated NPCs stay out of hostile cycling. End the invasion and check that surviving patrols cannot deal or receive atmospheric damage.
- Repeat a normal ground kill and verify existing invasion credit and cleanup. Compare with a ship kill and record any differences.

### Invasion patrol and objective regression checks

Start a fresh invasion with completed construction. Test both faction directions. Record the city, defending side, ground declaration, ship declaration, speed, distance, target and observed HP change.

- Select a rat with X while hostile combatants are nearby. T and reverse enemy cycling should immediately enter the combat list and stay there through wraparound. Tab should select the nearest eligible combatant. Once only practice targets remain, T and Tab should select rats again. Y should always traverse the full list. Player-only cycling must exclude patrols.
- Select a walker with X. Compare front, flank and steep overhead passes against its torso. Verify actual HP loss and Combat chat. Check both vehicle hit points and creature health according to the target type. Repeat against a soldier who has no current ground opponent. Confirm a single hit produces one damage report and that the final hit triggers normal death and cleanup once. Repeat behind cover and with a clear miss. Check that a neighboring walker does not take splash damage.
- Find an opposing soldier from a regular assault or defense patrol. Verify cycling, damage, a lock warning and countermeasures. Time successive infantry warnings from multiple soldiers against one ship. Each accepted infantry warning starts a random 24–36 second cooldown shared by all soldiers targeting that ship. Countermeasures preserve it. The next warning may take longer. Turret warnings and other ships have independent timing. Have a ground player engage the soldier during a lock. Verify it cannot damage a ship while fighting on the ground. Check ordinary ground rewards and confirm no launcher drops.
- Check infantry warnings at 200 m and just outside it. Fly beyond 200 m during the three-second warning and again during missile flight. Neither attempt should cause damage. Confirm ship guns, walkers and turrets retain their prior ranges.
- With return fire diagnostics enabled, compare `GCW_SOLDIER_LOCK` and `GCW_SOLDIER_LAUNCH` across several passes. Check for varied speeds of 75–100 m/s. At 150 m, expect 1.5–2 seconds from launch to impact on a stationary ship.
- Test completed hostile vehicle points, barricades and towers. Verify HP loss, destruction, credit and cleanup. These objectives should never fire. Friendly structures, construction pylons, damaged vehicle quest props and minefields should remain excluded.
- End the invasion during combat. Check that old targets stop receiving damage and delayed attacks no longer resolve. Verify normal space targeting outside the atmosphere.

### Kuat movement and objective follow-up

- MotionQA confirmed two Rebel soldier kills and one AT-XT kill. The walker was stationary in the matched samples. Retest a moving walker and compare both factions.
- Known issues include one reported client pause and possible remaining NPC position jumps. Correlate frame time, object removal and movement updates before changing interpolation again.
- All 12 Rebel vehicle points in the Imperial pilot trace were marked, but the client reported `enemy=0` and `attackable=0`. Compare server PvP eligibility with client flags on completed enemy points and barricades. Verify cycling, manual selection, damage and destruction from both sides. Preserve friendly and construction exclusions.
- Compare solo GCW balances before and after an eligible ground kill and an equivalent airborne kill. Verify the credited character and any modifiers. Check walkers separately and rule out duplicate awards.

### Objective and damage QA candidate

Kuat confirmed soldier GCW credit and selection of hostile Rebel vehicle points. Several ship collisions above the speed threshold produced no reported damage. The follow-up switches static objectives to immediate damage with the standard object damage and disable callbacks.

Use `SwgClient_MotionQA_r.exe` with native server `1d3acd55`, DSRC `ca7dd183d` and serverdata `4c1ff7c28`. Start a fresh invasion so completed objectives register with the same PvP override used by GCW towers. Check `GCW_OBJECTIVE` for the actual and expected faction, then compare the client flags. Test an Imperial pilot against a Rebel vehicle point first. Reverse factions to check hostile barricades, turrets and towers.

For completed enemy vehicle points, boss vehicle points, towers and barricades, check `GCW_OBJECTIVE_HIT` for a health reduction and one matching combat message. Kuat confirmed vehicle point damage at 4,500 per hit before scaling. The new QA setting applies 10x to invasion barricades, vehicle points, boss vehicle points and invasion turrets. Check `HQ_RETURN_FIRE` for turrets. A 4,500 base hit on a fresh 500,000 HP vehicle point should leave 455,000 HP on Kuat and 495,500 HP with the live default. Repeat at two valid speeds and verify the damage stays the same. Confirm the last hit reports only remaining HP and the objective disappears once. Verify friendly, invulnerable and expired objectives take no damage.

Ship gun damage scales with ship speed at impact for registered invasion soldiers and mobile vehicles. Use ordinary ship components and compare `base` and `requested` in `GCW_PATROL_HIT`. Interpolate between rows and round to whole damage. Remaining health limits credit.

| Speed (m/s) | Multiplier |
| --- | --- |
| 7 or below | Blocked |
| Above 7 through 10 | 1x |
| 30 | 1.5x |
| 60 | 2x |
| 100 and above | 3x |

In `serverdata/misc/override.cfg` under `[GameServer]`, `atmosphericFlightPveShipToGroundDamageMultiplier=1` is the live default. Missing, nonnumeric, nonfinite and nonpositive settings fall back to 1. The Kuat QA image sets this to 10 for faster testing. For mobile patrols, multiply the speed factor by this setting before rounding. Check `pveMultiplier` in the hit log. At 10 m/s a 4,500 base hit requests 45,000 on Kuat. At 100 m/s it requests 135,000. The minimum speed still applies. Restore 1 for ordinary equipment balance tests.

Check a mobile patrol at 45 m/s (1.75x speed bonus). Verify ships, players, womp rats, towers and player-base defenses receive neither multiplier.

For a solo eligible patrol kill, check `GCW_PATROL_CREDIT` against damage taken and `GCW_PATROL_AWARD` against the character's GCW balance. The first records kill participation, the second records the normal reward path. Check a mixed ground and air kill for duplicate credit. At level 90 the ordinary NPC level cutoff is 78. Base awards are 5, 10 and 25 for normal, elite and boss NPCs. No extra Special Forces multiplier is introduced. Verify tangible vehicle deaths separately.

### Kuat follow-up after the 10x objective pass

Kuat recorded 70 unique patrol targets reduced to zero health and 12 vehicle points destroyed by the pilot. The normal patrol award path logged 24 positive adjustments totaling 2,475 GCW points. This was a QA loadout and multiplier test. Repeat with ordinary equipment at 1x for balance.

- Use `SwgClient_HudQA_r.exe` with client-assets `ca4a1351`. Check the radar coordinates and height above terrain while crossing a ridge. Compare an eligible soldier's overhead distance with its target panel. Both should use the ship's world position. With network IDs enabled, the line containing a process number in parentheses and a long object ID is debug text. Check for overlap and stray digits during a long flight. Check terrain occlusion separately.
- Check red incoming atmospheric damage and yellow outgoing ship-gun damage in Combat. With DSRC `0df3d8076`, check a launcher hit from both players' perspectives. The pilot receives red and the launcher user receives yellow. Verify the following line resets to its normal color.
- The Frog shows a 30-minute combat countdown. The QA cleanup deadline is 60 minutes and 30 seconds from initial startup or 30 seconds before the next scheduled invasion, whichever is earlier.

### Rebel offensive on Kuat at 25x

This pass supersedes the earlier tower exclusion. With server `d25e9c73` and DSRC `2e7dd8485`, completed invasion towers also receive the PvE multiplier. Player bases remain excluded.

- [ ] Compare ground and pilot credit with the general's turret and barricade destruction quests active. Check the attacker list before destruction, task progress, and a single award at quest completion (250 GCW base, 2x Special Forces). Repeat without the quest and with mixed contributors. The ship damage paths may omit the pilot from the quest attacker list.
- [ ] Verify tower destruction increments the invasion items-destroyed statistic when eligible. Vehicle spawn point destruction stops reinforcements. Neither handler grants immediate GCW points. Check these separately from mobile NPC kill awards and final invasion rewards.
- [ ] Reproduce the intermittent lower HUD target marker and flashing duplicate above it in the Firespray cockpit. Sweep the aim slowly down across the bottom edge and back up. Watch for the lower marker and a second one flashing above it as the normal reticle reaches the joystick dead-zone limit. Compare the projected atmospheric aim point with the constrained reticle center. Compare the same pass in another ship. Record a short clip during banking, target loss and destruction. Compare the projected aim helper, selected target brackets and radar. Confirm a lost target leaves no stale brackets.

## 3. Add the NPC attack override and retaliation

Keep existing eligible wild rat and womp rat handling in code, including collection credit, exclusions and no loot. Ignore conflicting table rows. Players, ships and structures use their own rules.

[Server setup and first flight](SLICE_3_NPC_TARGETS.md). Kuat confirmed selection with X, missile return fire and a ship kill against an ordinary Rebel trooper after the self-ownership fix. Only one target qualified in that group. The expanded QA table adds 80 crackdown variants for multi-target testing. Use the optional `min_pvp_status` column for open-world Combatant combat. Verify both directions of fire and protected areas in S10. Community defaults remain disabled. Verify cycling, repeat selection after a kill and actual corpse access on both sides. A handheld prop, a dedicated launch animation and non-humanoid responses remain follow-up work.

| Column | Meaning |
| --- | --- |
| `npc_id` | Exact definition name or soldier AI group selector `social:imperial` or `social:rebel`. |
| `response` | `launcher` for eligible armed faction NPCs. |
| `can_attack` | Allow atmospheric attacks when faction, encounter and protection checks also pass. |
| `can_drop_loot` | Allow ordinary loot processing for an eligible atmospheric kill. Never guarantee a drop or change ordinary ground kills. |

Absent, conflicting or malformed rows grant no new access. Reject loot-only entries. Protect pets, mounts, owned creatures, noncombatants and protected quest actors. Enable armed faction NPCs together with their ability to respond to ships. Check friendlies, hostile patrols, event actors and duplicate rewards. Confirm loot attribution for a pilot and a manual gunner separately.

### One active target per NPC

An NPC fighting a ground player or another NPC cannot also attack a ship. While engaging a ship, the NPC cannot attack a ground target or another ship. Use one shared target and attack cycle for both kinds of combat. A pause between attacks does not free the NPC to engage a second target.

When switching targets, end the previous engagement and cancel any pending action that has yet to fire. Recheck the active target before resolving a queued action. Switching targets must preserve the existing cooldown.

**Bestine check.** Observe a soldier fighting a ground NPC while a hostile fighter passes overhead. Repeat with a ground player when available. Then check the reverse order and switch targets during an attack windup. Verify the soldier only attacks the current target and never runs two attack cycles.

### NPC responses and presentation

For new NPC entries, require a working response before enabling atmospheric attack or adding the NPC to combat cycling. Use a response profile instead of a yes/no retaliation flag. An individual denial takes precedence over a broad allowance. Keep existing rat behavior separate. Temporary cooldowns do not change eligibility.

- **Faction humanoids.** Prototype one soldier with a launcher ability. Display a temporary visual prop, play a compatible firing animation and synchronize it with the existing missile effect. Restore the normal appearance on completion, interruption, death or despawn. Keep the prop out of inventory, equipment rewards and loot, including when the NPC allows ordinary loot.
- **Creatures.** Leave Krayt dragons protected until a creature-specific response is working. A thrown rock with an existing creature motion is one option to evaluate. Avoid enabling a whole species before checking its variants.
- **First launcher test — Bestine invasion.** Use Imperial defenders and a Rebel pilot. Confirm the patrol NPC definition in the running event before enabling the prototype. Start with `gcw_city_imperial_1`, the sole low-tier Imperial entry in `systems/gcw/gcw_patrol.java`. Keep the trial limited to one event NPC. Record the NPC name and distinguish its warning and visual from nearby HQ or invasion turret effects. Verify event cleanup removes the temporary appearance and ends the ability.
- **Solo check.** Watch the same action from the cockpit and on foot in separate runs. Verify both views show one launch, the normal appearance returns and the launcher never appears on the corpse. Repeat with ordinary loot enabled and disabled.

## 4. Integrate the three GCW environments

| Environment | Work and acceptance checks |
| --- | --- |
| City invasions | Connect invasion defenses separately from player HQs. Check construction, active combat, faction changes, cleanup, objectives and participation credit. Ended events must leave no attackable remnants. |
| Battlefields | Keep matches ground-only. Check participant protection, named and legacy regions, high overflight, launch, landing and cleanup. Outside ships must not bypass enrollment. |
| Restuss on Rori | Trace `stage_two_controller.java` attaching `pvp_region.java`. Verify creation and deletion on the running server, including after restart. Check the named event region and faction handling rather than relying on the static map or hardcoded coordinates. |

For each environment, test launch, crossing in both directions, landing, reconnect and destruction. Validate the pilot, each gunner and passengers separately. Preserve identities and keep the crew together on a denied landing. Verify consent, friendly fire, player counterplay and credit without duplicate awards. An absent or inactive controller cannot grant event privileges.

## 5. First refinement pass in Slice 3

### Candidate and server settings

[Patch notes](SLICE_3_BETA_PATCH_NOTES.md) · [Community tests](SLICE_3_BETA_TEST_PLAN.md) · [Bug report](SLICE_3_BUG_REPORT.md)

Tuning baseline revisions are DSRC `ce0de6352`, serverdata `d2a6a61d9` and client-tools `42c3b6b1b`. The KeysQA executable matches the release build. Run `bash tools/linux/test-atmospheric-tuning.sh /path/to/dsrc` with Java 11 or later. The staged image passed 87 isolated arithmetic and fallback checks. Live flight, weapon balance and multiplayer credit still need field tests.

Use the following settings in `serverdata/misc/override.cfg` under `[GameServer]`. Restart the game server after editing. Missing, nonfinite or out-of-range values use their individual defaults. Reversed soldier speed or cooldown bounds reset both endpoints to defaults.

| Setting | Default | Behavior |
| --- | --- | --- |
| `atmosphericFlightMinimumAttackSpeed` | 7 | Ship speed must strictly exceed this nonnegative value in m/s. Zero still requires movement. |
| `atmosphericFlightPveShipToGroundDamageMultiplier` | 1 | Positive factor for patrols, invasion turrets and eligible objectives. Kuat overrides this to 25. |
| `atmosphericFlightPveGroundToShipDamageMultiplier` | 1 | Positive factor for automated atmospheric bolts and missiles, including HQ defenses. Player launchers are unaffected. |
| `atmosphericFlightNpcMissileDamageMultiplier` | 1 | Positive factor up to 1000, applied before the incoming multiplier. For example, 100 × 1.25 × 0.5 gives 62.5 damage before ship defenses. |
| `atmosphericFlightSoldierRange` | 200 | 1–500 m at scan, warning, launch and impact. |
| `atmosphericFlightSoldierMissileMinSpeed` and `atmosphericFlightSoldierMissileMaxSpeed` | 75 and 100 | 1–1000 m/s. Invasions sample the interval. Restuss uses high, midpoint and low for light, standard and heavy. |
| `atmosphericFlightSoldierLockMinSeconds` and `atmosphericFlightSoldierLockMaxSeconds` | 24 and 36 | 1–3600 seconds, rounded to whole seconds. Shared per ship across soldiers. Existing missile cooldowns still apply. |

### QA regressions and flight pauses

On the mechanical drive, the tester reported fewer pauses after disabling atmospheric target diagnostics and enabling character LOD. Both settings changed together. Compare an SSD using the same client settings and route before attributing the improvement to any one cause.

- [ ] Collect atmospheric flight regressions using the bug report template. Track unrelated QA bugs separately.
- [ ] Repeat the same low flight over Restuss with character LOD management enabled and targeting diagnostics off. Use the same client, route and troop density. Compare the first pass with a repeat pass, then cycle targets and fire. Note whether the whole frame freezes or only NPC motion stops. Record times for comparison with server logs.
- [ ] If pauses persist, measure frame times and asset loading before changing interpolation or visibility range. For a controlled comparison change one option at a time between launches.

### Minimum attack speed

- [x] Make the shared ship-to-ground attack threshold configurable. Preserve the default of strictly above 7 m/s. Keep target selection available while stationary. Test below, at and above the threshold against players, rats, soldiers, vehicles and objectives. Check that the warning matches the setting and ordinary space combat stays unchanged.

### Patrol damage

Review the patrol damage curve with standard ship components.

### Fractional damage multipliers

- [x] Accept positive, finite floating-point values for ship-to-ground PvE damage, incoming PvE damage to ships and any NPC missile damage multiplier. Use 1.0 for missing or invalid settings. Keep fractional precision when combining modifiers and round only the final damage if whole points are required.
- [ ] Test each setting independently at 0.5, 1.0, 1.25 and 2.5. With other modifiers at 1.0, a 100-point hit should yield 50, 100, 125 and 250 points respectively.

### Incoming PvE damage to ships

- [x] Add a server setting for damage that ground NPCs and automated turrets deal to player ships in atmosphere. Use 1× as the default and fallback. Keep it independent of the ship-to-ground multiplier.
- [ ] Test incoming bolts and missiles with standard ship components at 0.5×, 1× and 2×. Verify the multiplier applies once per hit and leaves player attacks and space combat unchanged. If a missile-specific modifier is added, document and test how the two settings combine.

### Infantry missile tuning

Keep the existing missile damage and delay settings. Check their interaction with range, speed and shared cooldown settings. Keep invasion turret missile redesign separate.

- [x] Add server configuration for infantry range and missile speed variation. Keep 200 m and 75–100 m/s as defaults and fallbacks for invalid settings.
- [x] Make the shared cooldown configurable. Randomize the interval between warning starts within the configured limits, defaulting to 24–36 seconds per ship. Preserve the countermeasure window and any remaining cooldown after a broken lock.
- [ ] Verify bounded damage variation and the existing NPC missile damage multiplier. Default the multiplier to 1×. Keep invasion turret variation within the selected missile type's limits before scaling. Keep this setting independent of the ship-to-ground PvE multiplier.
- [ ] Test two soldiers against one ship, two ships independently and a turret firing during the infantry cooldown. Compare results with standard ship components.

## 6. Follow-up after community testing

### Invasion turret missiles

Use the [Hotfix 21.3 notes](https://swglegends.com/wiki/index.php?title=Hotfix_21.3) as the baseline for invasion turrets on both sides. Keep soldier and player-base tuning separate.

- [ ] Select from the 12 non-bomb missile types. Exclude Space Bomb I and II. Randomize stats within the chosen type's limits and weight selection toward higher damage. Apply any configured damage multiplier once.
- [ ] Favor larger, slower, closer ships. Within 500 m, let fast, distant, small craft avoid some launches. At close range or low speed, always attempt a launch when otherwise eligible. Tune those thresholds during testing.
- [ ] Preserve countermeasures and shared cooldowns. Test different ship sizes, speeds and distances, and verify the chosen missile type and stat ranges in QA logs.

### Optional ship-to-ground weapons

Keep ship guns as the default. Treat bombing and guided strikes as independent server extensions. Missing or invalid settings disable the corresponding extension. Leave ordinary space combat, ground launchers and turret return fire unchanged.

- [ ] Complete atmospheric bombing behind the existing `[GameServer]` setting `atmosphericFlightSpaceBombsEnabled=false`. Test Space Bomb I and II with a Y-wing and TIE Bomber. Define blast radius and damage falloff. Check each affected target independently at impact, including splash after a miss.
- [ ] Add a separate `[GameServer]` setting `atmosphericFlightShipToGroundMissilesEnabled=false` for guided attacks against hostile installed HQ turrets and active invasion turrets. Review other destructible objectives individually before enabling them.
- [ ] Test both switches off, each alone and both on. Enforce faction, PvP and event eligibility, including when an event ends during flight. Keep friendlies, HQ buildings, minefields and ground-only objectives protected. An HQ must still be finished on foot.

### Optional atmospheric impact radius

- [ ] Keep single-target aim tolerance separate from area damage. Preserve existing collision geometry, cover checks and the 1 m womp rat tolerance.
- [ ] Evaluate independent server settings `atmosphericFlightShipToGroundGunSplashRadiusMeters` and `atmosphericFlightShipToGroundMissileSplashRadiusMeters`. Both default to 0.0 (direct hits only). Accept bounded finite distances in meters. Fall back to zero for invalid input. Test guns first and evaluate guided missiles separately. Keep bombs and ship-to-ship combat independent.
- [ ] Use a server-confirmed impact point. Preserve direct damage, exclude the direct recipient from splash and apply distance falloff once per eligible secondary target. Recheck line of sight, faction, event and target permissions per recipient. Never grant additional target types or duplicate kill or quest credit.
- [ ] Verify zero matches current behavior. Test cover, near misses, clustered enemies, protected players, minefields and server load during sustained fire before selecting upper bounds.

### Community test of splash damage

- [ ] Once implemented, invite community testers to compare direct hits only (both radii zero) with 2 m gun splash and 5 m guided missile splash on the sample server. Enable one at a time, then both. Keep these experimental values out of the shipping defaults.
- [ ] Repeat the same pass against isolated and clustered objectives on both sides. Report ship, weapon, settings, target, distance, damage lines, unexpected hits through cover and any pauses during sustained fire. Check that a direct hit never receives a second damage entry from its own splash.

### Pilot participation in existing invasion quests

Apply the same quest requirements, contribution rules and rewards to eligible pilots, manual gunners and ground players. The method of destruction alone must not change credit. Keep the existing quest list and objectives unchanged.

- [ ] Start with the general's turret and barricade destruction quests. Compare ground and airborne progress through completion. Trace the attacker list and quest signals for direct hits, splash and mixed contributions.
- [ ] Verify tower destruction retains its existing invasion statistic. Only grant quest progress where an existing task counts the same action on foot.
- [ ] Ask community testers to compare both factions with and without the relevant quest active. Check quest counters and rewards for duplicate credit, friendly structure destruction and event cleanup.

### Bomber air-to-ground missile bonuses

- [ ] Identify eligible bomber chassis in a server datatable. Apply one of two independent `[GameServer]` multipliers to guided ship-to-ground missiles only. Both accept positive finite floats and default to 1.0 for missing or invalid values.
  - `atmosphericFlightBomberMissileVsNonPlayerMultiplier=1.0` covers eligible NPCs, NPC vehicles and destructible ground objectives.
  - `atmosphericFlightBomberMissileVsPlayerMultiplier=1.0` covers eligible ground players, including eligible mounted players.
- [ ] Select the multiplier by the actual damage recipient after server eligibility checks. A PvP event does not turn an NPC into a player. Apply the bonus once, preserve normal damage reductions and round only at the end. The settings grant no new targets.
- [ ] Test with distinct fractional values against each target class and repeat with a fighter as a control. Verify independent fallback to 1.0 and no change to bombs, guns, ground launchers or ship-to-ship missiles.

### Countermeasure lockouts

- [ ] Configure PvE missile lockout in seconds by countermeasure type. After a successful break, prevent all atmospheric NPC missile sources from acquiring that ship until the protection expires. Use the longer of the existing cooldown and the type-specific deadline. Default every type to 0 seconds. Missing or invalid settings also fall back to 0. Zero disables only the extra lockout. A successful countermeasure still breaks the current lock and preserves the normal cooldown. Test two positive durations, zero, missing and invalid settings, overlapping sources, expiry, and an unaffected second ship. Bolt fire continues normally.
- [ ] Give atmospheric PvP a separate lockout in seconds per countermeasure type. Default to 0 (disabled), including missing or invalid settings. Do not inherit PvE values. During protection, a pending player shot waits to acquire lock. After expiry, recheck eligibility and acquire a valid lock before firing. Cancel if the target becomes invalid or the player cancels. Consume ammunition and start refire only when firing. Test PvP and PvE independently with either timer disabled.

### Other refinements

Review the atmospheric enemy selection preference for a client option. Preserve the tested default where Tab and T fall back to practice targets only when no eligible combatant is available. Keep Y and X available for manual selection.

Measure blaster bolt impact behavior before changing the default. Distinguish a wider single-target hit from a blast radius that damages multiple eligible targets. The current default is direct hits only. Compare NPC, player and objective results separately.

After community feedback, decide which settings server owners should control, their defaults, bounds and reload behavior. Keep the NPC table separate from global tuning. Revisit Special Forces donations, HUD feedback, launch and landing edge cases, and known player interaction issues.
