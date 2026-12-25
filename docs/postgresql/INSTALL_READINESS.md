# PostgreSQL release checks

**New installations use PostgreSQL 19 and 64-bit binaries. Existing installations retain their database and architecture.** Follow the [installation and upgrade guide](INSTALL.md) for Ant or the [Docker guide](../../docker/POSTGRESQL.md) for Compose.

PostgreSQL 16 was the original test baseline and the existing Compose image. There is no dependency on version 16. The new VM recipe and Docker project select major 19, the [current stable release](https://www.postgresql.org/support/versioning/) at the December 2026 review. Keep installing minor updates within that major. Never update an existing volume by simply changing its image tag. PostgreSQL 16 remains a compatibility target.

## Database compatibility

The [driver review](../../src/game/server/database/postgresql/docs/driver-review.md) records the Oracle comparisons, automated coverage, live bazaar and vendor transactions, and known differences. Repeat the packed-text checks on a clone of a representative server. Include a counted item, a sold item awaiting payment, a pending bid and a vendor offer. Check both bank balances, quantities, item ownership, descriptions, attributes and mail before and after a saved restart.

Test the [first update from the previous PostgreSQL build](INSTALL.md#first-update-from-an-earlier-postgresql-build) with a complete backup and matching binaries. Check that an interrupted update leaves the original format intact. Preserve the `public.swg_text_format` view during dump and restore.

## Release order

1. Publish and review `src/postgresql` first. The parent pins that commit. Keep the standalone Oracle build available through the transition.
2. Publish `swg-main/postgresql` with the matching source and the tested data revisions. Check that `CONFIGS_REVISION` in the [Docker build](../../docker/Dockerfile.postgresql) matches the `exe` revision in the parent. Verify a clean recursive clone and a first update from the old scripts. After source lands on `master`, verify the pin is reachable. If the source merge rewrote its history, repin to the resulting source commit. Repeat the tests on the proposed parent release. No operator should need to switch the source submodule by hand.
3. Build the new VM from that release with `SWG_INSTALL_BRANCH=master`. Test a separate copy. Ship the uninitialized image with PostgreSQL enabled, an empty `swg` database, the home Ant launcher, and a first login for `swg`. Keep the old Oracle image and backup instructions available.
4. Publish instructions for existing operators before changing the recommended download. The first parent pull must finish before Ant reads the new scripts. Original Docker users must preserve Station Chat before replacing their container. Conversion is a separate maintenance window.

## Checks for every release

Run [the Tumbleweed build check](../../tests/check-tumbleweed.sh) in CI with Docker, curl and a clean recursive checkout. It builds the PostgreSQL game image, checks its snapshot against the published repository and runs the regex, data and chat checks in a disposable container with networking disabled.

```sh
tests/check-tumbleweed.sh
```

For a paired release, set `TUMBLEWEED_SNAPSHOT` to the date in the prepared VM's `/etc/swg/tumbleweed-snapshot`. Retain the verified image ID, the VM, their `/etc/swg/build-packages.txt` files and the source revisions. Promote the pair only after the following checks pass. Keep the previous working images available since the snapshot archive rotates.

| Scenario | Required result |
| --- | --- |
| Cold boot | The database service starts without a login. The unprivileged game user can connect through the local socket. No game schema or configured checkout is baked into the image. |
| New installation | `ant swg` from the home directory fetches all six repositories and builds the native game, chat, Java and game data. The schema, world and templates commit together. `ant start` waits for player readiness. |
| Build or connection failure | A failed tool, partial output, wrong major, wrong cluster or missing database ends the operation. Retry works without losing chat or a previous build. Review any interrupted recovery directory. |
| Update | A stopped installation fast-forwards synchronously. Inspect `.swg/revisions` and the resulting binary. Preserve account rules, settings, limits, the ID allocator, operator templates and mail. Conflicting edits, ambiguous account IDs and incomplete migrations block deployment. |
| Gameplay | Create a character, send a letter, log out normally, request a final save and stop. Restart, select the character with the original account, read the letter and log out. Compare the [persistent state](../../src/game/server/database/postgresql/tests/capture_character_state.sql) including balances, inventory and variables. Inspect differences in the login time and any additions from scripts, such as [the space tutorial](../../dsrc/sku.0/sys.server/compiled/game/script/theme_park/newbie_tutorial/jtl_newbie.java) and its mail. |
| Optional Oracle migration | Rehearse from a restored copy. Confirm the destination is still empty, then commit and activate with the original chat backup. Verify all rows, sequence watermarks and integer ranges. Restore a PostgreSQL dump to a third database and compare the player again. Preserve the source for rollback. |
| Optional major upgrade | Keep the 16 project and volumes intact. Restore into a separate 19 project. Verify the saved account scheme, player state, mail and login before accepting new writes. |

### Automated tests

In a clean recursive checkout on Linux with Bash, Ant, Python 3, SQLite support, OpenSSL, Git and the [database test prerequisites](../../src/game/server/database/postgresql/README.md), run the following from the parent directory. The Docker suites create isolated scratch databases.

```sh
python3 -B -m unittest discover -s tests -v
cd src
bash game/server/database/postgresql/tests/run_ci_local.sh
SWG_PG_TEST_IMAGE=postgres:16-bookworm bash game/server/database/postgresql/tests/run_ci_local.sh
```

Run the [portable regressions](../../src/tools/ci/README.md) on both architectures, the legacy full-library tests on the 32-bit Oracle build, and the [mission response tests](../../src/tools/test-wire-compatibility/README.md) with matching libraries. Use separate build directories and disposable services.

## Verification record

### Tumbleweed snapshot 20261223

These checks used `src@984b7fe` and local mirrors of the review branches. The VM installed `swg-main@4829f5d` and updated to `b829b72`. The test world enabled Corellia and Tatooine.

| Environment | Evidence |
| --- | --- |
| Toolchain | The rolling Docker base reported 20261224 while the published OSS repository offered 20261223. After synchronization, the rolling and dated builds had identical manifests for all 300 RPMs. The VM and Docker both used GCC 16, OpenJDK 25, PCRE2 10.50 and matching SQLite 3.55 runtime and development packages. |
| Name filters | The legacy PCRE and PCRE2 builds agreed on all 15,550 results for 1,555 lowercased rules and ten sample inputs. The PCRE2 run also passed with AddressSanitizer and UndefinedBehaviorSanitizer. |
| Fresh VM | A six-vCPU, 8 GiB minimal KVM guest rebooted with PostgreSQL 19.0 enabled and an empty database. As `swg`, a clean `ant swg` took 32 minutes. It validated 63,894 TPF, 15,923 TAB and 336 MIF outputs and installed v272 with 60,543 template mappings. All 41 installer tests passed. |
| VM update | After simulating a removed JDK, `ant update_swg` refreshed the JNI cache and launcher paths. The four game configs, Station Chat database and sorted template mappings matched the original checksums. The database held 74 objects before and after reboot. The server reached player readiness in 32 seconds on first start and 34 seconds after reboot. Both runs completed a saved shutdown. |
| PostgreSQL 19.0 and 16.16 | The SQL integration suite, 149 native checks and 13 importer tests passed separately on both versions. The importer tests used synthetic Oracle rows and disposable PostgreSQL databases. |
| Docker game image | The rolling build passed `tests/check-tumbleweed.sh`. Its 80,153 compiled game files, 5,739 Java classes and `templates.sql` matched the VM byte for byte. Both Compose projects initialized and updated with the same 60,543 mappings as the VM, reached player readiness and completed a saved shutdown. |
| Docker restart | Updating each saved world preserved the Station Chat checksum and all 74 object IDs. After recreating the game containers, both servers reached player readiness again. The second save retained the 74 original IDs and added 21 objects on each server. |

### Earlier release checks

The December 2026 tests used isolated environments, synthetic players and local Git mirrors of the review branches and the proposed release. The base merges were `swg-main@59a3dd8` and `src@51b7890`, incorporating `master` at `901058d` and `69dc5af`. Data revisions were `dsrc@f3f61875b`, `configs@920845a` in `exe`, `serverdata@169a27866` and `stationapi@0245a63`. The installer records the exact revisions of each checkout. The Docker and Oracle gameplay tests ran on private networks with two planets enabled. The full-world tests ran in a VM.

| Environment | Evidence |
| --- | --- |
| Installer and database suites | 39 installer tests passed, including the first update from the old Ant launcher, clean and interrupted source checkouts, Docker commands and the foreground launchers. All seven database suites passed separately with PostgreSQL 19.0 and 16.16, including the SQL concurrency tests, both account ID architectures, the importer fixtures and native driver tests. |
| openSUSE Leap 16.1 with PostgreSQL 19.0 | A regular `swg` user built 63,894 TPF, 15,923 TAB and 336 MIF inputs and loaded 60,543 template mappings. Batched compilation produced byte-identical results for all 63,894 template files. |
| Small KVM guest | A Leap 16.1 minimal guest booted with the local PostgreSQL service and an `enp0s2` network interface. In a two-planet configuration a forwarded client created a player, sent mail, logged out and read the letter after restart. The save retained all 17 related objects and all 39 original variables. The space tutorial added its flag and a system message. |
| Clean appliance install | A second Leap 16.1 test VM rebooted with the service enabled, the home launcher, an empty database and no checkout. As `swg`, `ant swg` fetched all six repositories, built 64-bit binaries and installed v272 with 60,543 template mappings in about 29 minutes on six virtual CPUs. The minimal system and build occupied 8.1 GiB. |
| Full KVM world | The 8 GiB guest completed the build but became unresponsive when starting the full world. On the same disk with 16 GiB and compressed swap, 37 PlanetServers and 38 game servers reached player readiness. A player entered Tatooine, sent mail and logged out. A saved update preserved seven files and the character snapshot. After reboot with a new DHCP address, `startWithLogging.sh` updated the configs and cluster address. The player read the original letter. Terminating the launcher requested a final save. Only the login timestamp changed in the second snapshot. Repeating `swg-install` on the populated guest kept all eight checked files, player state, clock, object ID ranges, limits and cluster settings. |
| World startup | On the same six-CPU VM, the reboot after an update took about 9 minutes to reach player readiness. Grouping PostgreSQL chunk lookups reduced this to 5 minutes 24 seconds on the next cold boot. The player reconnected and read the letter. Only the login time changed after the saved stop. The native snapshot tests covered both PostgreSQL majors, nested objects, duplicates, mixed scene names, excluded rows and the last entry of a 200-chunk group. |
| Protocol compatibility | The portable test matrix passed on both architectures. Using the matching full builds, the wire tests passed 22 checks on the 32-bit Oracle build and 23 on the 64-bit PostgreSQL build, including the three mission checks on each. |
| Native update | An update while the server was running was rejected. A stopped update advanced both the parent and the source, kept seven config and chat files byte-for-byte, preserved custom limits of 18/310/8 and retained an additional template. The player reconnected and read the letter. |
| Legacy configuration | Tested the rendered Oracle files from `configs@094d23e` against `920845a`. The connection, credentials and a custom login option survived alongside upstream additions. Conflicts and staged changes stopped before checkout. |
| Oracle 32-bit | Built in the openSUSE legacy CI image and ran the binary regressions. A separate v270 scratch schema upgraded to v272 with no invalid packages. Against it, the final 32-bit build passed 62 database binding checks, 19 snapshot checks and seven cluster list checks. The test runtime needed a 32-bit JDK, libaio and the Station Chat development dependencies. |
| 32-bit Oracle update | With a 32-bit game and 64-bit Station Chat in the Leap 15.3 CI image, the updater inferred the driver and word size, built the data and populated 60,543 mappings. A player entered Tatooine and sent mail. A second `ant update_swg` advanced both branches in 3 minutes 48 seconds and retained seven configuration and chat files byte-for-byte. The original player read the full letter and a saved stop retained the same station and character IDs. |
| Oracle account rules | An unlabelled v271 fixture with insufficient evidence was rejected before changing the schema. With its known `gcc64` rule, the update normalized the unsigned ID `2404701341` to `-1890265955` and reached v272. A repeat was safe. |
| Old account checker | The checker built from `69dc5af` could not process `verify` and caused a false contradiction. Both 32-bit and 64-bit builds refreshed that target, verified the labelled Oracle database and passed a second check without rebuilding it. The 64-bit test recognized an account created with the `gcc32` rule. A missing or unrelated build directory stopped the operation. |
| Oracle 64-bit | A fresh v272 game on Oracle Free loaded 60,543 templates with no invalid packages. A synthetic account created a character and sent mail before migration. A second test upgraded an old checkout without explicit backend or word size. Ant retained Oracle and the 64-bit client, updated from the original configs, and preserved the connection, chat, limits, balances and a local option. The same account read the letter. |
| Oracle to PostgreSQL 19 | An incorrect cluster and a commit without rehearsal were rejected. A rehearsal rolled back. The committed copy verified 61,631 rows across 79 tables, five sequences and 226 integer columns in 56 tables. The restored dump reproduced the character snapshot. |
| Logout and reconnect | The original account retained its roster, 12,345 cash, 456,789 bank credits, 17 related objects and all 39 variables. The player read the original letter twice across restarts. Only the login timestamp changed in the compared snapshots. |
| Docker storage | Separate PostgreSQL 16 and 19 projects retained a marker after forced container recreation. The 19 entrypoint rejected a 16 data directory mounted read-only. The Oracle chat overlay rejected a truncated backup, accepted the complete copy, refused to overwrite it and preserved the message in a second container. A logical 16 to 19 restore kept the `gcc64` label, limits, cluster, object IDs and template records. |
| Docker 19 | The wrapper generated two distinct credentials in a mode `0600` file. A player created in the two-zone project read a letter before and after a saved update. A separate restore reproduced the character snapshot and the chat backup passed its integrity check. A second initialization was rejected. The SQL and C++ integration tests passed inside the game image against a scratch database. A fresh project on the final game build acknowledged the send, saved during an update, and delivered the full message to the same player on reconnect. |
| Oracle to Docker 19 | After additional play on Oracle, a separate rehearsal verified 61,789 rows in 79 tables, five sequences and 226 integer columns. It left the destination with zero tables. The explicit commit repeated the checks. Chat restore rejected a truncated backup, accepted the original and refused a duplicate. All 60 lines of the character snapshot matched across activation. The original account entered Tatooine, read the letter and logged out. The saved stop kept the balances, 17 related objects, 39 variables, limits of 17/345/8 and 60,543 template mappings. Only the login time changed. |
| PostgreSQL 16 update | A synthetic player entered Tatooine, sent mail and logged out. The updated game read the original message from the same volumes, completed a saved shutdown and retained 60,543 mappings. |
| PostgreSQL 16 to 19 in Docker | Restoring a stopped 16 game's dump to a separate 19 service reproduced the complete player snapshot. The original account with station ID `-804223053` reconnected and read the letter. After the saved shutdown only the last login time and the space tutorial's `jtlNewbie` value changed. |
| PostgreSQL 16 to 19 on the VM | Restored the same dump and chat backup to a separate 19 database and checkout. With a local copy of the matching server data, Ant built and installed the restored world in 26 minutes 38 seconds on an 8 GiB guest. The initial snapshot matched all 62 rows. The same player read the letter on three successive starts. The first and third saves matched apart from login time. |

### First update from the old Ant scripts

The original `update_swg` runs submodule checkout and pull commands in the background. It can enter `update_database` while Git is still switching the source. Loading a replacement build file during a pull cannot change steps Ant already parsed.

The test used an isolated copy of `swg-main@901058d` and a 32-bit Oracle build compiled from `src@69dc5af` with two zones and existing chat. A hostname beginning with a digit prevented the original world from starting. The old server started on an alphabetic hostname. The updated server ran with either hostname. One player read an existing letter on the old build. A second account created a character and sent another letter. Both logged out before the saved stop.

| Starting state | Result |
| --- | --- |
| Detached source and a newer local branch, before the fix | Ant reported success while `src` still recorded `69dc5af` and its Git index held 107 changes matching the local branch. The seven chat and config files, player IDs, balances, limits and template count were unchanged. |
| Deliberately stale source mirror, after the fix | The original `ant update_swg` stopped at the new account check. The old Perl step had already confirmed v272. The two checked binaries, the seven files, player rows, account label and template count matched the backup. The new check refuses staged changes or a missing release commit in any of the five submodules. |
| Both checkouts tracking their original `master` tips | The same command pulled `swg-main@9264c35` and `src@30e1f39`, refreshed the checker and completed in 4 minutes 53 seconds. The database retained `gcc32`. All 60,543 Oracle template IDs and names matched the original list. Each player's 60-row snapshot included 17 related objects, a waypoint and 39 variables. |
| Clean detached source and the [documented first upgrade](INSTALL.md#updating-an-existing-installation) | After the parent pull, `ant update_swg` selected the paired source, recorded all six revisions, and preserved 32-bit Oracle. It completed in 4 minutes 25 seconds. All 120 rows in the two player snapshots, every template ID and name, and all seven file hashes matched. |

After the documented update, `ant start` reported player readiness in 34 seconds. Each account entered Tatooine, read the full original letter and logged out. The saved stop took 88 seconds. A second comparison of the 120 rows showed only the two new login times. All 60,543 template IDs and names still matched.

If the old updater has already run, [inspect the submodules](INSTALL.md#if-the-old-updater-has-already-run) before starting a server. A clean detached source and an interrupted checkout have separate regression tests.

### Comparing player snapshots across installations

The appliance initializes PostgreSQL with the `C` locale. The official container used `en_US.utf8`. The two databases returned identical values but sorted names beginning with `_` differently. The [snapshot query](../../src/game/server/database/postgresql/tests/capture_character_state.sql) now sorts variable names and values with an explicit `C` collation. Restoring the same dump under both locales on **each** PostgreSQL major produced byte-identical 62-row snapshots. Use the same revision of this query for both sides of a transfer.

Compare stopped worlds before allowing logins. Keep the original snapshot for reference, then inspect subsequent changes separately. For example, the second VM login after the 16 to 19 transfer temporarily lost the `_notskill.commands.private_cert_space` flag. It returned on the third login. The [player initialization script](../../dsrc/sku.0/sys.server/compiled/game/script/player/base/base_player.java) grants or revokes that command based on the game features it sees at load time. Check actual access in game if the flag changes. The test did not establish why that login differed.

### Interpreting the timings

The timings are observations from test machines. In a separate full-world boot, `JAVA_TOOL_OPTIONS=-XX:+UseSerialGC ant start` took 4 minutes 26 seconds and peak guest memory fell from 15,572 to 14,821 MiB. Both boots used six virtual CPUs and 16 GiB of memory. The saved player snapshots matched apart from login times. Concurrent host workloads varied. The installer leaves the Java collector unchanged.

The tests included periods of prolonged host disk waits while building container images. Some game client requests timed out. One Docker mail send reported failure after the message had been stored. The original account then read the full message both before and after an update. Recheck these actions on the release hardware, check the actual mailbox before retrying a send and avoid building other images during a live cutover.

### Why the logout change matters

Before the fix a normal logout could leave `safeLogout` and three `chatSpam.*` variables out of a new player's save. Tracing showed the unload could precede the last deltas on the player and its contents. [ServerObject::handleDisconnect](../../src/engine/server/library/serverGame/src/shared/object/ServerObject.cpp) now sends them before queuing the final save. This affects both drivers. Keep the [live persistence checks](../../src/game/server/database/postgresql/docs/live-persistence-and-test-studio.md) in the release test.

### Remaining release gates

- Test the actual distributable VM, including first login, the graphical shortcut, client access through the intended LAN or NAT, a changed address and the published memory and disk minimums. A test image with local mirrors cannot establish public download availability.
- Repeat the upgrade on backed-up, representative installations, including a complete older appliance and a customized 64-bit world. Confirm account history, external authentication, structures, pets, ships, markets, mail and local scripts. Record upgrade time, free space, and a successful rollback rehearsal.
- Keep the source frozen during cutover. Once the destination accepts player writes there is no automatic reverse synchronization to Oracle.
