# Atmospheric flight | Slice 3 beta

**Community test candidate** · [Pick a test](SLICE_3_BETA_TEST_PLAN.md) · [Report a bug](SLICE_3_BUG_REPORT.md)

## Where to fly

**City invasions.** Fly for either faction at Bestine, Dearic or Keren during active combat. Ship guns can hit eligible enemy troops, invasion vehicles, turrets, barricades, towers and vehicle spawn points. Player vehicles do not become invasion targets. Expect hostile ground fire, incoming missile warnings and countermeasure opportunities. Soldiers already fighting a ground target should not attack your ship at the same time.

**Restuss on Rori.** Declare ground Special Forces and register the same faction on your ship before entering. Use `/spacePvpImperial` or `/spacePvpRebel`. Pilots can stand down with `/spacePvpNeutral` outside the restricted region. Faction pilots retain their faction. A neutral pilot returns to neutral. Crossing factions is blocked.

- Low flight requires matching declarations. Other ships must stay at least 550 m above terrain or one ship diameter, whichever is greater, inside the 700 m flight boundary. The inner PvP region is 400 m. Changing allegiance there is blocked.
- Ship guns can hit eligible opposing players, event troopers, Rebel commandos and Imperial dark troopers. The Emperor's Hand and other protected encounters remain ground fights.
- Eligible NPC kills grant GCW. The PvP fix includes confirmed ship attackers missed by the 80 m ground search. Level, faction and daily reward rules still apply. We need help checking live player kills.

**Battlefields.** Matches stay ground-only. Check that launching, low fly-ins and shooting participants from outside are blocked. High overflight remains available.

## Optional faction soldiers

Server owners can [enable armed NPCs by name or soldier group](SLICE_3_NPC_TARGETS.md) and choose whether ship kills allow normal loot. The community default keeps ordinary NPC targeting off. Womp rats, invasions and Restuss keep their existing rules.

**Open-world Combatant flight.** With the updated client, Combatants can fight opposing soldiers marked `combatant` and receive return fire without declaring space PvP. Match your ship and ground faction. Older tables and unspecified minimums still require Special Forces. Player PvP, faction bases, Restuss, active city invasions and battlefields retain their restrictions.

**Kuat QA** now includes 36 Rebel and 44 Imperial crackdown soldier variants alongside the original Rebel trooper and stormtrooper. This includes Rebel recruits near Anchorhead. Eligible soldiers can return fire with missiles. Rebel ship kills of Imperial soldiers suppress corpse loot. Imperial ship kills of Rebel soldiers allow normal loot rolls. These settings exercise both loot policies. Recruiters, even those in uniform, remain protected.

We fixed an ownership check that skipped ordinary soldiers whose owner ID matched their own ID. Pets and NPCs owned by another character remain protected.

## Cockpit changes

With default bindings, T cycles enemies, Tab seeks the nearest enemy, Y cycles the broader list and X selects under the reticle. T and Tab favor combat targets over practice rats. A dead ground creature should clear from the HUD. Airborne GCW awards appear in System and Combat chat. Compare the actual point change to both messages.

Keep moving faster than 7 m/s with default settings to damage ground targets. The threshold does not prevent selection. Use manually fired guns. Guided ground attacks and bombing are outside this test.

## Balance and known issues

- Community damage multipliers default to 1×. Kuat uses 25× outgoing damage against selected PvE targets for quicker QA. That setting does not boost damage against players, player HQs or ships. Report the server and ship equipment with balance feedback.
- Infantry normally engages within 200 m. Missile speeds range from 75 to 100 m/s. Soldiers share a randomized 24–36 second lock interval per ship. A three-second warning gives the pilot time to use countermeasures.
- Watch for brief pauses during low passes and a duplicate target display near the bottom of the Firespray HUD. Equipping the atmospheric launcher may block NPC conversation. Unequip it as a workaround.
- Arbitrary creature attack and loot overrides, new bomber weapons and expanded quest credit are outside this candidate.
