# app.py
from flask import Flask
from flask_cors import CORS

# import blueprints
from controllers.auth_controller import create_auth_controller
from controllers.payment_controller import create_payment_controller
from controllers.rides_controller import create_rides_controller
from controllers.driver_controller import create_driver_controller
from controllers.customer_controller import create_customer_controller

# import services
from services.auth_service import AuthService
from services.payment_service import PaymentService
from services.rides_service import RidesService
from services.driver_service import DriverService
from services.customer_service import CustomerService

# import repositories
from repositories.auth_repository import AuthRepository
from repositories.user_repository import UserRepository
from repositories.rides_repository import RidesRepository
from repositories.driver_repository import DriverRepository
from repositories.customer_repository import CustomerRepository

app = Flask(__name__)
cors = CORS(app, resources={r"/*":{"origins":"*"}}, supports_credentials=True)

# dependencies injection
auth_repository = AuthRepository()
auth_service = AuthService(auth_repository)

user_repository = UserRepository()
payment_service = PaymentService(user_repository)

driver_repository = DriverRepository()
driver_service = DriverService(driver_repository, user_repository)

customer_repository = CustomerRepository()
customer_service = CustomerService(customer_repository, user_repository)

rides_repository = RidesRepository()
rides_service = RidesService(rides_repository, payment_service, driver_service, customer_service, user_repository)

# register blueprints
app.register_blueprint(create_auth_controller(auth_service))
app.register_blueprint(create_payment_controller(payment_service))
app.register_blueprint(create_rides_controller(rides_service))
app.register_blueprint(create_driver_controller(driver_service))
app.register_blueprint(create_customer_controller(customer_service))

if __name__ == '__main__':
    app.run(debug=True, port=5000, host="0.0.0.0")
