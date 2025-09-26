from models.location import GpsLocation

class DriverService:
    def __init__(self, driver_repository, user_repository):
        self.driver_repository = driver_repository
        self.user_repository = user_repository

    def get_driver_info(self, driver_id):
        driver_id = int(driver_id)
        
        driver = self.user_repository.find_driver(driver_id)
       
        output = driver.to_dict()
       
        return output
    
    def update_driver_status(self, driver_id, status):
        driver = int(driver_id)
        driver = self.user_repository.find_driver(driver_id)
        
        if not driver:
            return None
        
        driver.status = status
        self.driver_repository.update_driver(driver)
        
        output = driver.to_dict()
    
        return output
    
    def update_driver_location(self, driver_id, lat, lon):
        driver = self.user_repository.find_driver(driver_id)
        
        if not driver:
            return None
        
        driver.location = GpsLocation(lat, lon)
        
        self.driver_repository.update_driver(driver)
        
        output = driver.to_dict()
        
        return output