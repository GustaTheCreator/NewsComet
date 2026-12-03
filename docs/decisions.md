# Decisions

2026-12-03 — The server reads data/users.csv relative to the repository root — one fixed path instead of a file expected in the working directory
2026-12-03 — One multicast socket is created before forking and shared by all sessions — topic sockets created inside one session were not usable from the others
