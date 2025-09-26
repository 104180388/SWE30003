import datetime

class PaymentService:
    def __init__(self, user_repository):
        self.user_repository = user_repository
        
    def get_reports(self):
        wallet_reports = self.user_repository.get_all_balance_records()
        ride_reports = self.user_repository.get_all_ride_records()
        
        output = {
            "wallet_reports": wallet_reports,
            "ride_reports": ride_reports
        }
        
        return output
        
    def pay(self, customer_id, driver_id, amount):
        customer = self.user_repository.find_customer(customer_id)
        
        # check if balance is sufficient
        if customer.balance < amount:
            return None
        
        # deduct amount from balance
        customer.balance -= amount
        
        # update balance
        self.user_repository.update_balance(customer)
        
        driver = self.user_repository.find_driver(driver_id)
        
        if driver:
            driver.balance += amount
            self.user_repository.update_balance(driver)
        
        output = {
            "customer_balance": customer.balance,
            "driver_balance": driver.balance
        }
        
        return output
    
    def topup(self, customer_id, amount):
        customer = self.user_repository.find_customer(customer_id)
        
        if not customer:
            return None
        
        customer.balance += amount
        self.user_repository.update_balance(customer)
        
        balance_record = self.create_balance_record(
            customer.username, 
            "topup", 
            amount
        )
        
        output = {
            "balance": customer.balance,
            "record": balance_record   
        }
        
        return output
        
    def withdraw(self, user_id, role, amount):
        if role == "customer":
            user = self.user_repository.find_customer(user_id)
        else:
            user = self.user_repository.find_driver(user_id)
            
        if user.balance < amount:
            return None
        
        user.balance -= amount
        role = user.role
        self.user_repository.update_balance(user)
        
        balance_record = self.create_balance_record(
            user.username, 
            "withdraw", 
            amount
        )
        
        output = {
            "balance": user.balance,
            "record": balance_record    
        }
        
        return output
        
    def create_balance_record(self, username, action, amount):
        change = "+" if action == "topup" else "-"
        change = change + str(amount)
        date = datetime.datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        
        balance_record = {
            "id": None,
            "username": username,
            "amount": change,
            "action": action,
            "date": date
        }
        
        balance_record = self.user_repository.create_balance_record(balance_record)
        
        return balance_record
        
    def get_receipts(self, user_id, role):
        user_id = int(user_id)
        
        if role == "customer":
            user = self.user_repository.find_customer(user_id)
        else:
            user = self.user_repository.find_driver(user_id)
        
        if not user:
            return None
        
        wallet_receipts = self.user_repository.find_balance_records(user)
        ride_receipts = self.user_repository.find_ride_records(user)
        
        for receipt in ride_receipts:
            receipt['date'] = receipt['accept_time']
            driver_id = receipt['driver_id']
            driver = self.user_repository.find_driver(driver_id)
            receipt['driver'] = driver.username
            receipt['username'] = user.username
            receipt.pop("driver_id")
            receipt.pop("customer_id")
            
        wallet_receipts.extend(ride_receipts)
        
        result = self.sort_by_datetime(wallet_receipts)
        
        for receipt in result:
            if "accept_time" in receipt:
                receipt.pop("date")
        
        return result
    
    # insertion sort for simplicity 
    def sort_by_datetime(self, arr):
        for i in range(1, len(arr)):
            j = i - 1
            while j >= 0 and arr[j + 1]['date'] < arr[j]['date']:
                tmp = arr[j + 1]
                arr[j + 1] = arr[j]
                arr[j] = tmp
                j -= 1
        return arr
        
        
        
        