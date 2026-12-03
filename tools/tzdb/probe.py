#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# ///
"""Relève les versions de tzdata affichées par la slide « Qui déploie quelle version de tzdata ? ».

Écrit slidev/data/tzdb-versions.json (lu par slidev/components/TzdbLayers.vue) et affiche le diff.
Tout passe par podman (conteneurs jetables) : rien n'est installé sur l'hôte.

  uv run tools/tzdb/probe.py                 # tout relever, afficher le diff, écrire le JSON
  uv run tools/tzdb/probe.py --dry-run       # ne rien écrire
  uv run tools/tzdb/probe.py --only img_      # seulement les clés dont le nom contient « img_ »
  uv run tools/tzdb/probe.py --set windows11='≈2026f' --set android=n/d   # valeurs manuelles
  uv run tools/tzdb/probe.py --list          # clés, et si la sonde est automatique ou manuelle
"""
import argparse
import json
import re
import subprocess
import sys
import threading
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "slidev" / "data" / "tzdb-versions.json"
VERSION_RE = re.compile(r"\b(20\d\d[a-z])\b")
ZI = "head -1 /usr/share/zoneinfo/tzdata.zi 2>/dev/null || true"  # « # version 2026f »


# Version du logiciel réellement testé (≠ la version de tzdata) : un script lance `echo @@TESTED=<sortie d'une commande>`,
# podman() en extrait le premier numéro (« Python 3.15.0 » -> 3.15.0) et le garde pour la sonde en cours (un thread par sonde).
TESTED_RE = re.compile(r"^@@TESTED=(.*)$", re.M)
_tl = threading.local()
OSV = ". /etc/os-release; echo @@TESTED=$VERSION_ID; "  # distributions : numéro de release de l'image


def podman(image: str, script: str, timeout: int = 600) -> str:
    cmd = ["podman", "run", "--rm", "--pull=newer", "--entrypoint", "sh", image, "-c", script]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0:
        raise RuntimeError(f"{image}: {r.stderr.strip().splitlines()[-1:] or r.returncode}")
    out = r.stdout
    if (m := TESTED_RE.search(out)):
        if (n := re.search(r"\d+(?:\.\d+)*", m.group(1))):
            _tl.tested = n.group(0)
        out = TESTED_RE.sub("", out)
    return out.strip()


def find_version(out: str) -> str:
    m = VERSION_RE.search(out)
    if not m:
        raise RuntimeError(f"pas de version dans : {out!r}")
    return m.group(1)


def zi(image: str, install: str = "", tested: str = OSV) -> str:
    """tzdata.zi du système de l'image ; « ∅ » si le paquet n'est pas installé (et que `install` est vide).
    `tested` : script qui affiche la version testée (par défaut, la release de l'OS de l'image)."""
    out = podman(image, f"{tested}{install}{ZI}")
    if not out and install:
        raise RuntimeError(f"{image}: l'installation de tzdata a échoué")
    return find_version(out) if out else "∅"


DEB = "apt-get update -qq >/dev/null 2>&1 && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq tzdata >/dev/null 2>&1; "
ALP = "apk add -q tzdata >/dev/null 2>&1; "
# php : timezone_version_get() renvoie « 2026.5 » = 2026e (cinquième release de l'année)
PHP = "php -r 'echo timezone_version_get();'"


def php(image: str) -> str:
    y, n = podman(image, "echo @@TESTED=$(php -r 'echo PHP_VERSION;'); " + PHP).split(".")[:2]
    return f"{y}{chr(96 + int(n))}"


def crate_file(crate: str, path_in_crate: str) -> str:
    """Contenu d'un fichier de la dernière version stable d'un crate (téléchargé depuis crates.io)."""
    import io, tarfile
    h = {"User-Agent": "talk-time-bugs-probe"}
    meta = json.load(urllib.request.urlopen(urllib.request.Request(f"https://crates.io/api/v1/crates/{crate}", headers=h), timeout=30))
    v = meta["crate"]["max_stable_version"]
    raw = urllib.request.urlopen(urllib.request.Request(f"https://static.crates.io/crates/{crate}/{crate}-{v}.crate", headers=h), timeout=60).read()
    with tarfile.open(fileobj=io.BytesIO(raw)) as t:
        return t.extractfile(f"{crate}-{v}/{path_in_crate}").read().decode(errors="replace")


ELIXIR = (
    "mix local.hex --force >/dev/null 2>&1; mix local.rebar --force >/dev/null 2>&1; "
    "cat > /tmp/t.exs <<'EOS'\n"
    "Mix.install([{:tzdata, \">= 0.0.0\"}])\n"
    "start = Tzdata.tzdata_version()\n"
    "v = Enum.reduce_while(1..24, start, fn _, _ -> Process.sleep(2500); n = Tzdata.tzdata_version(); if n != start, do: {:halt, n}, else: {:cont, n} end)\n"
    "IO.puts(v)\nEOS\n"
    "elixir /tmp/t.exs 2>&1 | tail -1"
)
NODE = "echo @@TESTED=$(node -v); node -p process.versions.tz"
NPM = "cd /tmp && npm i --silent --no-audit --no-fund {pkg} >/dev/null 2>&1; {js}"

# clé -> sonde (fonction sans argument). Les clés absentes de PROBES sont MANUELLES (voir MANUAL).
PROBES = {
    # Distributions (paquet tzdata installé dans un conteneur frais)
    "debian12": lambda: zi("docker.io/library/debian:12", DEB),
    "ubuntu2204": lambda: zi("docker.io/library/ubuntu:22.04", DEB),
    "ubuntu2404": lambda: zi("docker.io/library/ubuntu:24.04", DEB),
    "ubuntu2604": lambda: zi("docker.io/library/ubuntu:26.04", DEB),
    # Fedora (tag latest) et Arch (rolling) : version du paquet
    "fedora": lambda: find_version(podman("registry.fedoraproject.org/fedora:latest", OSV + "dnf install -y -q tzdata >/dev/null 2>&1; rpm -q tzdata")),
    "arch": lambda: find_version(podman("docker.io/library/archlinux:latest", "pacman -Sy --noconfirm tzdata >/dev/null 2>&1; pacman -Q tzdata")),
    # Alpine n'a pas de tzdata.zi : on lit la version du paquet (« tzdata-2026f-r0 »)
    "alpine322": lambda: find_version(podman("docker.io/library/alpine:3.22", OSV + ALP + "apk info tzdata | head -1")),
    # Node : ICU embarqué
    "node20": lambda: find_version(podman("docker.io/library/node:20", NODE)),
    "node22": lambda: find_version(podman("docker.io/library/node:22", NODE)),
    "node24": lambda: find_version(podman("docker.io/library/node:24", NODE)),
    "node26": lambda: find_version(podman("docker.io/library/node:26", NODE)),
    # Node 27 : pas de tag `node:27` avant la sortie (2027-04-22) ; alpha figée, à remplacer par `node:27` ensuite
    "node27": lambda: find_version(podman("docker.io/library/node:27.0.0-alpha.0.2.0-trixie", NODE)),
    # Copies embarquées
    "jvm17": lambda: find_version(podman("docker.io/library/eclipse-temurin:17", 'echo @@TESTED=$(java -version 2>&1 | head -1); grep -a -o -m1 -E "20[0-9]{2}[a-z]" "$JAVA_HOME/lib/tzdb.dat" | head -1')),
    # Go : `zoneinfo.zip` de GOROOT (fichier livré avec la toolchain) et copie `time/tzdata` compilée dans le binaire
    # (-tags timetzdata) viennent de la même source : `DATA=` de update.bash de la toolchain utilisée À LA COMPILATION.
    # La version n'est pas lisible dans un binaire : on la déduit de la toolchain (cf. notes : test Havana pour confirmer).
    "go127": lambda: find_version(podman("docker.io/library/golang:1.27", "echo @@TESTED=$(go version); grep -E '^DATA=' /usr/local/go/lib/time/update.bash")),
    "go127_bin": lambda: find_version(podman("docker.io/library/golang:1.27", "echo @@TESTED=$(go version); grep -E '^DATA=' /usr/local/go/lib/time/update.bash")),
    "php84": lambda: php("docker.io/library/php:8.4-cli"),
    "php83": lambda: php("docker.io/library/php:8.3-cli"),
    "php85": lambda: php("docker.io/library/php:8.5-cli"),
    "php86": lambda: php("docker.io/library/php:8.6-cli"),
    # Bibliothèques (installées dans un conteneur jetable)
    "lib_py_tzdata": lambda: find_version(podman("docker.io/library/python:3.14", "pip install -q tzdata >/dev/null 2>&1; python -c 'import tzdata;print(tzdata.IANA_VERSION)'")),
    "lib_py_pytz": lambda: find_version(podman("docker.io/library/python:3.14", "pip install -q pytz >/dev/null 2>&1; python -c 'import pytz;print(pytz.OLSON_VERSION)'")),
    "lib_js_moment": lambda: find_version(podman("docker.io/library/node:22", NPM.format(pkg="moment-timezone", js="node -p \"require('moment-timezone').tz.dataVersion\""))),
    "lib_rs_chrono_tz": lambda: re.search(r"Release (20\d\d[a-z])", crate_file("chrono-tz", "tz/NEWS")).group(1),
    "lib_rs_jiff_tzdb": lambda: find_version(crate_file("jiff-tzdb", "tzname.rs")[:300]),
    # Elixir : le paquet embarque une vieille version et se met à jour seul au démarrage ; on attend jusqu'à 60 s
    "lib_ex_tzdata": lambda: find_version(podman("docker.io/library/elixir:latest", ELIXIR)),
    "lib_rb_tzinfo_data": lambda: find_version(podman("docker.io/library/ruby:latest", "gem install -q tzinfo-data >/dev/null 2>&1; ruby -e 'require \"tzinfo/data\"; puts TZInfo::Data::Version::TZDATA'")),
    # Images de conteneurs (tzdata livré avec l'image, pas installé par nous)
    "img_python315": lambda: zi("docker.io/library/python:3.15", tested="echo @@TESTED=$(python -V); "),
    "img_node26": lambda: zi("docker.io/library/node:26", tested="echo @@TESTED=$(node -v); "),
    "img_golang127": lambda: zi("docker.io/library/golang:1.27", tested="echo @@TESTED=$(go version); "),
    "img_postgres19": lambda: zi("docker.io/library/postgres:19", tested="echo @@TESTED=$(postgres --version); "),
    "img_mariadb123": lambda: zi("docker.io/library/mariadb:12.3", tested="echo @@TESTED=$(mariadbd --version); "),  # base Ubuntu 24.04 avec tzdata installé
    "img_mysql97": lambda: zi("docker.io/library/mysql:9.7", tested="echo @@TESTED=$(mysqld --version); "),  # « 2026f-rearguard » : même release, autre format
    "img_ubuntu2604": lambda: zi("docker.io/library/ubuntu:26.04"),
    "img_alpine324": lambda: zi("docker.io/library/alpine:3.24"),
}

# clé -> comment la relever à la main (affiché par --list et en fin de relevé)
MANUAL = {
    "windows11": "pas de version publiée : lire les KB de sécurité du mois sur support.microsoft.com, recouper avec le contenu de la dernière tzdata ; garder le préfixe ≈",
    "android": "module Mainline « Time Zone Data » ; `adb shell cat /apex/com.android.tzdata/etc/tz/tz_version` ; sinon « n/d »",
    "postgres18": "copie par défaut : release notes des dernières versions mineures (« Update time zone data files to tzdata release XXXX »)",
    "lib_java_joda": "notes de version de Joda-Time (« Updated to tzdata 20XXx ») ; si la dernière version publiée n'a pas changé, la valeur reste valable",
    "lib_java_icu4j": "`TimeZone.getTZDataVersion()` avec la dernière icu4j (Maven Central), ou notes de version ICU",
    "lib_net_nodatime": "`TzdbDateTimeZoneSource.Default.VersionId` (dotnet), ou notes de version NodaTime ; si la dernière version publiée n'a pas changé, la valeur reste valable",
}


def _get(url: str) -> bytes:
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "talk-time-bugs-probe"}), timeout=30).read()


def _maven(path: str) -> str:
    """<release> de maven-metadata.xml (l'index de recherche Solr est en retard : ne pas l'utiliser)."""
    return re.search(r"<release>([^<]+)</release>", _get(f"https://repo1.maven.org/maven2/{path}/maven-metadata.xml").decode()).group(1)


def _is_pre(v: str) -> bool:
    return bool(re.search(r"[A-Za-z-]", v))


def _key(v: str) -> tuple[int, ...]:
    return tuple(int(x) for x in re.findall(r"\d+", v)[:3])


def _maven_all(path: str) -> list[str]:
    return re.findall(r"<version>([^<]+)</version>", _get(f"https://repo1.maven.org/maven2/{path}/maven-metadata.xml").decode())


def _crate(name: str) -> list[str]:
    d = json.loads(_get(f"https://crates.io/api/v1/crates/{name}"))
    return [d["crate"]["max_stable_version"]] + [x["num"] for x in d["versions"] if not x["yanked"]]


# clé (la même que dans "versions") -> toutes les versions publiées du paquet (hors retirées). Le numéro affiché à côté du
# nom est la plus récente version stable (celle que les sondes ci-dessus installent) ; les pré-versions plus récentes
# sont seulement signalées dans la sortie du script.
LIB_SOURCES = {
    "lib_py_tzdata": lambda: list(json.loads(_get("https://pypi.org/pypi/tzdata/json"))["releases"]),
    "lib_py_pytz": lambda: list(json.loads(_get("https://pypi.org/pypi/pytz/json"))["releases"]),
    "lib_js_moment": lambda: list(json.loads(_get("https://registry.npmjs.org/moment-timezone"))["versions"]),
    "lib_java_joda": lambda: _maven_all("joda-time/joda-time"),
    "lib_java_icu4j": lambda: _maven_all("com/ibm/icu/icu4j"),
    "lib_net_nodatime": lambda: json.loads(_get("https://api.nuget.org/v3-flatcontainer/nodatime/index.json"))["versions"],
    "lib_rs_chrono_tz": lambda: _crate("chrono-tz"),
    "lib_rs_jiff_tzdb": lambda: _crate("jiff-tzdb"),
    "lib_rb_tzinfo_data": lambda: [x["number"] for x in json.loads(_get("https://rubygems.org/api/v1/versions/tzinfo-data.json"))],
    "lib_ex_tzdata": lambda: [r["version"] for r in json.loads(_get("https://hex.pm/api/packages/tzdata"))["releases"]],
}


def lib_version(key: str) -> tuple[str, list[str]]:
    """(dernière version stable, pré-versions plus récentes que celle-ci)."""
    allv = LIB_SOURCES[key]()
    stable = max((v for v in allv if not _is_pre(v)), key=_key)
    newer = sorted((v for v in allv if _is_pre(v) and _key(v) > _key(stable)), key=_key)
    return stable, newer


def iana_releases() -> list[str]:
    req = urllib.request.Request("https://api.github.com/repos/eggert/tz/tags?per_page=30", headers={"User-Agent": "talk-time-bugs-probe"})
    tags = [t["name"] for t in json.load(urllib.request.urlopen(req, timeout=30)) if re.fullmatch(r"20\d\d[a-z]", t["name"])]
    return sorted(tags, reverse=True)


def tag_date(tag: str) -> str | None:
    """Date du tag signé (UTC), sinon None."""
    try:
        h = {"User-Agent": "talk-time-bugs-probe"}
        ref = json.load(urllib.request.urlopen(urllib.request.Request(f"https://api.github.com/repos/eggert/tz/git/ref/tags/{tag}", headers=h), timeout=30))
        obj = ref["object"]
        if obj["type"] != "tag":
            return None
        t = json.load(urllib.request.urlopen(urllib.request.Request(obj["url"], headers=h), timeout=30))
        return datetime.fromisoformat(t["tagger"]["date"].replace("Z", "+00:00")).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    except Exception:
        return None


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--only", help="sous-chaîne de clé à relever")
    ap.add_argument("--set", action="append", default=[], metavar="CLE=VALEUR", help="valeur manuelle")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--jobs", type=int, default=4)
    a = ap.parse_args()

    data = json.loads(DATA.read_text())
    old = dict(data["versions"])
    data.setdefault("tested", {})
    old_tested = dict(data["tested"])
    if a.list:
        for k in data["versions"]:
            print(f"{k:20} {'auto' if k in PROBES else 'MANUEL : ' + MANUAL.get(k, '?')}")
        return 0

    # 1. dernière release IANA
    rel = iana_releases()
    data["meta"].update(latest=rel[0], late_since=rel[1], snapshot_date=datetime.now().strftime("%Y-%m-%d"))
    if (d := tag_date(rel[0])):
        data["meta"]["latest_date"] = d
    print(f"IANA : dernière release {rel[0]} ({data['meta']['latest_date']}), précédente {rel[1]}")

    # 2. sondes automatiques
    todo = [k for k in PROBES if not a.only or a.only in k]
    errors: dict[str, str] = {}

    def run(k):
        _tl.tested = None
        try:
            return k, PROBES[k](), None, _tl.tested
        except Exception as e:  # une sonde qui casse ne doit pas bloquer les autres
            return k, None, str(e), None

    with ThreadPoolExecutor(a.jobs) as ex:
        for k, v, err, tested in ex.map(run, todo):
            if err:
                errors[k] = err
                print(f"  ✗ {k}: {err}", file=sys.stderr)
            else:
                data["versions"][k] = v
                if tested:
                    data["tested"][k] = tested
                print(f"  ✓ {k} = {v}" + (f"   (testé : {tested})" if tested else ""))

    # 2bis. numéros de version des bibliothèques (champ « libs » du JSON)
    data.setdefault("libs", {})
    old_libs = dict(data["libs"])
    for k in LIB_SOURCES:
        if a.only and a.only not in k:
            continue
        try:
            data["libs"][k], newer = lib_version(k)
            more = f"   ⚠ plus récent (pré-version) : {', '.join(newer[-3:])}" if newer else ""
            print(f"  ✓ {k} (paquet) = {data['libs'][k]}{more}")
        except Exception as e:
            errors[f"{k}(paquet)"] = str(e)
            print(f"  ✗ {k} (paquet): {e}", file=sys.stderr)

    # 3. valeurs manuelles
    for kv in a.set:
        k, _, v = kv.partition("=")
        if k not in data["versions"]:
            sys.exit(f"clé inconnue : {k}")
        data["versions"][k] = v

    # 4. diff
    print("\nDiff :")
    changed = False
    for k, v in data["versions"].items():
        if old.get(k) != v:
            changed = True
            print(f"  {k}: {old.get(k)} -> {v}")
    for k, v in data["libs"].items():
        if old_libs.get(k) != v:
            changed = True
            print(f"  {k} (paquet): {old_libs.get(k)} -> {v}")
    for k, v in data["tested"].items():
        if old_tested.get(k) != v:
            changed = True
            print(f"  {k} (testé): {old_tested.get(k)} -> {v}")
    if not changed:
        print("  (aucune version ne change)")
    if errors:
        print(f"\nSondes en échec (valeur conservée, à traiter à la main) : {', '.join(errors)}")
    untouched = [k for k in MANUAL if k not in a.set and (not a.only or a.only in k)]
    if untouched:
        print("\nÀ vérifier à la main (voir README.md) :")
        for k in untouched:
            print(f"  {k} = {data['versions'][k]}  ← {MANUAL[k]}")

    if not a.dry_run:
        DATA.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
        print(f"\nÉcrit : {DATA}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
