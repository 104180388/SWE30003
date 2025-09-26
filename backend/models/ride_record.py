from models.location import GpsLocation

class RideRecord:
    def __init__(self, id, customer_id, pickup_location, dropoff_location, status, \
            price, distance, request_time, driver_id=None, accept_time=None, \
            pickup_time=None, dropoff_time=None, cancel_time=None, cancel_reason=None):
        
        self.id = id
        self.customer_id = customer_id
        self.driver_id = driver_id
        self.pickup_location = pickup_location
        self.dropoff_location = dropoff_location
        self.status = status
        self.price = price
        self.distance = distance
        self.request_time = request_time
        self.accept_time = accept_time
        self.pickup_time = pickup_time
        self.dropoff_time = dropoff_time
        self.cancel_time = cancel_time
        self.cancel_reason = cancel_reason
    
    def to_db(self):
        output = {
            "id": self.id,
            "customer_id": self.customer_id,
            "driver_id": self.driver_id,
            "pickup_location": {
                "lat": self.pickup_location.lat,
                "lon": self.pickup_location.lon,
                "address": self.pickup_location.address
            },
            "dropoff_location": {
                "lat": self.dropoff_location.lat,
                "lon": self.dropoff_location.lon,
                "address": self.dropoff_location.address
            },
            "status": self.status,
            "price": self.price,
            "distance": self.distance,
            "request_time": self.request_time,
            "accept_time": self.accept_time,
            "pickup_time": self.pickup_time,
            "dropoff_time": self.dropoff_time,
            "cancel_time": self.cancel_time,
            "cancel_reason": self.cancel_reason
        }
        
        return output
    
    def to_dict(self):
        output = {
            "id": self.id,
            "customer_id": self.customer_id,
            "pickup_location": {
                "lat": self.pickup_location.lat,
                "lon": self.pickup_location.lon,
                "address": self.pickup_location.address
            },
            "dropoff_location": {
                "lat": self.dropoff_location.lat,
                "lon": self.dropoff_location.lon,
                "address": self.dropoff_location.address
            },
            "status": self.status,
            "price": self.price,
            "distance": self.distance,
            "request_time": self.request_time,
        }
        
        if self.driver_id:
            output["accept_time"] = self.accept_time
            output["driver_id"] = self.driver_id
        
        if self.pickup_time:
            output["pickup_time"] = self.pickup_time
            
        if self.dropoff_time:
            output["dropoff_time"] = self.dropoff_time
            
        if self.cancel_time:
            output["cancel_time"] = self.cancel_time
            output["cancel_reason"] = self.cancel_reason
            
        return output