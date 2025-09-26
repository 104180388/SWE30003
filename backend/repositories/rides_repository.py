from models.driver import *
from models.ride_record import RideRecord
import json

class RidesRepository:
    def get_ride_requests(self):
        try:
            with open("./data/rides.json", 'r') as f:
                rides = json.load(f)
        except:
            return None
        
        ride_requests = []
        for ride in rides:
            if ride["status"] == "pending":
                ride_record = RideRecord(
                    ride["id"],
                    ride["customer_id"],
                    GpsLocation(ride["pickup_location"]["lat"], ride["pickup_location"]["lon"], ride["pickup_location"]["address"]),
                    GpsLocation(ride["dropoff_location"]["lat"], ride["dropoff_location"]["lon"], ride["dropoff_location"]["address"]),
                    ride["status"],
                    ride["price"],
                    ride["distance"],
                    ride["request_time"],
                    ride["driver_id"],
                    ride["pickup_time"],
                    ride["dropoff_time"],
                    ride["cancel_time"],
                    ride["cancel_reason"]   
                )
                ride_requests.append(ride_record)
                
        return ride_requests
    
    def find_available_drivers(self):
        with open("./data/drivers.json", 'r') as f:
            drivers = json.load(f)
            available_drivers = []
            for driver in drivers:
                if driver["status"] == "available":
                    available_driver = Driver(
                        driver["id"],
                        driver["username"],
                        driver["password"],
                        driver["balance"],
                        driver["status"],
                        GpsLocation(driver["location"]["lat"], driver["location"]["lon"]),
                        driver["license_plate"]
                    )
                    available_drivers.append(available_driver)
            return available_drivers
        return None
    
    def create_ride_record(self, ride_record):
        try:
            with open("./data/rides.json", 'r') as f:
                rides = json.load(f)
        except:
            rides = []
        
        ride_record_obj = RideRecord(
            len(rides) + 1,
            ride_record["customer_id"],
            GpsLocation(ride_record["pickup_location"]["lat"], ride_record["pickup_location"]["lon"], ride_record["pickup_location"]["address"]),
            GpsLocation(ride_record["dropoff_location"]["lat"], ride_record["dropoff_location"]["lon"], ride_record["dropoff_location"]["address"]),
            "pending",
            ride_record["price"],
            ride_record["distance"],
            ride_record["request_time"]
        )
        
        rides.append(ride_record_obj.to_db())
        
        with open("./data/rides.json", 'w') as f:
            json.dump(rides, f)

            f.close()
        
        return ride_record
            
    def find_ride_record(self, ride_id):
        try:
            with open("./data/rides.json", 'r') as f:
                rides = json.load(f)
        except:
            return None
        
        for ride in rides:
            if ride["id"] == ride_id:
                
                pick_up_location = GpsLocation(ride["pickup_location"]["lat"], ride["pickup_location"]["lon"], ride["pickup_location"]["address"])
                drop_off_location = GpsLocation(ride["dropoff_location"]["lat"], ride["dropoff_location"]["lon"], ride["dropoff_location"]["address"])
               
                ride_record = RideRecord(
                    ride["id"],
                    ride["customer_id"],
                    pick_up_location,
                    drop_off_location,
                    ride["status"],
                    ride["price"],
                    ride["distance"],
                    ride["request_time"],
                    ride["driver_id"],
                    ride["accept_time"],
                    ride["pickup_time"],
                    ride["dropoff_time"],
                    ride["cancel_time"],
                    ride["cancel_reason"]
                )
                return ride_record
            
    def update_ride_record(self, ride_record):
        try:
            with open("./data/rides.json", 'r') as f:
                rides = json.load(f)
        except:
            return None
        
        for i in range(len(rides)):
            if rides[i]["id"] == ride_record.id:
                rides[i] = ride_record.to_db()
                break
            
        with open("./data/rides.json", 'w') as f:
            json.dump(rides, f)
            f.close()
    
    
            
              