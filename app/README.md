# Chat Application - Backend

Web chat application with client-server-database architecture.

## Architecture

The application consists of a single `main.py` file that launches two servers in separate processes:

1. HTTP Server (port 3000) - handles HTTP requests and static files
2. Socket Server (port 5001) - receives messages via TCP and saves to MongoDB

## Project Structure

```
app/
├── main.py                 # Main file - launches both servers
├── servers/
│   ├── __init__.py
│   ├── http_server.py     # HTTP server
│   └── socket_server.py   # TCP Socket server
├── client/                # Frontend static files
│   ├── index.html
│   ├── message.html
│   ├── error.html
│   ├── style.css
│   └── logo.png
├── Dockerfile
└── pyproject.toml
```

## Running

### With Docker

```bash
docker-compose up --build
```

### Locally

```bash
poetry install

poetry run python main.py
```

## Environment Variables

- `HTTP_PORT` - HTTP server port (default: 3000)
- `SOCKET_HOST` - Socket server host (default: 0.0.0.0)
- `SOCKET_PORT` - Socket server port (default: 5001)
- `MONGO_HOST` - MongoDB host (default: localhost)
- `MONGO_PORT` - MongoDB port (default: 27017)
- `MONGO_DB` - Database name (default: chat_db)
- `MONGO_COLLECTION` - Collection name (default: messages)

## Ports

- 3000 - HTTP server
- 5001 - Socket server (TCP)
