# GSU Smart Campus Scheduler (CS 11 Final Project, Group 3)

## Requirements
Python 3.8 or newer. No extra packages.

## Install and run
1. Download or clone the project and open a terminal in the `gsu_scheduler` folder.
2. `python main.py` opens the menu. `python main.py --all` runs all five modules.
3. `python -m unittest discover -s tests -v` runs the tests.

Use `python3` if `python` is not found. To use other files: `python main.py --data FOLDER`.

## Input files (`data/`)
Columns are read by position and the first line is a header. Lists use `;`.

| File | Columns |
|---|---|
| a1_prerequisites.csv, a2_cycle_test.csv | code, title, prerequisites |
| a3_rules.csv | rule, statement (`~ & \| -> <->` or logic symbols) |
| a4_enrollments.csv | student, subjects |
| a5_campus_map.csv | location A, location B, metres |
| a6_counting.csv | id, topic, type, inputs (`n=8;r=5`) |

## Structure
`main.py` (menu), `scheduler/m1..m5` (one file per module), `tests/`.
