"""Private PostgreSQL test cluster. Clients connect only through its Unix socket."""
import os
from pathlib import Path
import subprocess
import tempfile


def command(*args, input_text=None, check=True, env=None):
    result = subprocess.run(args, input=input_text, text=True, encoding="utf-8",
                            capture_output=True, env=env)
    if check and result.returncode:
        raise RuntimeError(result.stderr.strip() or f"Échec de {args[0]}")
    return result


class LocalPostgres:
    def __init__(self):
        bindir = Path(command("pg_config", "--bindir").stdout.strip())
        self.directory = tempfile.TemporaryDirectory(prefix="qgis-pg-")
        self.host = self.directory.name
        data = Path(self.host) / "data"
        self.pg_ctl = [bindir / "pg_ctl", "-D", data]
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("PG")}
        self.env.update(PGHOST=self.host, PGPORT="5432", PGUSER="postgres")
        try:
            command(bindir / "initdb", "-D", data, "-U", "postgres", "-A", "trust",
                    "--no-locale", "--encoding=UTF8", env=self.env)
            log = Path(self.host) / "postgres.log"
            with (data / "postgresql.conf").open("a", encoding="utf-8") as config:
                config.write("\nlisten_addresses = ''\nport = 5432\nunix_socket_directories = '" +
                             self.host.replace("'", "''") + "'\n")
            result = command(*self.pg_ctl, "-l", log, "-w", "start", check=False, env=self.env)
            if result.returncode:
                raise RuntimeError(result.stderr + log.read_text(encoding="utf-8"))
        except BaseException:
            self.directory.cleanup()
            raise

    def close(self):
        command(*self.pg_ctl, "-m", "fast", "-w", "stop", env=self.env)
        self.directory.cleanup()


def sql(cluster, statement, check=True, database="postgres"):
    return command("psql", "-XAt", "-v", "ON_ERROR_STOP=1", "-d", database,
                   input_text=statement, env=cluster.env, check=check)
