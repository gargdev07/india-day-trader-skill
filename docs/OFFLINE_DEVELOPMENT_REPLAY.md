# Offline development replay

The private snapshot in the workspace work directory contains market data, five development trade files, project source, configuration, the experiment ledger, protocol lock and benchmark context. Keep it local and outside Git. It contains no container image or dependency installer.

The archive builder checks the development record IDs, strategies and recorded trade hashes. Verify the archive SHA-256 against the separately recorded build digest before extracting it into an empty directory. The internal manifest detects accidental changes and does not authenticate its own origin.

## Execution boundary

Use only a trusted, already offline Linux host. Neither launch option starts Docker Desktop or WSL. Process network isolation cannot prevent host telemetry.

## Native Linux option

The native kit `private-linux-replay.zip` includes the one-shot systemd system unit and a standalone input verifier. It requires a dedicated offline machine with systemd, network and mount namespaces, and seccomp support. Verify the outer ZIP digest before extracting it or running any included script. The kit contains no credentials, operating system or Linux wheels.

1. Extract into an empty private staging directory. From there run `python3 -I -B scripts/check_linux_inputs.py`. Place only the contents of the verified `inputs/` directory in a new root-owned `/inputs`, readable by a dedicated unprivileged user and group named `quant-replay`. Give only this account write access to an empty `/output`. Do not reuse existing directories containing other data.
2. Provide a trusted root-owned Python 3.13 environment at `/opt/quant-replay` with the dependencies below installed from Linux-compatible packages. The Windows wheels cannot be reused.
3. Verify the separate unit with `systemd-analyze verify ./scripts/india-quant-replay.service`. On success, install it as a root-owned file under `/etc/systemd/system/`, run `systemctl daemon-reload` and start it once with `systemctl start india-quant-replay.service`. There is no boot activation or automatic restart.
4. Inspect `systemctl show india-quant-replay.service -p Result -p ExecMainStatus` and the unit journal. Accept only a fresh output after a successful run with exit code zero. If setup or isolation checks fail, leave the checks in place and discard any partial result.

## Container option

Use an existing local engine with a preloaded, reviewed research image.

The runtime needs Python 3.13, NumPy 2.2.2, PyArrow 23.0.1, websockets 16.0 and India timezone data. Use a fresh container with no networking, no image pulls, no capabilities, no new privileges and a non-root UID. Mount the extracted snapshot read-only at `/inputs` and an empty writable results directory at `/output`. The root filesystem must be read-only with writable temporary storage at `/tmp`. Do not expose host sockets, credentials or the production dashboard directory.

The entry point is `python -I -B /inputs/india-day-trader-skill/scripts/isolated_replay.py`. It checks the runtime and snapshot before importing the engine. A successful run writes a new `pbo_replay_exit_series_20261222.json` only after all five accounts reconcile. Discard any output from a nonzero exit. Verify the result against the current dashboard context before importing it. The original report remains separate.

This is a development replay for July 2020 through October 2025. It cannot supply independent qualification, intraday candle evidence or permission to trade.
