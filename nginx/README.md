# Nginx Configuration

Nginx configuration for chat application reverse proxy.

## Description

Nginx works as a reverse proxy in front of the HTTP server, accepting requests on port 80 and forwarding them to `chat-app:3000`.

## Configuration

- Port: 80
- Upstream: chat-app:3000
- Proxy headers: Host, X-Real-IP, X-Forwarded-For, X-Forwarded-Proto

## Usage

The configuration is automatically mounted into the Docker container when starting via `docker-compose.yaml`.

## Access

After starting, the application is available via Nginx at:
- http://localhost

