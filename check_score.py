# Copyright 2026 Trevor Murphy, Geography Utilities

import sqlite3
from prompt_toolkit.completion import WordCompleter
from prompt_toolkit.validation import Validator
from prompt_toolkit import prompt
from pathlib import Path
import json
import sys
import os
import shutil
from get_database import download
from time import sleep

APP_NAME = "Urbanstats Score Checker"


# ----------------------------
# ENV DETECTION
# ----------------------------
def is_frozen():
    return bool(
        getattr(sys, "frozen", False)
        or getattr(sys, "__compiled__", False)
        or "__compiled__" in globals()
    )


def get_app_dir():
    if is_frozen():
        return Path(sys.executable).parent
    return Path(__file__).resolve().parent


def get_seed_db_path():
    """
    Read-only bundled database location.
    Nuitka/Inno Setup should keep it next to the executable, but we accept
    a couple of common layouts so the app still starts if packaging flattens
    or relocates the data directory.
    """
    candidates = []

    if is_frozen():
        candidates.extend(
            [
                APP_DIR / "data" / "zips.sqlite",
                APP_DIR / "zips.sqlite",
            ]
        )

    candidates.append(Path(__file__).resolve().parent / "data" / "zips.sqlite")

    for candidate in candidates:
        if candidate.exists():
            return candidate

    bundled_seed = APP_DIR / "data" / "zips.sqlite"
    bundled_seed.parent.mkdir(parents=True, exist_ok=True)
    download(bundled_seed)
    return bundled_seed


def get_data_dir():
    """
    Writable runtime directory (cache + sqlite in installed mode)
    """
    if is_frozen():
        local_appdata = os.environ.get("LOCALAPPDATA") or os.environ.get("APPDATA")
        if local_appdata:
            base = Path(local_appdata) / APP_NAME
        else:
            base = Path.home() / "AppData" / "Local" / APP_NAME
    else:
        base = Path(__file__).resolve().parent / "data"

    base.mkdir(parents=True, exist_ok=True)
    return base


APP_DIR = get_app_dir()
DATA_DIR = get_data_dir()


# ----------------------------
# PATHS
# ----------------------------
CACHE_PATH = DATA_DIR / "cache.json"

if is_frozen():
    DB_PATH = DATA_DIR / "zips.sqlite"

    # first-run DB copy
    if not DB_PATH.exists():
        shutil.copy2(get_seed_db_path(), DB_PATH)
else:
    DB_PATH = Path(__file__).resolve().parent / "data" / "zips.sqlite"
    if not DB_PATH.exists():
        download(DB_PATH)


# ----------------------------
# DATABASE
# ----------------------------
con = sqlite3.connect(str(DB_PATH))
cur = con.cursor()




# ----------------------------
# LOAD DB META
# ----------------------------
cur.execute("PRAGMA table_info(zip_percentiles)")
column_names = [row[1] for row in cur.fetchall()]

cur.execute("SELECT longname FROM zip_percentiles")
zips = [row[0] for row in cur.fetchall()]


category_completer = WordCompleter(column_names, ignore_case=True, sentence=True)
zip_completer = WordCompleter(zips, ignore_case=True)


category_validator = Validator.from_callable(
    lambda text: text in column_names,
    error_message="Please select a valid field.",
)

zip_validator = Validator.from_callable(
    lambda text: text in zips,
    error_message="Please select a valid ZIP.",
)

bool_validator = Validator.from_callable(
    lambda text: text.lower() in {"y", "yes", "n", "no", ""},
    error_message="Enter y or n.",
)


# ----------------------------
# CORE FUNCTIONS
# ----------------------------
def get_values(headers: list, target: str):
    quoted = [f'"{c}"' for c in headers]
    query = f"SELECT {', '.join(quoted)} FROM zip_percentiles WHERE longname = ?"

    cur.execute(query, (target,))
    return cur.fetchone()


def check_score(target_row, check_row):
    if not target_row or not check_row:
        return -1

    if len(target_row) != len(check_row):
        return -1

    return sum(1000 - 10 * abs(a - b) for a, b in zip(target_row, check_row))


# ----------------------------
# MAIN
# ----------------------------
def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    use_cached = False

    if CACHE_PATH.exists():
        ans = prompt(
            "Cached data found. Use? [Y/n]: ",
            validator=bool_validator,
        ).strip().lower()

        use_cached = not ans.startswith("n")

    if use_cached:
        with open(CACHE_PATH, "r") as f:
            cached = json.load(f)

        target_zip = cached["target_zip"]
        cat1 = cached["cat1"]
        cat2 = cached["cat2"]
        cat3 = cached["cat3"]
        cat4 = cached["cat4"]
        cat5 = cached["cat5"]

        check_zip = prompt(
            "ZIP to check: ",
            completer=zip_completer,
            validator=zip_validator,
        )

    else:
        target_zip = prompt("Target ZIP: ", completer=zip_completer, validator=zip_validator)
        check_zip = prompt("ZIP to check: ", completer=zip_completer, validator=zip_validator)

        cat1 = prompt("Category 1: ", completer=category_completer, validator=category_validator)
        cat2 = prompt("Category 2: ", completer=category_completer, validator=category_validator)
        cat3 = prompt("Category 3: ", completer=category_completer, validator=category_validator)
        cat4 = prompt("Category 4: ", completer=category_completer, validator=category_validator)
        cat5 = prompt("Category 5: ", completer=category_completer, validator=category_validator)

        cache = {
            "target_zip": target_zip,
            "cat1": cat1,
            "cat2": cat2,
            "cat3": cat3,
            "cat4": cat4,
            "cat5": cat5,
        }

        CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)

        with open(CACHE_PATH, "w") as f:
            json.dump(cache, f, indent=4)


    headers = [cat1, cat2, cat3, cat4, cat5]

    target_values = get_values(headers, target_zip)
    check_values = get_values(headers, check_zip)

    score = check_score(target_values, check_values)

    print(
        f"\nScore: {score}\n"
        f"\nZIP {check_zip} compared to {target_zip}\n"
        f"Categories: {headers}"
    )


# ----------------------------
# ENTRY
# ----------------------------
main()
# print()
# print("Cache saved to " + str(CACHE_PATH))
sleep(3)


con.close()