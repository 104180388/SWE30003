from models.driver import Driver
from models.customer import Customer
from models.driver import GpsLocation
import json

class AuthRepository:
    def find_by_username(self, username):
        with open("./data/users.json", 'r') as f:
            customers = json.load(f)
            for customer in customers:
                if customer["username"] == username:
                    return Customer(customer["id"], customer["username"], customer["password"], customer["balance"])
            # close file
            f.close()
            
        with open("./data/drivers.json", 'r') as f:
            drivers = json.load(f)
            for driver in drivers:
                if driver["username"] == username:
                    return Driver(
                        driver["id"], 
                        driver["username"], 
                        driver["password"], 
                        driver["balance"], 
                        driver["status"],
                        GpsLocation(driver["location"]["lat"], driver["location"]["lon"]),
                        driver["license_plate"]
                    )
            # close file
            f.close()
        
        return None
    
    def find_by_username_and_role(self, username, role):
        if role == "customer":
            with open("./data/users.json", 'r') as f:
                customers = json.load(f)
                for customer in customers:
                    if customer["username"] == username:
                        return Customer(
                            customer["id"], 
                            customer["username"], 
                            customer["password"], 
                            customer["balance"]
                        )
                f.close()
                
        elif role == "driver":
            with open("./data/drivers.json", 'r') as f:
                drivers = json.load(f)
                for driver in drivers:
                    if driver["username"] == username:
                        return Driver(
                            driver["id"], 
                            driver["username"], 
                            driver["password"], 
                            driver["balance"], 
                            driver["status"],
                            GpsLocation(driver["location"]["lat"], driver["location"]["lon"]),
                            driver["license_plate"]
                        )
                f.close()
                
    def create_customer(self, username, password, balance):
        with open("./data/users.json", 'r') as f:
            users = json.load(f)
            
            new_user = Customer(
                len(users) + 1, 
                username, 
                password, 
                balance
            )
            users.append(new_user.to_db())
            with open("./data/users.json", 'w') as f:
                json.dump(users, f)
            return new_user
        
    def create_driver(self, username, password, balance, location, license_plate):
        with open("./data/drivers.json", 'r') as f:
            drivers = json.load(f)
            
            new_driver = Driver(
                len(drivers) + 1, 
                username, 
                password, 
                balance, 
                location = GpsLocation(location['lat'], location['lon']),
            )
            drivers.append(new_driver.to_db())
            with open("./data/drivers.json", 'w') as f:
                json.dump(drivers, f)
            return new_driver