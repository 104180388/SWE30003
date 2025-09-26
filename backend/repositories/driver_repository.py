from models.driver import *
import json

class DriverRepository:
    def update_driver(self, driver_obj):
        with open("./data/drivers.json", 'r') as f:
            drivers = json.load(f)
            for i in range(len(drivers)):
                if drivers[i]["id"] == driver_obj.id:
                    drivers[i] = driver_obj.to_db()
                    break
        
        with open("./data/drivers.json", 'w') as f:
            json.dump(drivers, f)
            f.close()
        return driver_obj
            
    