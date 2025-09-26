from repositories.auth_repository import AuthRepository
from models.customer import Customer
from models.driver import Driver

class AuthService:
    def __init__(self, auth_repository):
        self.auth_repository = auth_repository

    def authenticate(self, username: str, password: str):
        user = self.auth_repository.find_by_username(username)
        
        if not user or user.password != password:
            return None
        
        output = user.to_dict()
        
        return output
    
    def register(self, username, password, role, balance, location=None, license_plate=None):
        user = self.auth_repository.find_by_username_and_role(username, role)
        
        # user already exists
        if user:
            return None
        
        if role == "customer":
            user = self.auth_repository.create_customer(username, password, balance)
        elif role == "driver":
            user = self.auth_repository.create_driver(username, password, balance, location, license_plate)
        
        output = user.to_dict()
        
        return output