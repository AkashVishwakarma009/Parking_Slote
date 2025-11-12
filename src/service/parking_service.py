"""
Parking Management Service (Daemon Process)
"""

import socket
import json
import logging
import threading
from datetime import datetime
from typing import Dict, Any

from src.common.models import ParkingRequest, ParkingResponse
from src.service.parking_lot import ParkingLot

class ParkingService:
    """Daemon service that listens for parking requests"""
    
    def __init__(self, host='localhost', port=9999):
        self.host = host
        self.port = port
        self.parking_lot = ParkingLot()
        self.running = False
        self.setup_logging()
    
    def setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('parking_service.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def handle_client(self, client_socket, address):
        """Handle individual client connection"""
        try:
            self.logger.info(f"Handling connection from {address}")
            
            data = client_socket.recv(1024).decode('utf-8')
            if not data:
                return
            
            request_data = json.loads(data)
            self.logger.info(f"Received request: {request_data}")
            
            # Parse parking request
            parking_request = ParkingRequest(
                vehicle_id=request_data['vehicle_id'],
                vehicle_type=request_data['vehicle_type'],
                customer_type=request_data['customer_type'],
                entry_time=datetime.fromisoformat(request_data['entry_time']),
                request_id=request_data['request_id']
            )
            
            # Process request
            response = self.parking_lot.process_parking_request(parking_request)
            
            # Send response
            response_dict = {
                'request_id': response.request_id,
                'success': response.success,
                'slot_number': response.slot_number,
                'level': response.level,
                'message': response.message
            }
            
            client_socket.send(json.dumps(response_dict).encode('utf-8'))
            self.logger.info(f"Sent response: {response_dict}")
            
        except json.JSONDecodeError as e:
            self.logger.error(f"Invalid JSON data: {str(e)}")
            error_response = {
                'success': False,
                'message': 'Invalid request format'
            }
            client_socket.send(json.dumps(error_response).encode('utf-8'))
        except Exception as e:
            self.logger.error(f"Error handling client: {str(e)}")
            error_response = {
                'success': False,
                'message': f'Internal server error: {str(e)}'
            }
            client_socket.send(json.dumps(error_response).encode('utf-8'))
        finally:
            client_socket.close()
    
    def start_service(self):
        """Start the parking service daemon"""
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        
        try:
            server_socket.bind((self.host, self.port))
            server_socket.listen(5)
            self.running = True
            
            self.logger.info(f"Parking Service started on {self.host}:{self.port}")
            self.logger.info("Service is listening for parking requests...")
            
            while self.running:
                try:
                    client_socket, address = server_socket.accept()
                    client_thread = threading.Thread(
                        target=self.handle_client,
                        args=(client_socket, address)
                    )
                    client_thread.daemon = True
                    client_thread.start()
                    
                except Exception as e:
                    self.logger.error(f"Error accepting connection: {str(e)}")
        
        except Exception as e:
            self.logger.error(f"Failed to start service: {str(e)}")
        finally:
            server_socket.close()
            self.logger.info("Parking Service stopped")
    
    def stop_service(self):
        """Stop the parking service"""
        self.running = False
        self.logger.info("Stopping Parking Service...")

if __name__ == "__main__":
    service = ParkingService()
    try:
        service.start_service()
    except KeyboardInterrupt:
        service.stop_service()