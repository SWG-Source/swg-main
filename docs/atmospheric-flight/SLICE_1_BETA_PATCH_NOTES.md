# Atmospheric Flight — Slice 1 Beta Patch Notes

This beta brings atmospheric flight and combat to enabled planets. Use the beta client and server built from the merged `master` revisions. The beta announcement will identify the server, enabled planets, and client package.

## Flight and crew

- Launch supported fighters and ships with interiors from supported ground launch locations. Use the group launch invitation to bring passengers aboard a supported ship with an interior. Crew can fly, operate a gunner station, or ride as passengers.
- Fly over terrain and settlements, use ground waypoints, and land to return on foot and store the ship. On supported routes, climb to the **Enter Space** transition and choose a destination. Plan to return through the normal space travel and landing flow.
- The small cyan gun aiming circle appears for pilots and gunners in atmosphere. Ground target names and health appear above their targets.
- Destroyed occupied ships use the space recovery flow for tow and repair.

## What can be attacked

| Target | Weapons and rules |
| --- | --- |
| Another airborne player ship | Installed ship guns and guided ship missiles where ordinary ship PvP rules allow. The ground launcher follows the stricter Special Forces rules below. |
| A hostile ground player | Manually fired ship guns from a pilot or gunner station. Requires ordinary PvP permission, a target outside your group and within 500 m, and ship speed **above 7 m/s** at the damage check. |
| Eligible wild rats and womp rats | Manually fired ship guns within 500 m and at ship speed **above 7 m/s**. Select the creature and use the cyan circle to aim. Terrain and structures can block shots. |
| Other ground NPCs, pets, Storyteller creatures, mounts, vehicles, buildings, and installations | Outside the slice 1 ship-weapon damage roster. A hostile player riding a mount can still be eligible separately. |

Missiles and automatic turrets are excluded from the ground-player and rat damage paths. If the server enables pilot-fired atmospheric Mk I/Mk II space bombs, they consume ammo and show terrain impact effects. Their blast damage is deferred.

Ship-gun rat kills advance **Ship Gun Mastery** for the shooter, once per kill. Milestones are 25, 50, 100, 250, and 400 kills. Ship kills yield no loot or harvestable resources. On-foot kills retain their ordinary rewards, including when a ship gun only wounded the creature.

## Shoulder-Fired Missile Launcher

1. Buy the **Shoulder-Fired Missile Launcher** from your Rebel or Imperial faction recruiter at **Private (rank 1)** or higher. The base price is **165,000 credits**, subject to normal recruiter discounts. The launcher is a recruiter purchase; its ammunition comes from crafted space missile packs.
2. With an empty launcher, choose **Load Missile Pack** from its radial menu. The pack supplies the ammunition count, damage, and refire time. Ordinary packs are available to any profession. Mk I/Mk II space-bomb packs require a mastered Commando for both loading and firing.
3. Equip the launcher and select an airborne enemy player ship within **500 m** and in line of sight. You and the pilot must be opposing Rebel and Imperial **Special Forces**, outside each other’s group. The ship must also have a declared faction matching its pilot. To cycle eligible ships from the ground, use `/ui action targetClosestEnemyShip`, `/ui action targetNextEnemyShip`, or `/ui action targetPreviousEnemyShip`.
4. Fire from the launcher radial, use `/fireAtmosphericMissile`, or drag **Fire Atmospheric Missile** from the Combat command browser to your toolbar. Firing takes about **2.5 seconds** to acquire the target, spends one round on launch, and starts that launcher’s cooldown. Up to two launchers can cool down at once. The missile damages only the ship it was fired at.

## Known issues and beta scope

- Equipped launchers can prevent click-to-talk with NPCs. Unequip the launcher before talking to a recruiter or another NPC.
- The missile is visible in flight. The firing character may show no launch animation. Incoming missile warnings and countermeasures are deferred.
- Steep shots at rats can be difficult even when the circle appears aligned. Include the ship, weapon, range, and angle if you report a miss.
- Restuss, advanced PvP regions, and battlefields are outside the supported beta. Faction-base combat, GCW airspace scoring, and combat against armed faction NPCs are planned for later slices.

See the [slice 1 beta test plan](SLICE_1_BETA_TEST_PLAN.md) for setup, scenarios, and reporting instructions.
