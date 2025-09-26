import json

class CustomerRepository:
    def update_customer(self, customer_obj):
        with open("./data/users.json", 'r') as f:
            customers = json.load(f)
            for i in range(len(customers)):
                if customers[i]["id"] == customer_obj.id:
                    customers[i] = customer_obj.to_db()
                    break
                
        with open("./data/users.json", 'w') as f:
            json.dump(customers, f)
            f.close()
            
            