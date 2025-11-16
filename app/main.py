#!/usr/bin/env python3
"""
Chat Application - Main Entry Point
Launches HTTP server and Socket server in separate processes
"""

import os
import multiprocessing
from http.server import HTTPServer
from servers import http_server, socket_server
import time



def run_http_server():
    """Run the HTTP server in a separate process"""
    port = int(os.getenv('HTTP_PORT', '3000'))

    http_server.ChatHTTPRequestHandler.initialize_socket_connection()
    
    server_address = ('', port)
    httpd = HTTPServer(server_address, http_server.ChatHTTPRequestHandler)
    print(f"HTTP Server running on port {port}")
    httpd.serve_forever()


def run_socket_server():
    """Run the socket server in a separate process"""
    host = os.getenv('SOCKET_HOST', '0.0.0.0')
    port = int(os.getenv('SOCKET_PORT', '5001'))
    
    server = socket_server.ChatSocketServer(host=host, port=port)
    server.start()


if __name__ == "__main__":    
    socket_process = multiprocessing.Process(target=run_socket_server, name='SocketServer')
    http_process = multiprocessing.Process(target=run_http_server, name='HTTPServer')
    
    socket_process.start()
    print(f"Socket server process started (PID: {socket_process.pid})")
    
    time.sleep(1)
    
    http_process.start()
    print(f"HTTP server process started (PID: {http_process.pid})")
    
    try:
        socket_process.join()
        http_process.join()
    except KeyboardInterrupt:
        print("\nShutting down servers...")
        socket_process.terminate()
        http_process.terminate()
        socket_process.join()
        http_process.join()
        print("Servers stopped")

