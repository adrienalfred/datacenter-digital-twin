#!/usr/bin/env python3
"""
Datacenter Digital Twin — Sensor Simulator
Simulates real-time metrics of a server room
"""

import time
import random
import math
from http.server import HTTPServer, BaseHTTPRequestHandler

# Simulation state
class DatacenterState:
    def __init__(self):
        self.time_offset = 0
        
    def get_metrics(self):
        t = self.time_offset
        self.time_offset += 1
        
        # Temperature baies serveurs (°C) — normal 18-27°C
        temp_bay1 = 22 + 3 * math.sin(t / 30) + random.uniform(-0.5, 0.5)
        temp_bay2 = 24 + 2 * math.sin(t / 25) + random.uniform(-0.5, 0.5)
        temp_bay3 = 21 + 4 * math.sin(t / 35) + random.uniform(-0.5, 0.5)
        
        # Humidité salle (%) — normal 40-60%
        humidity = 50 + 8 * math.sin(t / 50) + random.uniform(-1, 1)
        
        # Consommation électrique (kW)
        power_consumption = 15 + 5 * math.sin(t / 20) + random.uniform(-0.5, 0.5)
        
        # UPS niveau batterie (%) — décharge lente simulée
        ups_battery = max(20, 95 - (t * 0.1) % 75)
        
        # Climatisation — débit (%)
        cooling_flow = 60 + 15 * math.sin(t / 40) + random.uniform(-2, 2)
        
        # Statut climatisation (1=OK, 0=FAULT)
        cooling_status = 1 if cooling_flow > 30 else 0
        
        return {
            'temp_bay1': round(temp_bay1, 2),
            'temp_bay2': round(temp_bay2, 2),
            'temp_bay3': round(temp_bay3, 2),
            'humidity': round(humidity, 2),
            'power_consumption': round(power_consumption, 2),
            'ups_battery': round(ups_battery, 2),
            'cooling_flow': round(cooling_flow, 2),
            'cooling_status': cooling_status
        }

state = DatacenterState()

class MetricsHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/metrics':
            metrics = state.get_metrics()
            
            output = f"""# HELP datacenter_temperature_celsius Server bay temperature
# TYPE datacenter_temperature_celsius gauge
datacenter_temperature_celsius{{bay="bay1"}} {metrics['temp_bay1']}
datacenter_temperature_celsius{{bay="bay2"}} {metrics['temp_bay2']}
datacenter_temperature_celsius{{bay="bay3"}} {metrics['temp_bay3']}

# HELP datacenter_humidity_percent Room humidity
# TYPE datacenter_humidity_percent gauge
datacenter_humidity_percent {metrics['humidity']}

# HELP datacenter_power_kw Power consumption
# TYPE datacenter_power_kw gauge
datacenter_power_kw {metrics['power_consumption']}

# HELP datacenter_ups_battery_percent UPS battery level
# TYPE datacenter_ups_battery_percent gauge
datacenter_ups_battery_percent {metrics['ups_battery']}

# HELP datacenter_cooling_flow_percent Cooling system airflow
# TYPE datacenter_cooling_flow_percent gauge
datacenter_cooling_flow_percent {metrics['cooling_flow']}

# HELP datacenter_cooling_status Cooling system status
# TYPE datacenter_cooling_status gauge
datacenter_cooling_status {metrics['cooling_status']}
"""
            self.send_response(200)
            self.send_header('Content-Type', 'text/plain')
            self.end_headers()
            self.wfile.write(output.encode())
        else:
            self.send_response(404)
            self.end_headers()
    
    def log_message(self, format, *args):
        pass  # Silence logs

if __name__ == '__main__':
    server = HTTPServer(('0.0.0.0', 8000), MetricsHandler)
    print("Datacenter Twin Simulator running on port 8000...")
    print("Metrics available at http://localhost:8000/metrics")
    server.serve_forever()
