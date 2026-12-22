# NEXUS SIM Registration Manager

Educational Python + Kivy Android app for demonstrating SIM registration
workflows using synthetic data only.

## Tech

- Python 3 / Kivy 2.3.0
- SQLite
- Buildozer + Android SDK/NDK (arm64-v8a)
- GitHub Actions CI

## Features

- Customer registration (with SIM Barcode & PUK)
- Records search / filter / edit / delete
- Admin review (Approve / Reject)
- Admin panel with three-dot menu
- PBKDF2 password hashing, sessions, audit logs
- Database backup & restore

## Default admin

- Username: `admin`
- Password: `2468` (change it from menu -> Change Password)

## Build

Push to `main`. GitHub Actions builds the APK automatically.
Download it from the run's **Artifacts** section.

## Disclaimer

Independent educational project. Not affiliated with any telecom operator.
No real SIM registration is performed.
