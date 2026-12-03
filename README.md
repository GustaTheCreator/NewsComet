<p align="center">
  <img src="res/logo.png" alt="NewsComet logo" width="200px">
</p>

# NewsComet

A news distribution system for UNIX-like systems, written in C. Journalists publish news on topics; readers subscribe and receive them over UDP multicast. Users log in over TCP, administrators manage accounts over UDP. Final assignment of a Networks and Communications course.

## Build

Linux or WSL, with `gcc` and `make`.

```bash
git clone https://github.com/GustaTheCreator/NewsComet.git
cd NewsComet
make
```

## Run

Start the server from the repository root, because it reads and writes `data/users.csv`:

```bash
./news_server.exe
```

Then, in other terminals (use the server's address instead of `localhost` on another machine):

```bash
./news_client.exe localhost 9000    # readers and journalists, TCP
./news_admin.exe localhost 8999     # administrators, UDP
```

`Ctrl+C` on the server shuts it down.

## Accounts

`data/users.csv` holds `username,password,level` with demo accounts. Level 0 is a reader, 1 a journalist, 2 an administrator. For example `admin` / `admin` (administrator), `ana` / `an123` (journalist), `jorge` / `jg123` (reader).

## Commands

| Client | Command | Level |
| --- | --- | --- |
| news_client | `LIST_TOPICS`, `SUBSCRIBE_TOPIC [id]`, `READ_NEWS [id]`, `QUIT` | any |
| news_client | `CREATE_TOPIC [id] [title]`, `SEND_NEWS [id] [text]` | 1 or 2 |
| news_admin | `LOGIN [user] [password]`, `ADD_USER [user] [password] [level]`, `DEL_USER [user]`, `LIST_USERS`, `QUIT`, `QUIT_SERVER` | 2 |

## Test

```bash
make test
```

Needs `python3`. It runs the three programs end to end on the ports above, using a copy of the users file.

## Limitations

This is coursework, not something to expose to a network: passwords are stored and sent in plain text, an administrator session is identified only by IP address, and TCP messages have no framing.
