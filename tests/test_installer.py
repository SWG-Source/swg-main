"""Installer failure and compatibility tests. No network, Oracle client or live database."""
from contextlib import closing
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "installer"))
import build
import config
import database
import install_profile
import migrate
import server
import sync


class TemporaryInstall(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(tmp.name)
        Path(".swg").mkdir()
        self.s = dict(db_backend="POSTGRESQL", bits="64", pg_port="5432",
                      db_username="swg", dbip="", db_service="swg", pg_major="19",
                      cluster_name="Galaxy", address="192.0.2.8", interface="enp0s3",
                      db_password="@libpq", java_home="/opt/jdk", station_id_scheme="")

    def configs(self):
        config.CONFIG.mkdir(parents=True)
        for filename in config.FILES:
            path = config.CONFIG / filename
            path.write_bytes((ROOT / path).read_bytes())


class ConfigTests(TemporaryInstall):
    def test_vm4_launcher_defaults_and_legacy_java_overrides(self):
        self.configs()
        common = config.CONFIG / "servercommon.cfg"
        template = common.read_bytes()

        def check_paths(home):
            paths = [line for line in common.read_text().splitlines()
                     if line.startswith(("environmentVariable=PATH+=", "environmentVariable=LD_LIBRARY_PATH+="))]
            self.assertEqual(paths, ["environmentVariable=PATH+={}/bin:./".format(home),
                                     "environmentVariable=LD_LIBRARY_PATH+={0}/lib:{0}/lib/server:./".format(home)])

        check_paths("/usr/lib64/jvm/java-25-openjdk-25")
        for bits, home in (("32", "/usr/java"), ("64", "/usr/lib/jvm/java-11-openjdk-amd64")):
            with self.subTest(bits=bits):
                common.write_bytes(template)
                settings = dict(self.s, db_backend="ORACLE", bits=bits, dbip="oracle", java_home=home)
                config.publish(config.render(settings))
                check_paths(home)
                self.assertEqual(config.render(settings), {})

    def test_jdk_upgrade_refreshes_only_generated_launcher_paths(self):
        self.configs()
        marker = Path("tumbleweed-snapshot")
        marker.touch()
        with mock.patch.object(config, "TUMBLEWEED_SNAPSHOT", marker), \
                mock.patch.dict(os.environ, SWG_ANT_JAVA_HOME=self.s["java_home"]):
            config.publish(config.render(self.s))
            config.save(self.s)
            servercommon = config.CONFIG / "servercommon.cfg"
            custom = ("#environmentVariable=PATH+=/opt/jdk/bin\n"
                      "environmentVariable=PATH+=/opt/site/bin:/opt/jdk/custom\n"
                      "environmentVariable=OTHER+=/opt/jdk/lib\n")
            with servercommon.open("a") as stream:
                stream.write(custom)
            self.s["java_home"] = os.environ["SWG_ANT_JAVA_HOME"] = "/opt/next"
            config.publish(config.render(self.s))
            config.save(self.s)
            result = servercommon.read_text()
            self.assertIn("environmentVariable=PATH+=/opt/next/bin:./", result)
            self.assertIn("environmentVariable=LD_LIBRARY_PATH+=/opt/next/lib:/opt/next/lib/server:./", result)
            self.assertIn(custom, result)
            self.assertEqual(config.previous()["java_home.64"], "${java.home}")
            self.assertEqual(config.render(self.s), {})

    def test_tumbleweed_follows_ants_jdk_and_keeps_other_installations_explicit(self):
        marker = Path("tumbleweed-snapshot")
        with mock.patch.object(config, "TUMBLEWEED_SNAPSHOT", marker), \
                mock.patch.dict(os.environ, SWG_ANT_JAVA_HOME=self.s["java_home"]):
            config.save(self.s)
            self.assertEqual(config.previous()["java_home.64"], "/opt/jdk")
            marker.touch()
            config.save(self.s)
            self.assertEqual(config.previous()["java_home.64"], "${java.home}")
            config.save(dict(self.s, java_home="/opt/custom"))
            self.assertEqual(config.previous()["java_home.64"], "/opt/custom")
            config.save(dict(self.s, db_backend="ORACLE"))
            self.assertEqual(config.previous()["java_home.64"], "/opt/jdk")

    def test_new_local_profile_preserves_local_options_on_retry(self):
        self.configs()
        options = config.CONFIG / "localOptions.cfg"
        with options.open("ab") as output:
            output.write(b"\r\n[LoginServer]\r\nuseExternalAuth=true\r\n")
        config.publish(config.render(self.s))
        config.save(self.s)
        self.assertEqual(config.render(self.s), {})
        self.assertEqual(config.previous()["java_home.64"], "/opt/jdk")
        self.assertEqual(config.previous()["last_address"], "192.0.2.8")
        self.assertEqual((config.CONFIG / "default.cfg").read_text().count("DSN=postgresql://:5432/swg"), 2)
        self.assertIn("databaseProtocol=POSTGRESQL", (config.CONFIG / "servercommon.cfg").read_text())
        self.s["address"] = "192.0.2.9"
        config.publish(config.render(self.s))
        self.assertIn(b"useExternalAuth=true\r\n", options.read_bytes())
        self.assertIn("chatServiceBindInterface=enp0s3", options.read_text())
        for name in ("nodes.cfg", "localOptions.cfg", "default.cfg"):
            content = (config.CONFIG / name).read_text()
            self.assertIn("192.0.2.9", content)
            self.assertNotIn("192.0.2.8", content)

    def test_saved_world_rejects_redirects_before_edits(self):
        self.configs()
        config.publish(config.render(self.s))
        config.save(self.s)
        for key, value in (("db_backend", "ORACLE"), ("bits", "32"), ("dbip", "other"),
                           ("db_service", "other"), ("pg_major", "999"), ("cluster_name", "wrong")):
            with self.subTest(key=key), self.assertRaises(ValueError):
                config.render(dict(self.s, **{key: value}))
        self.assertEqual(config.render(self.s), {})

    def test_incomplete_connection_pair_is_rejected_before_editing(self):
        self.configs()
        default = config.CONFIG / "default.cfg"
        before = default.read_bytes()
        path = config.CONFIG / "servercommon.cfg"
        path.write_bytes(path.read_bytes().replace(b"databasePWD=DBPASSWORD", b"#databasePWD=DBPASSWORD", 1))
        with self.assertRaisesRegex(ValueError, "LoginServer.*databasePWD"):
            config.render(self.s)
        self.assertEqual(default.read_bytes(), before)

    def test_legacy_cache_and_elf(self):
        Path("build/bin").mkdir(parents=True)
        Path("build/CMakeCache.txt").write_text("CMAKE_CXX_FLAGS:STRING=-m32\n")
        self.assertEqual(install_profile.select(["swg"]), "legacy32")
        Path("build/bin/SwgDatabaseServer").write_bytes(b"\x7fELF\x02")
        self.assertEqual(install_profile.select(["update_swg"]), "legacy64")
        with self.assertRaisesRegex(ValueError, "ORACLE"):
            config.validate(self.s)

    def test_legacy_oracle_keeps_its_credentials_and_user_overrides(self):
        self.configs()
        self.s.update(db_backend="ORACLE", bits="32", dbip="oracle", db_password="old$secret")
        config.publish(config.render(self.s))
        self.assertTrue(install_profile.established())
        self.assertEqual(install_profile.select(["swg"]), "legacy32")
        config.save(self.s)
        self.assertNotIn("secret", config.STATE.read_text())
        config.STATE.unlink()
        with self.assertRaisesRegex(ValueError, "DSN"):
            config.render(dict(self.s, bits="64", db_backend="POSTGRESQL"))
        self.assertEqual(config.render(self.s), {})

    def test_profile_fallbacks(self):
        with mock.patch.object(shutil, "which", return_value=None), mock.patch.object(Path, "exists", return_value=False):
            self.assertEqual(install_profile.select(["swg"]), "fresh")
            self.assertEqual(install_profile.select(["update_swg"]), "legacy32")
        with mock.patch.object(shutil, "which", return_value="sqlplus"), mock.patch.object(Path, "exists", return_value=False):
            self.assertEqual(install_profile.select(["swg"]), "legacy32")

    def test_legacy_defaults_recognize_local_oracle_and_existing_postgresql(self):
        self.configs()
        self.assertEqual(install_profile.legacy_defaults(), {})
        default = config.CONFIG / "default.cfg"
        for dsn, backend, host in (("//127.0.0.1/swg", "ORACLE", "127.0.0.1"),
                                   ("postgresql://pg:5433/swg", "POSTGRESQL", "pg")):
            with self.subTest(dsn=dsn):
                default.write_text("DSN={}\nclusterName=Old World\ndatabaseUID=user1\ndatabasePWD=hidden\n".format(dsn))
                values = install_profile.legacy_defaults()
                self.assertEqual(values["db_backend"], backend)
                self.assertEqual(values["dbip"], host)
                self.assertEqual(values["cluster_name"], "Old World")
                self.assertNotIn("hidden", str(values))
        self.assertEqual(values["pg_port"], "5433")
        config.save(self.s)
        self.assertEqual(install_profile.legacy_defaults(), {})

    def test_guest_without_a_hostname_or_eth0(self):
        lines = (b"1: lo inet 127.0.0.1/8 scope host lo\n"
                 b"2: enp0s2 inet 10.0.2.15/24 scope global dynamic enp0s2\n")
        with mock.patch.object(shutil, "which", return_value="/sbin/ip"), \
                mock.patch.object(subprocess, "check_output", return_value=lines), \
                mock.patch.object(install_profile.socket, "gethostbyname", side_effect=[OSError(), "127.0.1.1"]):
            self.assertEqual(install_profile.address(), "10.0.2.15")
            self.assertEqual(install_profile.address(), "10.0.2.15")
            self.assertEqual(config.interface("10.0.2.15"), "enp0s2")

    def test_psql_and_importer_share_the_vm_socket(self):
        self.s.update(max_characters_per_account="10", max_characters_per_cluster="250", character_slots="10")
        with mock.patch.dict(os.environ, {"PGHOST": "/run/postgresql"}):
            self.assertEqual(database.pg_environment(self.s)["PGHOST"], "/run/postgresql")
        with mock.patch.dict(os.environ, {"PGHOST": "other"}):
            with self.assertRaisesRegex(ValueError, "socket"):
                database.pg_environment(self.s)
            self.assertEqual(database.pg_environment(dict(self.s, dbip="pg"))["PGHOST"], "pg")

    def test_environment_cannot_redirect_a_saved_database(self):
        with mock.patch.dict(os.environ, {"PGHOST": "/run/postgresql"}, clear=True):
            config.save(self.s)
            config.validate(self.s)
            for key, value in (("PGHOSTADDR", "192.0.2.5"), ("PGSERVICE", "another"),
                               ("PGHOST", "/other"), ("PGHOST", "/run/postgresql,remote")):
                with self.subTest(key=key, value=value), mock.patch.dict(os.environ, {key: value}):
                    with self.assertRaisesRegex(ValueError, "PGHOST|PGSERVICE"):
                        config.validate(self.s)

    def test_build_failure_restores_files_and_ignores_chat(self):
        self.configs()
        paths = [Path("build/bin/LoginServer"), Path("data/mine.iff"), Path("chat/stationchat"),
                 database.TEMPLATES, server.CHAT]
        for path in paths:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"original")
        with self.assertRaises(RuntimeError):
            with build.previous_build():
                for path in paths[:-1]:
                    path.write_bytes(b"new")
                raise RuntimeError("compiler failed")
        for path in paths:
            self.assertEqual(path.read_bytes(), b"original")

    def test_no_database_writes_on_build_failure(self):
        self.configs()
        with mock.patch.object(build, "check_tools"), mock.patch.object(server, "require_stopped"), \
                mock.patch.object(database, "preflight", return_value=True), \
                mock.patch.object(database, "deploy") as deploy, \
                mock.patch.object(build, "ant", side_effect=RuntimeError("failed")):
            with self.assertRaises(RuntimeError):
                build.deploy(self.s, "install")
            deploy.assert_not_called()
            self.assertFalse(config.STATE.exists())
            self.assertTrue(Path(".swg/pending.properties").is_file())


class DataBuildTests(TemporaryInstall):
    def test_zero_status_tools_must_produce_complete_current_outputs(self):
        Path("data").mkdir()
        Path("dsrc").mkdir()
        for kind in ("tab", "tpf", "mif"):
            (Path("dsrc") / ("source." + kind + "." + kind)).write_bytes(b"source")
            (Path("data") / ("source." + kind + ".iff")).write_bytes(b"compiled")
        build.validate_outputs()
        output = Path("data/source.tab.iff")
        os.utime(str(output), (1, 1))
        with self.assertRaisesRegex(ValueError, "stale"):
            build.validate_outputs()
        output.write_bytes(b"")
        with self.assertRaisesRegex(ValueError, "empty"):
            build.validate_outputs()
        output.unlink()
        with self.assertRaisesRegex(ValueError, "Missing"):
            build.validate_outputs()

    @unittest.skipUnless(shutil.which("ant"), "Ant is required for the build file smoke test")
    def test_ant_batches_templates_and_never_ignores_a_compiler_failure(self):
        for path in ("build.xml", "build.properties", "git_targets.xml"):
            shutil.copy(ROOT / path, path)
        shutil.copytree(ROOT / "installer", "installer")
        Path("local.properties").write_text("db_backend = ORACLE\nbits = 32\n")
        Path("build/bin").mkdir(parents=True)
        compiler = Path("build/bin/TemplateCompiler")
        compiler.write_text("""#!/bin/bash
set -eu
test "$1" = -compile
shift
echo "$#" >> calls
for file in "$@"; do
    target="data/folder/$(basename "$file" .tpf).iff"
    cp "$file" "$target"
done
""")
        compiler.chmod(0o755)
        source = Path("dsrc/folder")
        source.mkdir(parents=True)
        for n in range(205):
            (source / ("template" + str(n) + ".tpf")).write_text(str(n))
        result = subprocess.run(["ant", "-q", "compile_tpf"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual(Path("calls").read_text().splitlines(), ["100", "100", "5"])
        self.assertEqual(Path("data/folder/template204.iff").read_text(), "204")
        self.assertFalse(Path("data/folder/template204").exists())
        compiler.write_text("#!/bin/bash\nexit 6\n")
        (source / "new.tpf").touch()
        result = subprocess.run(["ant", "-q", "compile_tpf"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        self.assertNotEqual(result.returncode, 0, result.stdout)


class LaunchTests(TemporaryInstall):
    def test_interrupted_build_and_incomplete_install_never_launch_a_world(self):
        with mock.patch.object(build, "settings", return_value=self.s), \
                mock.patch.object(server, "start") as start, mock.patch.object(database, "action") as action:
            Path(".swg/previous").mkdir()
            with self.assertRaisesRegex(ValueError, "interrupted"):
                build.execute("start")
            Path(".swg/previous").rmdir()
            config.save(self.s, config.PENDING)
            with self.assertRaisesRegex(ValueError, "incomplete"):
                build.execute("start")
            start.assert_not_called()
            action.assert_not_called()

    def test_legacy_database_cannot_be_upgraded_without_the_account_checker(self):
        with mock.patch.object(database, "oracle_script") as invoke:
            with self.assertRaisesRegex(ValueError, "compile_src"):
                database.upgrade_oracle(dict(self.s, db_backend="ORACLE"), False)
            invoke.assert_not_called()

    def test_legacy_oracle_checker_rebuilds_only_for_a_matching_checkout(self):
        settings = dict(self.s, db_backend="ORACLE", oracle_home="/opt/oci")
        tool = Path("build/bin/stationIdScheme")
        tool.parent.mkdir(parents=True)
        tool.write_text("#!/bin/sh\necho 'usage: stationIdScheme classify < ids.tsv > label.sql' >&2\nexit 2\n")
        tool.chmod(0o755)
        cache = Path("build/CMakeCache.txt")
        cache.write_text("CMAKE_HOME_DIRECTORY:INTERNAL=/another/src\n")
        with mock.patch.object(database, "oracle", return_value=b"label\tgcc32\tnew") as sql, \
                mock.patch.object(subprocess, "check_call") as rebuild:
            with self.assertRaisesRegex(ValueError, "Outdated account checker"):
                database.station_ids(settings, label=True)
            sql.assert_not_called()
            rebuild.assert_not_called()
            cache.write_text("CMAKE_HOME_DIRECTORY:INTERNAL=" + str(Path("src").resolve()) + "\n")
            with self.assertRaisesRegex(ValueError, "does not support verification"):
                database.station_ids(settings)  # A normal start must never rebuild the tool.
            rebuild.assert_not_called()
            sql.reset_mock()
            with self.assertRaisesRegex(ValueError, "still outdated"):
                database.station_ids(settings, before_upgrade=True)
            sql.assert_not_called()
            rebuild.reset_mock()

            def update(command, env):
                self.assertEqual(command, ["cmake", "--build", "build", "--target", "stationIdScheme"])
                self.assertEqual(env["ORACLE_HOME"], settings["oracle_home"])
                self.assertEqual(env["JAVA_HOME"], settings["java_home"])
                tool.write_text('#!/bin/sh\ntest "$1" = verify || exit 2\ncat > checked\n')

            rebuild.side_effect = update
            database.station_ids(settings, label=True)
            self.assertEqual(Path("checked").read_bytes(), sql.return_value)
            database.station_ids(settings, before_upgrade=True)
            rebuild.assert_called_once()
            self.assertEqual(sql.call_count, 2)

    def test_account_evidence_error_never_triggers_a_rebuild_or_relabel(self):
        settings = dict(self.s, db_backend="ORACLE")
        tool = Path("build/bin/stationIdScheme")
        tool.parent.mkdir(parents=True)
        tool.write_text('#!/bin/sh\ntest "$1" = verify || exit 2\necho mismatch >&2\nexit 1\n')
        tool.chmod(0o755)
        with mock.patch.object(database, "oracle", return_value=b"label\tgcc32\tnew") as sql, \
                mock.patch.object(subprocess, "check_call") as rebuild:
            with self.assertRaisesRegex(ValueError, "contradictory"):
                database.station_ids(settings, label=True)
            sql.assert_called_once()
            rebuild.assert_not_called()
            self.assertEqual(Path(".swg/station-ids-verify.log").read_text(), "mismatch\n")

    def test_readiness_ignores_previous_starts_and_other_clusters(self):
        path = Path(".swg/login.log")
        path.write_text("Cluster Galaxy is ready for players.\n")
        offset = path.stat().st_size
        with path.open("a") as log:
            log.write("Cluster Other is ready for players.\nCluster Galaxy is not ready for players.\n")
        child = mock.Mock()
        child.poll.return_value = None
        with mock.patch.object(server.time, "sleep"), mock.patch.object(
                server.time, "monotonic", side_effect=[0, 1, 10]), self.assertRaisesRegex(ValueError, "timed out"):
            server.wait_ready([child], path, offset, "Galaxy", 5)
        with path.open("a") as log:
            log.write("Cluster Galaxy is ready for players.\n")
        server.wait_ready([child], path, offset, "Galaxy", 5)
        child.poll.return_value = 1
        with self.assertRaisesRegex(ValueError, "server exited"):
            server.wait_ready([child], path, offset, "Galaxy", 5)

    def test_existing_database_requires_existing_chat_even_on_new_checkout(self):
        self.configs()
        with mock.patch.object(build, "check_tools"), mock.patch.object(server, "require_stopped"), \
                mock.patch.object(database, "preflight", return_value=False), \
                mock.patch.object(build, "ant") as compile_game:
            with self.assertRaisesRegex(ValueError, "Missing Station Chat"):
                build.deploy(self.s, "install")
            compile_game.assert_not_called()


class MigrationTests(TemporaryInstall):
    def test_legacy_chat_check_without_python_sqlite(self):
        dist = ROOT / "stationapi/extras/stationchat.db.dist"
        with closing(sqlite3.connect("unrelated.db")) as db, db:
            db.execute("create table unrelated(id int)")
        with mock.patch.dict(sys.modules, {"sqlite3": None}):
            server.check_chat(dist)
            with self.assertRaisesRegex(ValueError, "Invalid Station Chat"):
                server.check_chat(Path("unrelated.db"))

    def test_missing_or_invalid_chat_is_never_silently_replaced(self):
        with mock.patch.dict(os.environ, {}, clear=True), self.assertRaisesRegex(ValueError, "SWG_CHAT_BACKUP"):
            migrate.stage_chat()
        with closing(sqlite3.connect("wrong.db")) as db, db:
            db.execute("create table unrelated(id int)")
        with mock.patch.dict(os.environ, {"SWG_CHAT_BACKUP": "wrong.db"}), self.assertRaises(ValueError):
            migrate.stage_chat()

    def test_sqlite_backup_keeps_original_and_preserves_destination_until_activation(self):
        dist = Path("stationapi/extras/stationchat.db.dist")
        dist.parent.mkdir(parents=True)
        shutil.copy(ROOT / dist, dist)
        server.CHAT.parent.mkdir(parents=True)
        shutil.copy(dist, server.CHAT)
        shutil.copy(dist, "old.db")
        with closing(sqlite3.connect("old.db")) as db, db:
            db.execute("insert into avatar(id,user_id,name,address) values (90, 12, 'A', 'swg')")
        with mock.patch.dict(os.environ, {"SWG_CHAT_BACKUP": "old.db"}):
            migrate.stage_chat()
            self.assertEqual(server.CHAT.read_bytes(), dist.read_bytes())
            with closing(sqlite3.connect(str(migrate.CANDIDATE))) as db, db:
                self.assertEqual(db.execute("select user_id from avatar where id=90").fetchone(), (12,))
            shutil.copy("old.db", server.CHAT)
            with self.assertRaisesRegex(ValueError, "modified"):
                migrate.stage_chat()

    def test_activation_retry_never_reimports_or_replaces_modified_chat(self):
        config.save(self.s, migrate.PROFILE)
        dist = Path("stationapi/extras/stationchat.db.dist")
        dist.parent.mkdir(parents=True)
        server.CHAT.parent.mkdir(parents=True)
        for path in (dist, server.CHAT, migrate.CANDIDATE):
            shutil.copy(ROOT / dist, path)
        with closing(sqlite3.connect(str(migrate.CANDIDATE))) as db, db:
            db.execute("insert into avatar(id,user_id,name,address) values (90, 12, 'A', 'swg')")
        digest = migrate.digest(migrate.CANDIDATE)
        target = [self.s[k] for k in config.KEYS] + ["19", config.pg_host(self.s)]
        migrate.COMMITTED.write_text(migrate.json.dumps({"target": target, "chat": digest}))
        with mock.patch.object(server, "require_stopped"), \
                mock.patch.object(database, "action", side_effect=[RuntimeError("offline"), None]) as activate, \
                mock.patch.object(database, "load_templates") as refresh, \
                mock.patch.object(subprocess, "check_call") as run:
            with self.assertRaisesRegex(ValueError, "already committed"):
                migrate.transfer(self.s, "migrate_commit")
            with self.assertRaisesRegex(ValueError, "differs"):
                migrate.transfer(dict(self.s, db_service="wrong"), "migrate_activate")
            with self.assertRaisesRegex(RuntimeError, "offline"):
                migrate.transfer(self.s, "migrate_activate")
            self.assertEqual(server.CHAT.read_bytes(), dist.read_bytes())
            self.assertTrue(migrate.COMMITTED.exists())
            shutil.copy(migrate.CANDIDATE, server.CHAT)
            with self.assertRaisesRegex(ValueError, "Unexpected changes"):
                migrate.transfer(self.s, "migrate_activate")
            shutil.copy(dist, server.CHAT)
            # Both profiles may remain if cleanup after activation was interrupted.
            config.save(self.s)
            migrate.transfer(self.s, "migrate_activate")
            activate.assert_called_with(self.s, "postgres_boot")
            refresh.assert_called_once_with(self.s)
            run.assert_not_called()
            self.assertEqual(migrate.digest(server.CHAT), digest)
            self.assertTrue(config.STATE.exists())
            self.assertFalse(migrate.COMMITTED.exists())
            self.assertFalse(migrate.PROFILE.exists())

    def test_verified_rehearsal_is_bound_to_both_endpoints(self):
        config.save(self.s, migrate.PROFILE)
        Path("build/bin").mkdir(parents=True)
        Path("build/bin/stationIdScheme").touch()
        database.TEMPLATES.touch()
        server.CHAT.parent.mkdir(parents=True)
        shutil.copy(ROOT / "stationapi/extras/stationchat.db.dist", server.CHAT)
        env = {"SWG_ORACLE_DSN": "db/old", "SWG_ORACLE_USER": "swg", "SWG_ORACLE_PASSWORD": "secret"}
        with mock.patch.dict(os.environ, env), mock.patch.object(server, "require_stopped"), \
                mock.patch.object(database, "preflight", return_value=True), \
                mock.patch.object(migrate, "import_python", return_value="python"), \
                mock.patch.object(database, "pg_environment", return_value={}), \
                mock.patch.object(subprocess, "check_call") as execute:
            with self.assertRaisesRegex(ValueError, "Rehearse"):
                migrate.transfer(self.s, "migrate_commit")
            migrate.transfer(self.s, "migrate_check")
            args = execute.call_args[0][0]
            self.assertIn("--verify", args)
            self.assertNotIn("--commit", args)
            self.assertNotIn("secret", migrate.RECEIPT.read_text())
            with self.assertRaisesRegex(ValueError, "committed"):
                migrate.transfer(self.s, "migrate_activate")
            with self.assertRaisesRegex(ValueError, "Rehearse"):
                migrate.transfer(dict(self.s, db_service="other"), "migrate_commit")
            with mock.patch.dict(os.environ, {"PGHOST": "/different"}), self.assertRaisesRegex(ValueError, "Rehearse"):
                migrate.transfer(self.s, "migrate_commit")
            os.environ["SWG_ORACLE_DSN"] = "other/old"
            with self.assertRaisesRegex(ValueError, "Rehearse"):
                migrate.transfer(self.s, "migrate_commit")


class GitTests(TemporaryInstall):
    def command(self, *args):
        return subprocess.check_output(["git", "-c", "user.email=local@example.invalid", "-c",
                                        "user.name=InstallerTest"] + list(args), stderr=subprocess.STDOUT)

    def setUp(self):
        super().setUp()
        self.command("init", "-b", "master", "origin")
        Path("origin/file").write_text("old")
        self.command("-C", "origin", "add", "file")
        self.command("-C", "origin", "commit", "-m", "first")
        self.command("-C", "origin", "tag", "release")
        for module in sync.MODULES:
            self.command("clone", "-q", "origin", module)
        Path("origin/file").write_text("new")
        self.command("-C", "origin", "commit", "-am", "second")
        self.refs = ["master"] * 5 + ["false", "false"]

    def test_missing_remote_aborts_before_checkout(self):
        self.command("-C", "stationapi", "remote", "set-url", "origin", "./missing")
        with self.assertRaises(subprocess.CalledProcessError):
            sync.main("update", *self.refs)
        self.assertEqual(Path("src/file").read_text(), "old")

    def test_fast_forward_tag_and_docker_override(self):
        self.command("init", "-b", "master")
        self.command("commit", "--allow-empty", "-m", "root")
        self.refs[1] = "release"
        self.refs[-1] = "true"
        sync.main("update", *self.refs)
        self.assertEqual(Path("src/file").read_text(), "new")
        self.assertEqual(Path("dsrc/file").read_text(), "old")
        self.assertEqual(Path("serverdata/file").read_text(), "new")
        self.assertEqual(self.command("-C", "serverdata", "rev-parse", "--abbrev-ref", "HEAD"), b"HEAD\n")
        self.assertEqual(len(Path(".swg/revisions").read_text().splitlines()), 6)

    def test_first_update_advances_a_clean_detached_source(self):
        self.command("init", "-b", "master")
        self.command("commit", "--allow-empty", "-m", "root")
        self.command("-C", "src", "checkout", "--detach", "release")
        sync.main("update", *self.refs)
        expected = self.command("-C", "origin", "rev-parse", "HEAD")
        self.assertEqual(self.command("-C", "src", "rev-parse", "HEAD"), expected)
        self.assertEqual(self.command("-C", "src", "symbolic-ref", "--short", "HEAD"), b"master\n")
        self.assertEqual(self.command("-C", "src", "status", "--porcelain"), b"")
        self.assertIn(b"src " + expected, Path(".swg/revisions").read_bytes())

    def test_interrupted_legacy_checkout_keeps_the_index_and_stops_before_build(self):
        # The old background checkout could replace files and the index
        # while leaving HEAD detached at the original source commit.
        self.command("-C", "src", "pull", "--ff-only")
        self.command("-C", "src", "checkout", "--detach", "release")
        self.command("-C", "src", "checkout", "master", "--", "file")
        before = self.command("-C", "src", "rev-parse", "HEAD")
        with self.assertRaisesRegex(SystemExit, "Reconcile local changes in src"):
            sync.main("update", *self.refs)
        self.assertEqual(self.command("-C", "src", "rev-parse", "HEAD"), before)
        self.assertEqual(self.command("-C", "src", "show", ":file"), b"new")
        self.assertEqual(Path("src/file").read_text(), "new")
        self.assertEqual(Path("dsrc/file").read_text(), "old")
        self.assertFalse(Path(".swg/revisions").exists())

    @unittest.skipUnless(shutil.which("ant"), "Ant is required for the first update test")
    def test_old_ant_reloads_the_release_and_checks_background_pulls(self):
        self.command("init", "-b", "master")
        for module in sync.MODULES:
            repo = "origin" if module == "src" else module
            pin = self.command("-C", repo, "rev-parse", "HEAD").decode().strip()
            self.command("update-index", "--add", "--cacheinfo", "160000", pin, module)
        self.command("commit", "-m", "release")
        for name in ("build.properties", "git_targets.xml"):
            shutil.copy(ROOT / name, name)
        shutil.copy(ROOT / "build.xml", "incoming.xml")
        shutil.copytree(ROOT / "installer", "installer")
        Path("installer/build.py").write_text("from pathlib import Path\nPath('continued').touch()\n")
        Path("local.properties").write_text("db_backend = ORACLE\nbits = 32\n")

        def old_update():
            # The original update target has already been parsed. Antcall
            # reloads the incoming file, carrying the old checker property.
            Path("build.xml").write_text("""<project xmlns:if="ant:if">
                <target name="update_swg">
                    <copy file="incoming.xml" tofile="build.xml" overwrite="true"/>
                    <property name="sid.tool.built" value="true"/>
                    <antcall target="label_station_id_scheme" if:set="sid.tool.built"/>
                </target>
            </project>""")
            return subprocess.run(["ant", "update_swg"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)

        stale = old_update()
        self.assertNotEqual(stale.returncode, 0, stale.stdout)
        self.assertIn(b"Old Ant update stopped. Check src", stale.stdout)
        self.assertFalse(Path("continued").exists())
        self.command("-C", "src", "pull", "--ff-only")
        self.command("-C", "dsrc", "pull", "--ff-only")  # Data can already be ahead of its pin.
        self.command("-C", "src", "checkout", "release", "--", "file")
        staged = old_update()
        self.assertNotEqual(staged.returncode, 0, staged.stdout)
        self.assertIn(b"Old Ant update stopped. Check src", staged.stdout)
        self.assertEqual(self.command("-C", "src", "show", ":file"), b"old")
        self.assertFalse(Path("continued").exists())
        self.command("-C", "src", "checkout", "HEAD", "--", "file")
        clean = old_update()
        self.assertEqual(clean.returncode, 0, clean.stdout)
        self.assertTrue(Path("continued").exists())

    def test_operator_edits_block_the_entire_update(self):
        Path("exe/file").write_text("mine")
        with self.assertRaisesRegex(SystemExit, "Reconcile local"):
            sync.main("update", *self.refs)
        self.assertEqual(Path("exe/file").read_text(), "mine")
        self.assertEqual(Path("src/file").read_text(), "old")

    def old_appliance(self):
        folder = Path("origin/linux")
        folder.mkdir()
        template = folder / "default.cfg"
        template.write_text("[dbProcess]\nDSN=//127.0.0.1/swg\ndatabaseUID=DBUSERNAME\n")
        common = folder / "servercommon.cfg"
        common.write_text("[dbProcess]\ndatabasePWD=DBPASSWORD\n# Keep this\n.include nodes.cfg\n")
        self.command("-C", "origin", "add", "linux")
        self.command("-C", "origin", "commit", "-m", "original templates")
        self.command("-C", "exe", "pull", "--ff-only")
        template.write_text(template.read_text().replace("//127.0.0.1/swg", "DBSERVICE"))
        common.write_text(common.read_text() + ".include new.cfg\n")
        self.command("-C", "origin", "commit", "-am", "update templates")
        (config.CONFIG / "default.cfg").write_text("[dbProcess]\nDSN=//127.0.0.1/swg\ndatabaseUID=user\n")
        installed = config.CONFIG / "servercommon.cfg"
        installed.write_text("[dbProcess]\ndatabasePWD=private\n# Keep this\n.include nodes.cfg\n")
        return installed

    def test_upgrade_carries_rendered_configs_without_staging_secrets(self):
        installed = self.old_appliance()
        old = installed.read_bytes()
        default = (config.CONFIG / "default.cfg").read_bytes()
        sync.apply(*sync.plan("exe", "master", True))
        self.assertEqual((config.CONFIG / "default.cfg").read_bytes(), default)
        self.assertEqual(installed.read_bytes(), old + b".include new.cfg\n")
        self.assertEqual(self.command("-C", "exe", "diff", "--cached"), b"")
        self.assertNotIn(b"private", self.command("-C", "exe", "show", ":linux/servercommon.cfg"))
        self.assertFalse(Path(".swg/previous").exists())

    def test_vm4_upgrade_preserves_the_selected_java_paths(self):
        common = Path("origin/linux/servercommon.cfg")
        common.parent.mkdir()
        old = ("#These two lines are for VM 3.0.2 32 Bit Java (Upon Release).\n"
               "environmentVariable=PATH+=/usr/java/bin:./\n"
               "environmentVariable=LD_LIBRARY_PATH+=/usr/java/lib:/usr/java/lib/server:./\n")
        other = ("#environmentVariable=PATH+=/opt/site/bin:./\n"
                 "#environmentVariable=LD_LIBRARY_PATH+=/opt/site/lib:/opt/site/lib/server:./\n")
        includes = "\n.include nodes.cfg\n"
        common.write_text("databasePWD=DBPASSWORD\n" + old + "\n" + other + includes)
        self.command("-C", "origin", "add", "linux")
        self.command("-C", "origin", "commit", "-m", "VM 3")
        self.command("-C", "exe", "pull", "--ff-only")
        installed = config.CONFIG / common.name
        (config.CONFIG / "default.cfg").write_text("databaseUID=user\n")
        disabled = old.replace("\nenvironmentVariable=", "\n#environmentVariable=")
        vm4 = old.replace("3.0.2 32", "4.0 64").replace("/usr/java", "/usr/lib64/jvm/java-25-openjdk-25")
        common.write_text("databasePWD=DBPASSWORD\n" + disabled + "\n" + other + "\n" + vm4 + includes)
        self.command("-C", "origin", "commit", "-am", "VM 4")
        selected = other.replace("#environmentVariable", "environmentVariable")
        for local in (old.replace("/usr/java", "/opt/site") + "\n" + other,
                      disabled + "\n" + selected,
                      disabled.replace("/usr/java", "/opt/site") + "\n" + selected):
            with self.subTest(local=local):
                installed.write_text("databasePWD=private\n" + local + includes)
                edits = sync.plan("exe", "master", True)[-1]
                merged = edits["linux/servercommon.cfg"][1].decode()
                self.assertIn("databasePWD=private\n", merged)
                self.assertIn("VM 4.0 64 Bit Java", merged)
                self.assertEqual([line for line in merged.splitlines() if line.startswith("environmentVariable=")],
                                 selected.splitlines())

    def test_config_conflicts_and_staged_edits_stop_before_checkout(self):
        installed = self.old_appliance()
        original = installed.read_bytes()
        installed.write_bytes(original + b".include mine.cfg\n")
        with self.assertRaisesRegex(SystemExit, "servercommon.cfg"):
            sync.main("update", *self.refs)
        self.assertEqual(Path("src/file").read_text(), "old")
        self.assertEqual(installed.read_bytes(), original + b".include mine.cfg\n")
        installed.write_text("staged edit\n")
        self.command("-C", "exe", "add", "linux/servercommon.cfg")
        installed.write_bytes(original)
        with self.assertRaisesRegex(SystemExit, "servercommon.cfg"):
            sync.plan("exe", "master", True)
        self.assertEqual(self.command("-C", "exe", "show", ":linux/servercommon.cfg"), b"staged edit\n")

    def test_failed_config_checkout_restores_original(self):
        installed = self.old_appliance()
        before = installed.read_bytes()
        plan = sync.plan("exe", "master", True)
        with self.assertRaises(RuntimeError), sync.carry_configs("exe", plan[-1]):
            self.assertNotEqual(installed.read_bytes(), before)
            self.assertEqual((Path(".swg/previous") / installed).read_bytes(), before)
            raise RuntimeError("interrupted checkout")
        self.assertEqual(installed.read_bytes(), before)
        self.assertFalse(Path(".swg/previous").exists())


if __name__ == "__main__":
    unittest.main()
