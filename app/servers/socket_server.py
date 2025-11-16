#!/usr/bin/env python3
"""
TCP Socket Server for Chat Application
Receives messages and saves them to MongoDB
"""

import json
import os
import socket
import threading
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure


class ChatSocketServer:
    """TCP Socket Server for handling chat messages"""
    
    def __init__(self, host='0.0.0.0', port=5001):
        self.host = host
        self.port = port
        self.socket = None
        self.db_client = None
        self.db = None
        self.collection = None
        self.connect_to_mongodb()
    
    def connect_to_mongodb(self):
        """Connect to MongoDB"""
        try:
            mongo_host = os.getenv('MONGO_HOST', 'localhost')
            mongo_port = int(os.getenv('MONGO_PORT', '27017'))
            mongo_db = os.getenv('MONGO_DB', 'chat_db')
            mongo_collection = os.getenv('MONGO_COLLECTION', 'messages')
            
            self.db_client = MongoClient(
                host=mongo_host,
                port=mongo_port,
                serverSelectionTimeoutMS=5000
            )
            
            self.db_client.admin.command('ping')
            
            self.db = self.db_client[mongo_db]
            self.collection = self.db[mongo_collection]
            
            print(f"Connected to MongoDB at {mongo_host}:{mongo_port}")
            print(f"Using database: {mongo_db}, collection: {mongo_collection}")
        
        except ConnectionFailure as e:
            print(f"Failed to connect to MongoDB: {e}")
            raise
    
    def save_message(self, message_data):
        """Save message to MongoDB using date as key"""
        try:
            date_key = message_data.get('date')
            
            document = {
                'date': message_data.get('date'),
                'username': message_data.get('username'),
                'message': message_data.get('message')
            }
            
            self.collection.insert_one(document)
            
            print(f"Message saved at {date_key} from {message_data.get('username')}")
            return True
        
        except Exception as e:
            print(f"Error saving message to MongoDB: {e}")
            return False
    
    def handle_client(self, client_socket, address):
        """Handle client connection"""
        print(f"Client connected: {address}")
        
        try:
            buffer = ""
            while True:
                data = client_socket.recv(1024)
                if not data:
                    break
                
                buffer += data.decode('utf-8')
                
                while '\n' in buffer:
                    line, buffer = buffer.split('\n', 1)
                    if line.strip():
                        try:
                            message_data = json.loads(line)
                            self.save_message(message_data)
                        except json.JSONDecodeError as e:
                            print(f"Invalid JSON received: {e}")
        
        except Exception as e:
            print(f"Error handling client {address}: {e}")
        finally:
            client_socket.close()
            print(f"Client disconnected: {address}")
    
    def start(self):
        """Start the socket server"""
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.socket.bind((self.host, self.port))
        self.socket.listen(5)
        
        print(f"Socket server listening on {self.host}:{self.port}")
        
        try:
            while True:
                client_socket, address = self.socket.accept()
                client_thread = threading.Thread(
                    target=self.handle_client,
                    args=(client_socket, address)
                )
                client_thread.daemon = True
                client_thread.start()
        
        except KeyboardInterrupt:
            print("\nShutting down socket server...")
        finally:
            if self.socket:
                self.socket.close()
            if self.db_client:
                self.db_client.close()

