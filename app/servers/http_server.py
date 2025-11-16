#!/usr/bin/env python3
"""
HTTP Server for Chat Application
Handles static files, routing, form processing, and error pages
"""

import os
import socket
import threading
import urllib.parse
from datetime import datetime
from http.server import BaseHTTPRequestHandler
from pathlib import Path

class ChatHTTPRequestHandler(BaseHTTPRequestHandler):
    """Custom HTTP request handler for chat application"""
    
    _static_dir = Path(__file__).parent.parent / "client"
    if not _static_dir.exists():
        _static_dir = Path(__file__).parent / "client"
    STATIC_DIR = _static_dir
    
    _socket_connection = None
    _socket_lock = threading.Lock()
    
    def do_GET(self):
        """Handle GET requests"""
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path
        
        if path == "/" or path == "/index.html":
            self.serve_file("index.html")
        elif path == "/message.html":
            self.serve_file("message.html")
        elif path == "/style.css":
            self.serve_file("style.css", content_type="text/css")
        elif path == "/logo.png":
            self.serve_file("logo.png", content_type="image/png")
        elif path == "/error.html":
            self.serve_file("error.html")
        else:
            self.send_error(404)
    
    def do_POST(self):
        """Handle POST requests"""
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path
        
        if path == "/message":
            self.handle_message_form()
        else:
            self.send_error(404)
    
    def handle_message_form(self):
        """Process message form submission"""
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length)
            form_data = urllib.parse.parse_qs(post_data.decode('utf-8'))
            
            username = form_data.get('username', [''])[0]
            message = form_data.get('message', [''])[0]
            
            if not username or not message:
                self.send_error(400, "Username and message are required")
                return
            
            message_data = {
                "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f"),
                "username": username,
                "message": message
            }
            
            try:
                self.send_to_socket_server(message_data)
                self.send_response(302)
                self.send_header('Location', '/')
                self.end_headers()
            except Exception as e:
                print(f"Error sending to socket server: {e}")
                self.send_error(500, f"Error sending message: {str(e)}")
        
        except Exception as e:
            print(f"Error processing form: {e}")
            self.send_error(500, f"Error processing request: {str(e)}")
    
    @classmethod
    def initialize_socket_connection(cls):
        """Initialize socket connection to socket-server at startup"""
        socket_host = os.getenv('SOCKET_HOST', 'localhost')
        socket_port = int(os.getenv('SOCKET_PORT', '5001'))
        
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
            sock.connect((socket_host, socket_port))
            cls._socket_connection = sock
            print(f"Connected to socket-server at {socket_host}:{socket_port}")
            return True
        except (socket.error, OSError) as e:
            print(f"Warning: Could not connect to socket-server at {socket_host}:{socket_port}: {e}")
            print("Connection will be established on first message send")
            return False
    
    @classmethod
    def get_socket_connection(cls):
        """Get or create persistent socket connection to socket-server"""        
        with cls._socket_lock:
            if cls._socket_connection is not None:
                try:
                    cls._socket_connection.settimeout(0.1)
                    cls._socket_connection.getpeername()
                    cls._socket_connection.settimeout(None)
                    return cls._socket_connection
                except (socket.error, OSError):
                    try:
                        cls._socket_connection.close()
                    except:
                        pass
                    cls._socket_connection = None
            
            socket_host = os.getenv('SOCKET_HOST', 'localhost')
            socket_port = int(os.getenv('SOCKET_PORT', '5001'))
            
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
            sock.connect((socket_host, socket_port))
            cls._socket_connection = sock
            
            print(f"Connected to socket-server at {socket_host}:{socket_port}")
            return cls._socket_connection
    
    def send_to_socket_server(self, message_data):
        """Send message to TCP socket server using persistent connection (thread-safe)"""
        import json

        json_data = json.dumps(message_data) + '\n'
        encoded = json_data.encode('utf-8')

        try:
            sock = self.get_socket_connection() 
            sock.sendall(encoded)

        except (socket.error, OSError) as e:
            print(f"Socket connection error: {e}")
            with self._socket_lock:
                if self._socket_connection is not None:
                    try:
                        self._socket_connection.close()
                    except:
                        pass
                    self._socket_connection = None
            
            try:
                sock = self.get_socket_connection()
                sock.sendall(encoded)
            except Exception as retry_error:
                raise Exception(f"Failed to send message after reconnect: {retry_error}")

    
    def serve_file(self, filename, content_type="text/html"):
        """Serve static file"""
        file_path = self.STATIC_DIR / filename
        
        if not file_path.exists() or not file_path.is_file():
            self.send_error(404)
            return
        
        try:
            with open(file_path, 'rb') as f:
                content = f.read()
            
            self.send_response(200)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', str(len(content)))
            self.end_headers()
            self.wfile.write(content)
        except Exception as e:
            print(f"Error serving file {filename}: {e}")
            self.send_error(500)
    
    def send_error(self, code, message=None):
        """Send error response"""        
        if code == 404:
            error_file = self.STATIC_DIR / "error.html"
            if error_file.exists():
                try:
                    with open(error_file, 'rb') as f:
                        content = f.read()
                    self.send_response(404)
                    self.send_header('Content-Type', 'text/html')
                    self.send_header('Content-Length', str(len(content)))
                    self.end_headers()
                    self.wfile.write(content)
                    return
                except Exception:
                    pass
        
        error_message = message or self.responses.get(code, ('Unknown Error',))[0]
        error_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Error {code}</title>
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.2.2/dist/css/bootstrap.min.css" rel="stylesheet">
        </head>
        <body>
            <div class="container mt-5">
                <h1>Error {code}</h1>
                <p>{error_message}</p>
                <a href="/">Go to Home</a>
            </div>
        </body>
        </html>
        """.encode('utf-8')
        
        self.send_response(code)
        self.send_header('Content-Type', 'text/html')
        self.send_header('Content-Length', str(len(error_content)))
        self.end_headers()
        self.wfile.write(error_content)
    
    def log_message(self, format, *args):
        """Override to customize logging"""
        print(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - {format % args}")

