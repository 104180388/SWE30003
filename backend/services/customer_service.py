class CustomerService:
    def __init__(self, customer_repository, user_repository):
        self.customer_repository = customer_repository
        self.user_repository = user_repository
        
    def get_customer_info(self, customer_id):
        customer_id = int(customer_id)
        customer = self.user_repository.find_customer(customer_id)
        
        output = customer.to_dict()
        
        return output
    
    def update_customer_status(self, customer_id, status):
        customer = int(customer_id)
        customer = self.user_repository.find_customer(customer_id)
        
        if not customer:
            return None
        
        customer.status = status
        self.customer_repository.update_customer(customer)
        
        output = customer.to_dict()
        
        return output