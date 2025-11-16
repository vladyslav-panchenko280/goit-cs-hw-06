# Chat Application

Web chat application with client-server-database architecture.

## Technologies

- Frontend: HTML, CSS, JavaScript
- Backend: Python, Poetry, TCP Socket
- Database: MongoDB
- Infrastructure: Docker, Docker Compose, Nginx

## Architecture

1. HTTP Server (port 3000) - handles HTTP requests and static files
2. Socket Server (port 5001) - receives messages via TCP and saves to MongoDB
3. MongoDB (port 27017) - database for storing messages
4. Nginx (port 80) - reverse proxy

## Project Structure

```
.
├── app/                    # Backend application
│   ├── main.py            # Main file - launches both servers in separate processes
│   ├── servers/           # Servers
│   │   ├── http_server.py
│   │   └── socket_server.py
│   ├── client/           # Frontend static files
│   └── Dockerfile
├── nginx/                 # Nginx configuration
│   └── nginx.conf
└── docker-compose.yaml    # Docker Compose configuration
```

## Quick Start

### Running with Docker

```bash
# Build and start all services
docker-compose up --build

# Stop
docker-compose down
```

### Application Access

- Via Nginx: http://localhost
- Direct HTTP server access: http://localhost:3000
- Socket server: localhost:5001 (TCP)

## Services

| Service | Port | Description |
|---------|------|-------------|
| chat-app | 3000, 5001 | HTTP and Socket servers in one container |
| mongodb | 27017 | MongoDB database |
| nginx | 80 | Reverse proxy |

## Message Format

```json
{
  "date": "2022-10-29 20:20:58.020261",
  "username": "username",
  "message": "Message text"
}
```

The `date` field is used as a unique key in MongoDB.

## Features

- HTTP server handles static resources
- Form processing for sending messages
- Error pages (404, 500)
- TCP Socket server for message handling
- MongoDB storage using date as key
- Docker containerization
- Nginx reverse proxy
- Launching both servers in separate processes from one file

## Development

For more details on development, see [app/README.md](app/README.md)
