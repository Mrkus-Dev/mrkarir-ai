# STB persistence recovery

User-run tool for the observed STB: Armbian on USB (`sdb2`), SSD mounted at `/srv/mrk-ssd`, internal eMMC `mmcblk2` with existing Btrfs partition 4, n8n container `mrkx-n8n`. It does **not** provide remote terminal access.

## Run once on STB

Download `persist.py` from a reviewed immutable commit, verify the SHA-256 given with it, and run `python3 persist.py apply` as root. Allow enough time for three eMMC reads plus compression (potentially tens of minutes). No automatic reboot is performed.

1. Validate SSD, eMMC type, persistent n8n mount and SQLite database.
2. Back up eMMC user area and both boot partitions to SSD; verify decompressed image SHA against a fresh device read. No formatting, repartitioning, fsck or OS replacement.
3. Mount existing eMMC Btrfs partition 4. Stop n8n briefly, copy and compare files/owners/modes, bind its internal data onto the original host data path. Keep the original SSD copy for rollback.
4. Add systemd mount dependencies and Docker restart policy; wait up to five minutes for n8n readiness. No periodic forced restart of a healthy container.
5. Store both website repositories/articles as versioned archives on eMMC, and install a daily timer. The timer also makes an online SQLite backup and private config archive on SSD. Nothing private is uploaded.
6. If no Hermes installation/service is detected, and eMMC has 2 GiB free, run the official headless installer with browser/computer-use extras disabled. Preserve existing installations instead of replacing them.

**Hermes is not declared active simply because installed.** Model-provider authorization and desired channel setup must already exist or be completed securely on STB. See the generated private `hermes-next-step.txt`; never paste API keys, `.env`, private install logs or container-inspect backups into chat. If an existing custom Hermes service is detected, the script leaves its data and identity unchanged pending inspection.

The running OS stays on USB; Docker images stay on SSD. Only n8n application data, new Hermes home, and website source snapshots use eMMC. This is intentional: the complete installed system already uses more space than the 7.3 GiB eMMC. It is not a migration to boot Armbian without USB/SSD.

## Safety and rollback

- Internal partition must have enough free space for data plus headroom. On ambiguity, stop with data retained.
- Keep the verified raw eMMC images on SSD. They are not automatically restored.
- If copy or initial health verification fails, the tool unmounts its new bind and starts the original container data again. A nonempty unbound destination on a later retry requires review; it is not deleted.
- After a successful migration, first stop n8n before unmounting its bind. Disable the recorded bind mount and remove only `docker.service.d/mrkarir-storage.conf`, then reload systemd before using the retained SSD data. The SSD copy reflects the migration time, so restore the newest consistent backup if later changes matter.
- Do not run this concurrently with an eMMC migration/restore from another session. Do not remove USB or SSD during operation.
- No remote editor, SSH port, n8n public setup screen, credentials or Docker socket is exposed.

## Verification and limits

Compile and pure-file migration/SQLite/archive tests are run in the development environment. Real eMMC writes, ARM package installation, model inference, and reboot validation require the actual STB; they cannot be inferred from a Cloudflare Tunnel health indicator. The reported startup delay was normal: n8n answered `{"status":"ok"}` after startup, and Docker/cloudflared were already enabled at boot.

Official references:
- https://docs.docker.com/engine/containers/start-containers-automatically/
- https://hermesagent.com/docs/getting-started/installation
- https://hermesagent.com/docs/user-guide/messaging
- https://www.freedesktop.org/software/systemd/man/latest/systemd.unit.html
