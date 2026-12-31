# Local Win64 QUIC deployment

Use the matching swg-main, src and swg-accounts feature revisions. This development profile supports one operator-verified linked Station ID, a browser and Win64 client on the Docker host, and x86-64 Linux containers. It does not publish the player listeners to the LAN. The remote development gateway is a separate test.

| SWG_ACCOUNTS_ENABLED | SWG_QUIC_ENABLED | Result |
|---|---|---|
| false | false | PostgreSQL and SWG with the existing login path |
| true | false | Managed accounts with legacy game transport |
| false | true | Configuration error before startup |
| true | true | Local secure listeners and automatic certificate management |

## Switch an initialized account deployment

1. Complete [account setup](ACCOUNTS.md) and link the test account after operator verification. Confirm the correct galaxy identifier and the permanent Station ID. Stop the existing project with `docker/postgresql.sh down` before switching modes. Retain the volumes.
2. With SWG_ACCOUNTS_ENABLED=true in docker/.env.postgresql run `docker/postgresql.sh quic-init`. Set SWG_QUIC_STATION in the private docker/.env.postgresql.quic file. The command generates two independent uppercase hexadecimal listener keys and refuses to replace existing credentials.
3. Set SWG_QUIC_ENABLED=true in docker/.env.postgresql. Check `docker/postgresql.sh config --services` for certificates. Run `docker/postgresql.sh update` to rebuild and start the existing world. The build verifies the pinned MsQuic dependencies. No legacy player ports are published in this mode. Use the wrapper for all operations.
4. After the issuer is healthy, run `docker/postgresql.sh quic-ca > quic-ca.crt` outside the repository using the absolute wrapper path. Place this **public** game CA beside the secure Win64 executable. Never distribute either CA key, the server certificates directory, or the private environment files. No OS trust-store installation is needed.
5. Publish the matching swg-accounts tests/Swg.LoginProbe helper into the client's account-login directory. In the client process set SWG_QUIC_API_PORT to the configured API_PORT (default 5187) and clear SWG_QUIC_IPV4. The helper uses the local portal on 127.0.0.1. The two game listeners use localhost UDP 44453 and 44463. Keep both ports free. The profile disables unverified provisioning and the SSH test ticket endpoint.

## Certificate lifecycle

The network-isolated certificates service stores separate game and API signing keys in the authorities volume. Only the issuer can mount those keys. The game and API get their own read-only leaf volumes. The API HTTPS listener is internal to Compose. The operator console and local OIDC browser flow remain development services on loopback.

The issuer checks at startup and daily, issuing 90-day leaves within 30 days of expiry. It publishes the new key pair before changing the active revision. Native listeners swap their MsQuic configuration for new connections. Kestrel watches its endpoint manifest. Routine renewal does not require a galaxy restart or redistributing client trust.

Use `docker/postgresql.sh quic-renew` to force both leaf rotations. Inspect `docker/postgresql.sh logs certificates` and the game logs for successful reloads. Protect backups of all three TLS volumes. Plan explicit trust rollover and redistribute the public game CA before the five-year authority expires. Renewal refuses to sign when the remaining CA lifetime is too short. Destroying the authorities volume requires restoring the original keys or provisioning fresh trust.

To leave QUIC mode stop the project with the current settings, set SWG_QUIC_ENABLED=false and start the account deployment again. To go standalone also set SWG_ACCOUNTS_ENABLED=false. Disabling security changes which clients can enter the galaxy.
