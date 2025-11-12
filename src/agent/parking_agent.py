"""
Parking Agent - Simulates vehicles requesting parking slots
"""

import socket
import json
import random
import time
import logging
from datetime import datetime
from typing import List, Dict, Any

from src.common.constants import *

class ParkingAgent:
    """Simulates parking requests from vehicles"""
    
    def __init__(self, service_host='localhost', service_port=9999):
        self.service_host = service_host
        self.service_port = service_port
        self.setup_logging()
    
    def setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(__name__)
    
    def send_parking_request(self, vehicle_data: Dict[str, Any]) -> Dict[str, Any]:
        """Send parking request to the service"""
        try:
            client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            client_socket.connect((self.service_host, self.service_port))
            
            # Send request
            request_json = json.dumps(vehicle_data)
            client_socket.send(request_json.encode('utf-8'))
            
            # Receive response
            response_data = client_socket.recv(1024).decode('utf-8')
            response = json.loads(response_data)
            
            client_socket.close()
            return response
            
        except Exception as e:
            self.logger.error(f"Error sending request: {str(e)}")
            return {'success': False, 'message': str(e)}
    
    def generate_vehicle_data(self) -> Dict[str, Any]:
        """Generate random vehicle data for simulation"""
        vehicle_types = [SMALL_VEHICLE, MEDIUM_VEHICLE, LARGE_VEHICLE]
        customer_types = [REGULAR_CUSTOMER, VIP_CUSTOMER]
        
        return {
            'vehicle_id': f"V{random.randint(1000, 9999)}",
            'vehicle_type': random.choice(vehicle_types),
            'customer_type': random.choice(customer_types),
            'entry_time': datetime.now().isoformat(),
            'request_id': f"REQ{random.randint(10000, 99999)}"
        }
    
    def simulate_requests(self, num_requests: int = 10, delay: float = 1.0):
        """Simulate multiple parking requests"""
        self.logger.info(f"Starting simulation of {num_requests} parking requests")
        
        successful_requests = 0
        failed_requests = 0
        
        for i in range(num_requests):
            vehicle_data = self.generate_vehicle_data()
            self.logger.info(f"Sending request {i+1}: {vehicle_data}")
            
            response = self.send_parking_request(vehicle_data)
            
            if response.get('success'):
                successful_requests += 1
                self.logger.info(f"Request successful - Slot: {response.get('slot_number')}")
            else:
                failed_requests += 1
                self.logger.warning(f"Request failed - Reason: {response.get('message')}")
            
            time.sleep(delay)
        
        self.logger.info(f"Simulation completed: {successful_requests} successful, {failed_requests} failed")

def main():
    """Main function to run the parking agent"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Parking Agent Simulator')
    parser.add_argument('--requests', type=int, default=5, help='Number of requests to simulate')
    parser.add_argument('--delay', type=float, default=2.0, help='Delay between requests in seconds')
    parser.add_argument('--host', default='localhost', help='Service host address')
    parser.add_argument('--port', type=int, default=9999, help='Service port')
    
    args = parser.parse_args()
    
    agent = ParkingAgent(service_host=args.host, service_port=args.port)
    agent.simulate_requests(num_requests=args.requests, delay=args.delay)

if __name__ == "__main__":
    main()