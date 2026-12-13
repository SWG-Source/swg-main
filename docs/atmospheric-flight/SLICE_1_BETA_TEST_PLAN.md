# Atmospheric Flight — Slice 1 Beta Test Plan

Use this plan with the [beta patch notes](SLICE_1_BETA_PATCH_NOTES.md). Record a result for each case as **Pass**, **Fail**, or **Not run**. Feature-branch results are useful background. Run the smoke tests against the merged build before opening the beta.

## Setup

- Build and deploy the beta from `master` after the slice 1 PRs are merged. Record the server image, component revisions, published client-assets revision, and Release/Win32 executable SHA-256. Install the matching client package, including the launcher template, command table, and localized strings.
- Record the enabled planets and PvP, ship interior, collision self-damage, and pilot space-bomb settings. Run ground combat in an ordinary outdoor area on an enabled planet. Use Corellia for the GameServer boundary tests if the beta has the two-server setup.
- Prepare two opposing faction characters with Special Forces available, a neutral or non-consenting character for negative cases, a fighter, and a supported ship with an interior. Add a gunner and standing passenger for crew tests. Start rat checks with a Vaksai and Heron’s QA gun, then repeat with another chassis or gun.
- Bring credits and two types of crafted ordinary missile packs. Use the character-builder frog when a QA copy or supplies are needed. Use faction recruiters to verify the real purchase path. Add a mastered Commando and a regular character for the space-bomb pack checks.

## Before opening the beta

1. Launch a fighter, verify the atmospheric circle, land and relaunch, then follow **Enter Space**. Fire ordinary space guns and a guided missile at an eligible NPC ship. Verify acquisition, visible shots, ordinary damage, and the absence of the atmospheric circle in space.
2. Buy and equip a launcher. Verify the Combat browser icon, drag the command to the toolbar, and use it against a valid airborne opposing Special Forces ship. Verify missile travel, one round consumed, and actual ship damage.
3. Shoot a selected wild womp rat while stationary, at **7 m/s**, and above **7 m/s**. Use measured speed for the boundary checks. Only the above-threshold shot should damage the rat. Kill it with ship guns and verify one Ship Gun Mastery increment and no loot or harvest.
4. Confirm that a permitted ship gun hit damages a ground PvP target above the speed threshold. Repeat against a non-consenting target and against the permitted target at or below the threshold. Verify zero damage in both negative cases.

## Flight, crew, and ship PvP

| Case | Run and verify |
| --- | --- |
| F1 — Flight and recovery | Launch with an ordinary player and confirm another player can see the ship. Follow ground waypoints past terrain and buildings, land and store, relaunch, and reconnect while airborne. Verify one recoverable ship and no stranded occupants. |
| F2 — Ship with interior | Accept a group launch and check boarding, pilot and gunner controls, standing passenger view, station changes, escape pod use, and landing. Include a mixed-faction crew and confirm personal factions stay intact and the ship retains its own combat identity. |
| F3 — Authority transfer | Cross the Corellia boundary in both directions with a fighter and a crewed ship. Verify controls, visibility, target brackets, gunner fire, and landing on the destination side. Repeat one pass after a reconnect. |
| F4 — Ship PvP | Try direct guns and a guided missile before consent, during valid PvP, and after removing consent. Only valid PvP should cause damage. Check shields, armor, components and chassis as applicable. Repeat from a manual gunner station. |
| F5 — Destruction | Destroy a consenting fighter after a boundary crossing and repeat with a pilot, gunner, and standing passenger in a ship with an interior. Confirm one destruction, transfer to space, one tow and repair, recovery for each occupant, and ship reuse. |
| F6 — Optional systems | With the pilot space-bomb flag enabled, aim Mk I/Mk II bombs at terrain and confirm ammo use, flight and impact effects, and zero damage to nearby objects. If collision self-damage is enabled, check terrain/structure contact affects only the qualifying fighter’s chassis and ship-to-ship contact damages neither ship. |

## Ground targets

| Case | Run and verify |
| --- | --- |
| G1 — Targeting and HUD | From a fighter pilot, ship pilot with a crew, and manual gunner, acquire a valid ground player and an eligible rat using the reticle and target cycling. Verify creature brackets, name/health placement overhead, and no ship component display on creatures. Include shallow and steep passes and try a second chassis. |
| G2 — Ground PvP exclusions | Separately remove consent, group with the ground player, exceed 500 m, or use a neutral, incapacitated, or battlefield target. Verify no damage. Try an eligible mounted player and verify the mount takes no damage. Ship missiles and automatic turrets must not damage ground players. |
| G3 — Rat exclusions and obstruction | Try an unrelated NPC, a pet, a Storyteller rat, and an indoor rat. Try a selected wild rat behind terrain or a solid structure, and try from beyond 500 m. Verify no damage. Repeat weapon checks with a ship missile, an automatic turret, and a manually operated gunner. Only an eligible, clear manual gun shot should count. |
| G4 — Rat damage and attribution | Compare before/after health for a nonlethal hit. Kill another rat from the ship and check one collection increment for the shooter only, including when a different player pilots. Wound a rat from the ship, finish it on foot, and verify ordinary loot/harvest and no ship credit for that kill. |
| G5 — Rat progression | Verify persistence after relogging and record milestone grants at 25, 50, 100, 250, and 400 where QA characters are available. Test a normal wild spawn and a mission-spawned rat of an eligible type. Record any differences in credit, rewards, or visibility. |

## Shoulder-fired launcher

| Case | Run and verify |
| --- | --- |
| L1 — Recruiter | Buy from each faction’s recruiter at Private or above. Check the displayed and charged credit price, accounting for recruiter discounts, and verify the launcher arrives empty. Try rank zero, the opposing recruiter, insufficient credits, and full inventory. A rejected purchase must leave credits and inventory intact. |
| L2 — Ammunition | Load each ordinary pack type and compare ammo count, displayed damage, and refire with the pack. Verify the pack is consumed once. Test a mastered Commando and a regular character with a Mk I/Mk II pack, including transfer of an already loaded launcher. Only a mastered Commando can fire that loaded pack. |
| L3 — Controls | Fire separately with the radial, slash command, and toolbar from the Combat browser. Each valid shot should launch once after warmup and spend one round. Check empty ammo and unequipped attempts. Verify equipping the launcher does not bring up a ground targeting circle. |
| L4 — Eligibility and range | Test the closest/next/previous ship actions with multiple ships. Try valid opposing Special Forces ships at 499 and 501 m, a grouped pilot, same faction, covert/non-declared players, and a ship without a valid declared faction. Also try a landed or stored ship and ground targets. Invalid targets must not receive damage. |
| L5 — Warmup and impact | Put the target out of range or behind cover, remove its PvP eligibility, or unequip the launcher during warmup. A rejected launch must spend no ammo. After a missile has visibly launched, invalidate the target and verify no damage at impact. The spent round still counts. |
| L6 — Damage and cooldown | Check visible missile travel and actual shield/armor/component/chassis loss as applicable. Test independent pack-derived cooldowns on two launchers. A third launcher must wait until one cooldown expires. Check nearby players, creatures, and structures for any splash. |
| L7 — Recovery and regression | Try the launcher after relogging and against a fighter across a GameServer boundary. Check destruction/recovery with a crewed ship. If a legacy launcher is available, verify replacement preserves ammo and cooldown and does not duplicate the item. Confirm stock Commando ground weapons still work. |

## Reporting

Include the case ID, result, exact build and planet, ship and station, weapon or pack, target type and faction/PvP/group state, range and speed, steps, and exact messages. For misses, add the angle and any nearby terrain or structure. For damage checks, report before/after health or ship condition, plus ammo and collection changes where relevant. Video or screenshots help distinguish visual effects from server damage.

Report unauthorized damage, incorrect ammo or credit deductions, duplicate collection awards, stranded occupants, crashes, and ordinary space-combat regressions before widening the beta. Log the known launcher conversation and steep-aim issues separately unless their behavior has changed.
