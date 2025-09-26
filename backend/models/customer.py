from models.user import User

class Customer(User):
    def __init__(self, id, username, password, balance=0, status="available"):
        super().__init__(id, username, password, balance)
        self.role = "customer"
        self.status = status
        
    def to_db(self):
        output = {
            "id": self.id,
            "username": self.username,
            "password": self.password,
            "balance": self.balance,
            "status": self.status
        }
        
        return output
    
    def to_dict(self):
        output = {
            "id": self.id,
            "username": self.username,
            "role": self.role,
            "balance": self.balance,
            "status": self.status
        }
        
        return output