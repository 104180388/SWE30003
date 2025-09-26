from models.user import User
from models.location import GpsLocation

class Driver(User):
    def __init__(self, id, username, password, balance=0, status="available", location=None, license_plate="29C1-12345"):
        super().__init__(id, username, password, balance)
        self.role = "driver"
        self.status = status
        self.location = location
        self.license_plate = license_plate
        
    def to_db(self):
        output = {
            "id": self.id,
            "username": self.username,
            "password" : self.password,
            "balance": self.balance,
            "status": self.status,
            "location": {
                "lat": self.location.lat,
                "lon": self.location.lon
            },
            "license_plate": self.license_plate
        }
        
        if self.location.address:
            output["location"]["address"] = self.location.address
            
        return output

    def to_dict(self):
        output = {
            "id": self.id,
            "username": self.username,
            "role": self.role,
            "balance": self.balance,
            "status": self.status,
            "gps": {
                "lat": self.location.lat,
                "lon": self.location.lon
            },
            "license_plate": self.license_plate
        }
        
        if self.location.address:
            output["gps"]["address"] = self.location.address
            
        return output