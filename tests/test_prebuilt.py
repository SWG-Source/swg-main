"""Offline tests for the single-file server installation."""
import contextlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("prepare", ROOT / "docker/prepare.py")
prepare = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prepare)


class Volumes(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.pg, self.init, self.game, self.templates = (self.root / name for name in
                                                        ("pgdata", "pginit", "game", "templates"))
        for path in (self.pg, self.init, self.game, self.templates):
            path.mkdir()
        shutil.copy(ROOT / "docker/postgresql-init.sql", self.templates)
        (self.templates / "stationchat.db").write_bytes(b"fresh")
        self.version = self.pg / "19/docker/PG_VERSION"

    def run_setup(self):
        with mock.patch.object(os, "fchown"), mock.patch.object(os, "chown"), \
                contextlib.redirect_stdout(None):
            prepare.prepare(self.pg, self.init, self.game, self.templates)

    def installed(self):
        self.run_setup()
        self.version.parent.mkdir(parents=True)
        self.version.write_text("19\n")
        (self.game / ".release").write_text("1" * 40 + "\n")
        (self.game / "stationchat.db").write_bytes(b"saved messages")

    def test_credentials_and_chat_are_created_once(self):
        self.run_setup()
        admin = (self.init / ".admin").read_text().strip()
        secret = (self.game / ".pgpass").read_text().strip().split(":")[-1]
        for password in (admin, secret):
            self.assertRegex(password, r"^[a-f0-9]{64}$")
        self.assertNotEqual(admin, secret)
        self.assertIn(secret, (self.init / "10-swg.sql").read_text())
        for file in list(self.init.iterdir()) + list(self.game.iterdir()):
            self.assertEqual(stat.S_IMODE(file.stat().st_mode), 0o600)
        self.assertEqual((self.game / ".release").read_text(), "pending\n")
        self.installed()  # also retries before postgres has run
        originals = {f: f.read_bytes() for f in self.root.rglob("*") if f.is_file()}
        self.run_setup()
        for path, contents in originals.items():
            self.assertEqual(path.read_bytes(), contents)
        self.assertEqual((self.init / ".admin").read_text().strip(), admin)

    def test_missing_volume_never_recreates_world_or_chat(self):
        self.installed()
        for path in (self.pg, self.init, self.game):
            with self.subTest(path=path.name):
                backup = path.with_suffix(".original")
                path.rename(backup)
                path.mkdir()
                with self.assertRaises(SystemExit):
                    self.run_setup()
                self.assertFalse(list(path.iterdir()))
                path.rmdir()
                backup.rename(path)

    def test_unmanaged_or_partial_volumes(self):
        for path in (self.pg / "PG_VERSION", self.init / ".admin", self.game / "stationchat.db"):
            with self.subTest(path=path.name):
                path.write_bytes(b"existing")
                with self.assertRaises(SystemExit):
                    self.run_setup()
                self.assertEqual(path.read_bytes(), b"existing")
                path.unlink()

    def test_reject_mismatched_version_and_credentials(self):
        self.installed()
        self.version.write_text("18\n")
        with self.assertRaisesRegex(SystemExit, "PostgreSQL 19"):
            self.run_setup()
        self.version.write_text("19\n")
        (self.pg / "PG_VERSION").write_text("16\n")
        with self.assertRaisesRegex(SystemExit, "PostgreSQL 19"):
            self.run_setup()
        (self.pg / "PG_VERSION").unlink()
        (self.game / ".pgpass").write_text("postgres:5432:swg:swg:" + "f" * 64 + "\n")
        with self.assertRaisesRegex(SystemExit, "Mismatched"):
            self.run_setup()

    def test_planets_come_from_the_original_template_on_every_start(self):
        cfg = "startPlanet=corellia\nstartPlanet=endor\n#startPlanet=tutorial\nstartPlanet=tatooine\n"
        (self.templates / "localOptions.cfg").write_text(cfg)
        with mock.patch.dict(os.environ, SWG_CLUSTER="swg", SWG_PUBLIC_IP="127.0.0.1",
                             SWG_PLANETS="corellia,tatooine"):
            prepare.configure(self.templates, self.game)
            self.assertEqual((self.game / "localOptions.cfg").read_text(),
                             cfg.replace("startPlanet=endor", "#startPlanet=endor"))
            os.environ["SWG_PLANETS"] = "all"
            prepare.configure(self.templates, self.game)
            self.assertEqual((self.game / "localOptions.cfg").read_text(), cfg)
            for planets in ("", "tutorial", "corellia,no_such_planet"):
                os.environ["SWG_PLANETS"] = planets
                with self.assertRaises(SystemExit):
                    prepare.configure(self.templates, self.game)

    def test_invalid_address_or_cluster_fails_before_world_creation(self):
        for address, cluster in (("0.0.0.0", "swg"), ("224.0.0.1", "swg"),
                                 ("127.0.0.1", "first\nsecond")):
            with self.subTest(address=address, cluster=cluster), \
                    mock.patch.dict(os.environ, SWG_PUBLIC_IP=address, SWG_CLUSTER=cluster), \
                    self.assertRaises(SystemExit):
                prepare.configure(self.templates, self.game)


@unittest.skipUnless(shutil.which("docker"), "requires the Docker Compose CLI")
class StandaloneCompose(unittest.TestCase):
    def test_single_file_with_no_checkout_or_secrets(self):
        if subprocess.call(["docker", "compose", "version"], stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL):
            self.skipTest("requires Docker Compose v2")
        env = {k: v for k, v in os.environ.items() if not k.startswith(("SWG_", "COMPOSE_"))}
        with tempfile.TemporaryDirectory() as tmp:
            shutil.copy(ROOT / "compose.yaml", tmp)
            for ip in ("127.0.0.1", "10.0.0.220"):
                if ip != "127.0.0.1":
                    env["SWG_PUBLIC_IP"] = ip
                config = json.loads(subprocess.check_output(
                    ["docker", "compose", "config", "--format", "json"], cwd=tmp, env=env))
                self.assertEqual(config["name"], "swg-server")
                services = config["services"]
                self.assertEqual(set(services), {"setup", "postgres", "swg"})
                for service in services.values():
                    self.assertNotIn("build", service)
                    self.assertTrue(all(v["type"] == "volume" for v in service["volumes"]))
                    self.assertNotIn("PGPASSWORD", service.get("environment", {}))
                pg, swg, setup = services["postgres"], services["swg"], services["setup"]
                self.assertEqual(swg["image"], "ghcr.io/swg-source/swg:pg19")
                self.assertEqual(setup["image"], swg["image"])
                self.assertEqual(setup["network_mode"], "none")
                self.assertEqual(pg["image"], "postgres:19-bookworm")
                self.assertNotIn("ports", pg)
                self.assertEqual(pg["depends_on"]["setup"]["condition"], "service_completed_successfully")
                self.assertEqual(swg["depends_on"]["postgres"]["condition"], "service_healthy")
                self.assertEqual({v["source"] for v in swg["volumes"]}, {"game"})
                self.assertEqual(swg["environment"]["SWG_PUBLIC_IP"], ip)
                self.assertEqual({port["host_ip"] for port in swg["ports"]}, {ip})
                self.assertEqual({(port["target"], port["protocol"]) for port in swg["ports"]},
                                 {(p, proto) for p in (44451, 44452, 44453, 44462, 44463, 44464)
                                  for proto in ("tcp", "udp")})
