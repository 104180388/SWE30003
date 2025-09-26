from models.driver import Driver
from models.customer import Customer
from models.driver import GpsLocation
from models.balance_record import BalanceRecord
from models.ride_record import RideRecord
import json

class UserRepository:
    def find_customer(self, id):
        with open("./data/users.json", 'r') as f:
            customers = json.load(f)
            for customer in customers:
                if customer["id"] == id:
                    return Customer(
                        customer["id"], 
                        customer["username"], 
                        customer["password"], 
                        customer["balance"],
                        customer["status"]
                    )
        return None
    
    def find_driver(self, id):
        with open("./data/drivers.json", 'r') as f:
            drivers = json.load(f)
            for driver in drivers:
                if driver["id"] == id:
                    return Driver(
                        driver["id"], 
                        driver["username"], 
                        driver["password"], 
                        driver["balance"], 
                        driver["status"],
                        GpsLocation(driver["location"]["lat"], driver["location"]["lon"]),
                        driver["license_plate"]
                    )
        return None
    
    def update_balance(self, user_obj):
        if user_obj.role == "customer":
            with open("./data/users.json", 'r') as f:
                users = json.load(f)
                for i in range(len(users)):
                    if users[i]["id"] == user_obj.id:
                        users[i] = user_obj.to_db()
                        with open("./data/users.json", 'w') as f:
                            json.dump(users, f)
                        return user_obj  

        elif user_obj.role == "driver":
            with open("./data/drivers.json", 'r') as f:
                drivers = json.load(f)
                for i in range(len(drivers)):
                    if drivers[i]["id"] == user_obj.id:
                        drivers[i] = user_obj.to_db()
                        with open("./data/drivers.json", 'w') as f:
                            json.dump(drivers, f)
                        return user_obj
        return None
    
    def create_balance_record(self, balance_record_dict):
        try:
            with open("./data/balance.json", 'r') as f:
                balance_records = json.load(f)
        except:
            balance_records = []
            
        id = len(balance_records) + 1
        
        balance_record = BalanceRecord (
            id,
            balance_record_dict["username"],
            balance_record_dict["amount"],
            balance_record_dict["action"],
            balance_record_dict["date"]
        )
        
        balance_records.append(balance_record.__dict__)
        
        with open("./data/balance.json", 'w') as f:
            json.dump(balance_records, f)
            f.close()
            
        return balance_record.__dict__
    
    def find_balance_records(self, user):
        with open("./data/balance.json", 'r') as f:
            balance_records = json.load(f)
            user_balance_records = []
            for record in balance_records:
                if record["username"] == user.username:
                    balance_record = BalanceRecord(**record)
                    user_balance_records.append(balance_record.__dict__)
            return user_balance_records
        return None
    
    def find_ride_records(self, user):
        with open("./data/rides.json", 'r') as f:
            rides = json.load(f)
            user_rides = []
            
            paid_status = ["accepted", "in_progress", "completed"]
            
            for ride in rides:
                if user.role == "customer" and ride["customer_id"] == user.id and ride["status"] in paid_status:
                    ride_record = RideRecord(**ride)
                    user_rides.append(ride_record.__dict__)
                elif user.role == "driver" and ride["driver_id"] == user.id and ride["status"] in paid_status:
                    ride_record = RideRecord(**ride)
                    user_rides.append(ride_record.__dict__)
            return user_rides
        return None
    
    def get_all_ride_records(self):
        with open("./data/rides.json", 'r') as f:
            rides = json.load(f)
            return rides
        return None
    
    def get_all_balance_records(self):
        with open("./data/balance.json", 'r') as f:
            balance_records = json.load(f)
            return balance_records
        return None