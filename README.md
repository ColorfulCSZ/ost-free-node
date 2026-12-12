# ost-free-node

Proof-of-life service for a free container: `GET /` returns the node name, hostname, uptime and outbound address;
every 5 minutes it calls `WEBHOOK_URL` once with `X-Node` / `X-Exit-IP` headers.

Set `NODE_NAME` and `WEBHOOK_URL` in the platform's environment variables; the service listens on `PORT` (default 8080).
