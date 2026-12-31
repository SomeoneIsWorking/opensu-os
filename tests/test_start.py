"""The parts of the start that would lock a person out, or leave the machine without a network, when wrong (plan 37)."""

from __future__ import annotations

import importlib.machinery
import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
PARTS = Path(__file__).resolve().parent.parent / "system_files" / "usr" / "libexec" / "opensu-os"


def part(name: str):  # noqa: ANN201
    loader = importlib.machinery.SourceFileLoader(name.replace("-", "_"), str(PARTS / name))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    loader.exec_module(module)
    return module


class PeopleOfTheOlderSystem(unittest.TestCase):
    def test_a_renamed_person_signs_in_to_the_older_system(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            now, older = Path(folder) / "now", Path(folder) / "older"
            for etc, name, extra in ((now, "ally", "newd:x:970:\n"), (older, "bazzite", "oldd:x:980:\n")):
                etc.mkdir()
                (etc / "passwd").write_text(f"root:x:0:0::/root:/bin/bash\n{name}:x:1000:1000::/home/{name}:/bin/bash\n")
                (etc / "shadow").write_text(f"root:!::0:99999:7:::\n{name}:$y$of-{name}:20000:0:99999:7:::\n")
                (etc / "group").write_text(f"root:x:0:\nwheel:x:10:{name}\n{extra}{name}:x:1000:\n")
                (etc / "gshadow").write_text(f"root:::\nwheel:::{name}\n{name}:!::\n")
            part("start-good").carry_people(now, older)
            self.assertEqual((older / "passwd").read_text().count("1000:1000"), 1)
            self.assertIn("ally:x:1000:1000::/home/ally", (older / "passwd").read_text())
            self.assertIn("ally:$y$of-ally:", (older / "shadow").read_text())
            group = (older / "group").read_text()
            self.assertIn("wheel:x:10:ally\n", group)
            self.assertIn("oldd:x:980:\n", group)
            self.assertNotIn("newd", group)
            self.assertIn("wheel:::ally\n", (older / "gshadow").read_text())
            for file in ("passwd", "shadow", "group", "gshadow"):
                self.assertNotIn("bazzite", (older / file).read_text())


class WayInOfADamagedSystem(unittest.TestCase):
    def test_a_ruined_etc_does_not_say_that_nobody_may_sign_in(self) -> None:
        damaged = part("way-in-save").damaged
        with tempfile.TemporaryDirectory() as folder:
            etc = Path(folder)
            self.assertTrue(damaged(etc))
            (etc / "systemd" / "system").mkdir(parents=True)
            (etc / "passwd").write_text("root:x:0:0::/root:/bin/bash\n")
            (etc / "shadow").write_text("root:!::::::\n")
            self.assertFalse(damaged(etc))
            (etc / "passwd").write_text("garbage\n")
            self.assertTrue(damaged(etc))


class SavedNetworks(unittest.TestCase):
    def block(self, text: str) -> str | None:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "one.nmconnection"
            path.write_text(text)
            return part("way-in-save").network(path)

    def test_name_and_password_reach_wpa_supplicant_as_they_are(self) -> None:
        block = self.block('[connection]\ntype=wifi\n[wifi]\nssid=Caf\\sé; home\n[wifi-security]\nkey-mgmt=wpa-psk\n'
                           'psk=a"b\\\\c#d=e\n')
        self.assertIn(f"ssid={'Caf é; home'.encode().hex()}\n", block)
        self.assertIn('psk="a"b\\c#d=e"\n', block)

    def test_a_password_the_system_does_not_have_leaves_the_network_out(self) -> None:
        self.assertIsNone(self.block("[connection]\ntype=wifi\n[wifi]\nssid=x\n[wifi-security]\nkey-mgmt=wpa-psk\npsk-flags=1\n"))

    def test_an_open_network_needs_no_password(self) -> None:
        self.assertIn("key_mgmt=NONE", self.block("[connection]\ntype=wifi\n[wifi]\nssid=82;111;\n"))


class SlowClock(unittest.TestCase):
    def limits(self, *command: str) -> list[str]:
        generator = PARTS.parent.parent / "lib" / "systemd" / "system-generators" / "opensu-os-slow-clock"
        with tempfile.TemporaryDirectory() as folder:
            subprocess.run([*command, str(generator), folder, folder, folder], check=True, capture_output=True)
            return sorted(str(path.relative_to(folder)) for path in Path(folder).rglob("*.conf"))

    def test_a_crawling_processor_lifts_the_limits_and_a_normal_one_keeps_them(self) -> None:
        self.assertEqual(self.limits(), [])
        crawl = ("systemd-run", "--user", "--scope", "--quiet", "-p", "CPUQuota=3%", "-p", "CPUQuotaPeriodSec=10ms")
        self.assertIn("service.d/50-opensu-os-slow-clock.conf", self.limits(*crawl))


class BatteryAsleep(unittest.TestCase):
    """The sleep hook over a made-up battery and clock, its commands written down instead of run."""

    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.battery = self.root / "supply" / "BAT0"
        for path in (self.battery, self.root / "rtc", self.root / "run", self.root / "bin"):
            path.mkdir(parents=True)
        (self.battery / "type").write_text("Battery\n")
        (self.root / "rtc" / "wakealarm").write_text("")
        for command in ("systemctl", "systemd-run"):
            path = self.root / "bin" / command
            path.write_text(f'#!/bin/sh\necho "{command} $*" >>/run/opensu-os/asked\n')
            path.chmod(0o755)

    def hook(self, moment: str, charge: int, status: str = "Discharging") -> str:
        (self.battery / "capacity").write_text(f"{charge}\n")
        (self.battery / "status").write_text(f"{status}\n")
        asked = self.root / "run" / "asked"
        asked.unlink(missing_ok=True)
        hook = PARTS.parent.parent / "lib" / "systemd" / "system-sleep" / "opensu-os-battery"
        subprocess.run(["bwrap", "--dev-bind", "/", "/", "--tmpfs", "/sys", "--bind", str(self.root / "supply"),
                        "/sys/class/power_supply", "--bind", str(self.root / "rtc"), "/sys/class/rtc/rtc0", "--tmpfs", "/run",
                        "--bind", str(self.root / "run"), "/run/opensu-os", "--setenv", "PATH",
                        f"{self.root / 'bin'}:/usr/bin", str(hook), moment, "suspend"], check=True)
        return asked.read_text() if asked.is_file() else ""

    def alarm_came(self) -> None:
        state = self.root / "run" / "battery-asleep"
        due, start, before = state.read_text().split()
        state.write_text(f"{int(due) - 1000000} {int(start) - 1000000} {before}\n")

    def test_it_powers_off_when_the_alarm_finds_the_battery_low(self) -> None:
        self.hook("pre", 40)
        self.assertGreater(int((self.root / "rtc" / "wakealarm").read_text()), 0)
        self.alarm_came()
        self.assertIn("poweroff", self.hook("post", 11))

    def test_it_sleeps_on_when_there_is_charge_left(self) -> None:
        self.hook("pre", 40)
        self.alarm_came()
        self.assertIn("suspend", self.hook("post", 30))

    def test_a_person_who_wakes_it_is_left_alone(self) -> None:
        self.hook("pre", 40)
        self.assertEqual(self.hook("post", 11), "")

    def test_on_the_charger_it_sets_no_alarm(self) -> None:
        self.hook("pre", 40, "Charging")
        self.assertEqual((self.root / "rtc" / "wakealarm").read_text(), "")


if __name__ == "__main__":
    unittest.main()
