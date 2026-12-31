# Optional accounts for a local PostgreSQL galaxy

See [local Win64 QUIC](QUIC.md) for the separate encrypted transport opt-in and automatic certificate renewal.

The normal `docker/postgresql.sh install` starts only PostgreSQL and SWG. No accounts checkout, identity provider, account keys or new login settings are required. Keep using the wrapper for subsequent commands. It selects the deployment from a private file and preserves the project name, game database and chat volume.

## Enable on one Docker host

1. Place matching swg-main and swg-accounts checkouts side by side. Use Docker Compose with include and !override support. Use the pinned src submodule on this branch. Back up existing data and cleanly stop the galaxy before switching. Keep the same Compose project name.
2. From swg-main run `docker/postgresql.sh accounts-init`. It generates missing game settings and a private `docker/.env.postgresql.accounts` with separate random credentials. It refuses to overwrite existing account settings. This step alone leaves the game standalone.
3. Review the private files. Choose SWG_PUBLIC_IP and the same SWG_CLUSTER as the game database. Set SWG_ACCOUNT_GALAXY to a stable lowercase account namespace, SWG_STATION_SCHEME to the recorded gcc32 or gcc64 scheme and IDENTITY_ADMIN to the owner’s chosen bootstrap administrator. Choose unused loopback ports before the first realm import.
4. Set `SWG_ACCOUNTS_ENABLED=true` in `docker/.env.postgresql`. Run `docker/postgresql.sh config --services` to check the selection. Avoid sharing unfiltered config output because it contains secrets.
5. For a new game run `docker/postgresql.sh install`. For an existing initialized world run `docker/postgresql.sh update`. Check `docker/postgresql.sh ps -a`. The account migration job should exit successfully. The offline game importer is called game-migrate in this mode. Avoid running the importer against an initialized galaxy.
6. Check the account API at http://127.0.0.1:5187/health/ready, Angular console at http://127.0.0.1:5188 and Keycloak at http://127.0.0.1:8180. Use IDENTITY_ADMIN_PASSWORD only to bootstrap the operator. Create a permanent administrator before retiring bootstrap access. The local player portal is http://127.0.0.1:5187/player. Changing the realm file after import does not update the stored realm.

## Login behavior

This local deployment supplies the native [AccountService] section over an internal Docker network. It keeps legacy game transport and any configured external authentication. An enabled galaxy needs matching accounts. Import existing mappings before admitting players. The inventory volume starts empty. The stack never copies a workstation discovery snapshot or automatically registers existing players.

For a disposable development galaxy only, explicitly set ALLOW_PASSTHROUGH_PROVISIONING=true to permit unverified logins. With the default false, ordinary passwordless provisioning is refused. Keycloak provides portal sign-in. Its development realm has registration off. This deployment does not enable the separate Win64 QUIC test or force browser authentication on legacy clients. The account API must be reachable for managed game startup.

The API, audit service and Keycloak each use their own PostgreSQL container and volume. Only loopback ports expose management and identity services. The local Keycloak development server and internal HTTP are for one trusted Docker host. Use a production TLS provider and separately planned migration before public deployment. No remote galaxy or existing accounts stack is adopted.

## Return to standalone

Stop the managed project while the switch is still true with `docker/postgresql.sh down`. Never add -v when retaining data. Set SWG_ACCOUNTS_ENABLED=false, then run `docker/postgresql.sh up -d`. Keep both private files and all database volumes. Standalone login bypasses account-service enforcement, so review access policy first. Re-enabling restores the same account volumes if the project name is unchanged.
