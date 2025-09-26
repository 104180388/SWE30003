import os
import datetime
import requests

class RidesService:
    def __init__(self, rides_repository, payment_service, driver_service, customer_service, user_repository):
        self.rides_repository = rides_repository
        self.payment_service = payment_service
        self.driver_service = driver_service
        self.customer_service = customer_service
        self.user_repository = user_repository 
        self.ORS_API_KEY = os.getenv("ORS_API_KEY")
    
    def cancel_ride(self, ride_id, cancel_reason):
        ride_id = int(ride_id)
        
        ride_record = self.rides_repository.find_ride_record(ride_id)
        
        if not ride_record:
            return None
        
        if ride_record.status != "pending":
            output = {
                "message": "Ride is not in pending state anymore",
                "record": ride_record.to_dict()
            }
            
            return output
        
        ride_record.status = "cancelled"
        ride_record.cancel_time = datetime.datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        ride_record.cancel_reason = cancel_reason
        
        self.rides_repository.update_ride_record(ride_record)
        
        self.customer_service.update_customer_status(ride_record.customer_id, "available")
        
        return ride_record.to_dict()
        
    def get_ride_requests(self):
        ride_requests = self.rides_repository.get_ride_requests()
        
        if not ride_requests:
            return None
        
        output = []
        
        for ride in ride_requests:
            output.append(ride.to_dict())
        
        return output
        
    def get_ride_status(self, ride_id):
        ride_id = int(ride_id)
        
        ride_record = self.rides_repository.find_ride_record(ride_id)
        if not ride_record:
            return None
        
        return ride_record.to_dict()
        
    def request_ride(self, customer_id, source, destination, price, distance):
        # Most of the time will be checked in the frontend, but just in case
        customer_info = self.user_repository.find_customer(customer_id)
        
        if not customer_info:
            return {"message": "Invalid customer_id"}
        elif customer_info.status != "available":
            return {"message": "Customer is in a ride"} 
        
        drivers = self.rides_repository.find_available_drivers()
        
        if not drivers:
            return None

        available_drivers = [] 
        for driver in drivers:
            available_drivers.append({
                "driver_id": driver.id,
                "driver_name": driver.username,
                "driver_location": {
                    "lat": driver.location.lat,
                    "lon": driver.location.lon
                },
                "license_plate": driver.license_plate
            })
            
        ride_record = {
            "id" : None,
            "customer_id": customer_id,
            "driver_id": None,
            "pickup_location": {
                "lat": source['lat'],
                "lon": source['lon'],
                "address": source['address']  
            },
            "dropoff_location": {
                "lat": destination['lat'],
                "lon": destination['lon'],
                "address": destination['address']
            },
            "status": "pending",
            "price": price,
            "distance": distance,
            "request_time": datetime.datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
            "accept_time": None,
            "pickup_time": None,
            "dropoff_time": None,
            "cancel_time": None,
            "cancel_reason": None
        }
        
        ride_record = self.rides_repository.create_ride_record(ride_record)
        
        self.customer_service.update_customer_status(customer_id, "busy")
        
        output = {
            "ride_record": ride_record,
            "available_drivers": available_drivers
        }
        
        return output
    
    def accept_ride(self, ride_id, driver_id):
        ride_id = int(ride_id)
        driver_id = int(driver_id)
        
        # Most of the time will be checked in the frontend, but just in case
        driver_info = self.user_repository.find_driver(driver_id)
        
        if not driver_info:
            return {"message": "Invalid driver_id"}
        elif driver_info.status != "available":
            return {"message": "Driver is in a ride"}
        
        ride_record = self.rides_repository.find_ride_record(ride_id)
        if not ride_record:
            return None
        
        if ride_record.status != "pending":
            err_msg = {
                "message": "Ride is not in pending state anymore",
                "record": ride_record.to_dict()
            }
            
            return err_msg
        
        ride_record.status = "accepted"
        ride_record.driver_id = driver_id
        ride_record.accept_time = datetime.datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        
        # update ride record's status to accepted and some others data
        self.rides_repository.update_ride_record(ride_record)
        
        # update driver's status to busy
        self.driver_service.update_driver_status(driver_id, "busy")
        
        # customer pay the driver
        self.payment_service.pay(ride_record.customer_id, ride_record.driver_id, ride_record.price)
        
        return ride_record.to_dict()
    
    def pickup_customer(self, ride_id):
        ride_id = int(ride_id)
        
        ride_record = self.rides_repository.find_ride_record(ride_id)
        
        if not ride_record:
            return None
        
        if ride_record.status != "accepted":
            err_msg = {
                "message": "Ride is not in accepted state",
                "record": ride_record.to_dict()
            }
            
            return err_msg
        
        ride_record.status = "in_progress"
        ride_record.pickup_time = datetime.datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        
        self.rides_repository.update_ride_record(ride_record)
        
        return ride_record.to_dict()
    
    def complete_ride(self, ride_id):
        ride_id = int(ride_id)
        
        ride_record = self.rides_repository.find_ride_record(ride_id)
        
        if not ride_record:
            return None
        
        if ride_record.status != "in_progress":
            return {
                "message": "Ride is not in in_progress state",
                "record": ride_record.to_dict()
            }
        
        ride_record.status = "completed"
        ride_record.dropoff_time = datetime.datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        
        self.rides_repository.update_ride_record(ride_record)
        
        # update driver's status to available
        self.driver_service.update_driver_status(ride_record.driver_id, "available")
        
        # update customer's status to available
        self.customer_service.update_customer_status(ride_record.customer_id, "available")
        
        return ride_record.to_dict()
    
    def get_route_info(self, source, destination):
        start_lon, start_lat = source.split(",")
        end_lon, end_lat = destination.split(",")
        
        body = {
            "coordinates":[
                [start_lon, start_lat],
                [end_lon, end_lat]
            ],
            "instructions":"false",
            "units":"km"
        }

        headers = {
            'Accept': 'application/json, application/geo+json, application/gpx+xml, img/png; charset=utf-8',
            'Authorization': self.ORS_API_KEY,
            'Content-Type': 'application/json; charset=utf-8'
        }
        
        url = 'https://api.openrouteservice.org/v2/directions/driving-car'
        
        response = requests.post(url, json=body, headers=headers)
            
        if response.status_code != 200:
            return response.status_code, response.reason
        
        response = response.json()
        trip_info = response["routes"][0]["summary"]
        price = round(trip_info["distance"] * 2, 2)
        
        return {
            "distance": trip_info["distance"],
            "ETA": trip_info["duration"],
            "price": price
        }
        
    