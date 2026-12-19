# Atmospheric flight | Slice 3 beta patch notes

**Atmospheric flight is on by default.** Pilots can join city invasions from the air and fight over active Restuss. Ground troops can fire back. Bring countermeasures and keep moving during gun passes.

[Choose a test](SLICE_3_BETA_TEST_PLAN.md) · [Report a problem](SLICE_3_BUG_REPORT.md) · [Configure optional NPCs](SLICE_3_NPC_TARGETS.md)

## Where you can fight

| Location | Who can engage | What ship guns can hit |
| --- | --- | --- |
| Bestine, Dearic and Keren | Matching ground and ship Special Forces during invasion combat | Opposing troops, invasion vehicles, turrets, barricades, towers and vehicle spawn points. Destroying a vehicle point stops its reinforcements. |
| Active Restuss on Rori | Matching ground and ship Special Forces | Eligible opposing players and event troops, including Rebel commandos and Imperial dark troopers. The Emperor’s Hand stays protected. |
| Ground battlefields | Ground participants only | Participants are protected from ships, including shots fired from outside. Launching inside and low fly-ins are blocked. High overflight remains available. |
| Open world | Existing faction and PvP rules apply | Eligible opposing Special Forces players and faction base defenses. Ordinary faction soldiers are **off by default**. Womp rats remain available for Ship Gun Mastery. |

Player-owned vehicles do not become invasion objectives. Friendly units, recruiters, pets and protected encounters stay excluded. Faction base defenses still require Special Forces. See the [base combat guide](SLICE_2_BETA_PATCH_NOTES.md) for turret and minefield rules.

### Flight boundaries

- **Restuss** has a 700 m flight boundary around the event. Without matching Special Forces declarations, stay at least 550 m above the terrain or one ship diameter, whichever is greater. The inner 400 m PvP region blocks allegiance changes. Leave the region before changing status.
- **Battlefields** require at least 500 m of clearance. Expect a warning and an upward correction if you fly too low.

## Getting into combat

Use the updated client and matching command table. Check your ground faction and status, then use `/spaceFaction` from the pilot seat.

| Command | Effect |
| --- | --- |
| `/spacePvpImperial` or `/spacePvpRebel` | Register the ship for Special Forces. Choose the same faction as your ground character and wait for confirmation before entering combat. |
| `/spacePvpNeutral` | Stand down or cancel a pending registration where permitted. Navy pilots return to their faction as Combatants. Privateers return to neutral. Ground status stays unchanged. |
| `/spaceImperialHelper` or `/spaceRebelHelper` | Privateers can register as matching Combatants without enabling space PvP. Allow 30 seconds. This is useful on servers that enable open-world soldiers. |

A ship cannot register against its pilot’s ground allegiance. Deep Space and Kessel block stand-down. Deep Space enforces zone-wide PvP.

### Targeting and weapons

- **T** cycles enemies, **Tab** seeks the nearest enemy, **Y** cycles the broader target list and **X** selects under the reticle. T and Tab prioritize combat targets over practice rats. Dead ground contacts clear from the HUD.
- Use **manually fired ship guns** against ground targets. Selection works while stationary. Damage requires a speed **above 7 m/s** at default settings. Guided ship-to-ground missiles and bombing are outside this release.
- Infantry can lock within 200 m. A three-second warning gives you time to use countermeasures or fly out of range. Soldiers share a randomized 24–36 second lock interval per ship. A soldier already fighting on the ground should stay in that fight.
- Incoming damage appears in red and outgoing damage in yellow in Combat chat. Eligible GCW awards appear in System and Combat chat. Both messages describe the same award. The PvP credit fix includes qualifying ship attackers beyond the usual 80 m ground search.

## Server defaults

| Setting | Community default |
| --- | --- |
| Atmospheric flight and atmospheric PvP | On. Individual PvP eligibility still applies. |
| Launch altitude | 100 m |
| PvE ship-to-ground, PvE ground-to-ship and NPC missile damage | 1× each |
| Infantry missile speed | 75–100 m/s |
| Collision damage, space bombs and atmospheric ships with interiors | Off |
| Ordinary faction NPC overrides | Off. Event troops and womp rats use their own rules. |

Server owners can [enable individual armed soldiers or soldier groups](SLICE_3_NPC_TARGETS.md), choose a minimum status and allow or suppress normal corpse loot. Only an explicit `combatant` entry permits Combatant engagement. Missing or invalid minimums require Special Forces. Active invasion areas and Restuss keep their restrictions. The QA target list and accelerated damage settings are separate from these defaults.

## What we need help testing

Please try [one flight or one multiplayer check](SLICE_3_BETA_TEST_PLAN.md). We especially need reports on distant PvP kill credit, damage with ordinary ship components, invasion objective credit and faction protections.

Known issues include brief pauses during low passes, an intermittent duplicate marker near the bottom of the Firespray HUD and blocked NPC conversations while holding the atmospheric launcher. Unequip the launcher to talk. Include your location, ship and target in a [bug report](SLICE_3_BUG_REPORT.md).
