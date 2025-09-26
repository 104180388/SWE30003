from flask import Blueprint, request, jsonify

payment_blueprint = Blueprint('payment', __name__)

def create_payment_controller(payment_service):
    
    @payment_blueprint.route('/manager/reports', methods=['GET'])
    def get_reports():
        reports = payment_service.get_reports()
        
        return jsonify(reports)
    
    # realistically, wouldn't get called from the frontend, but for testing purposes
    @payment_blueprint.route('/payment/pay', methods=['POST', 'OPTIONS'])
    def pay():
        if request.method == "OPTIONS":
            return "", 200
        
        data = request.get_json()
        
        customer_id = data.get("customer_id")
        driver_id = data.get("driver_id")
        amount = data.get("amount")
        
        if not customer_id or not amount:
            return jsonify({"message": "Missing customer_id or amount"}), 400
        
        result = payment_service.pay(customer_id, driver_id, amount)
        
        if result:
            return jsonify(result)
        else:
            return jsonify({"message": "Insufficient balance"}), 400


    @payment_blueprint.route('/payment/topup', methods=['POST', 'OPTIONS'])
    def topup():
        if request.method == "OPTIONS":
            return "", 200
        
        data = request.get_json()
        customer_id = data.get("customer_id")
        amount = data.get("amount")
        
        if not customer_id or not amount:
            return jsonify({"message": "Missing customer_id or amount"}), 400
        
        result = payment_service.topup(customer_id, amount)
        
        if result:
            return jsonify(result)
        else:
            return jsonify({"message": "Invalid customer_id"}), 400
        
    
    @payment_blueprint.route('/payment/withdraw', methods=['POST', 'OPTIONS'])
    def withdraw():
        if request.method == "OPTIONS":
            return "", 200
        
        data = request.get_json()
        
        # user_id = data.get("user_id")
        # role = data.get("role")
        # amount = data.get("amount")
        
        if not user_id or not amount:
            return jsonify({"message": "Missing user_id or amount"}), 400
        
        result = payment_service.withdraw(user_id, role, amount)
        
        if result:
            return jsonify(result)
        else:
            return jsonify({"message": "Insufficient balance"}), 400
    
    @payment_blueprint.route('/payment/receipts', methods=['GET'])
    def get_receipts():
        user_id = request.args.get("user_id")
        role = request.args.get("role")
        
        if not user_id or not role:
            return jsonify({"message": "Missing user_id or role"}), 400
        
        receipts = payment_service.get_receipts(user_id, role)
        
        if receipts:
            return jsonify(receipts)
        else:
            return jsonify({"message": "Invalid user_id or role"}), 400
    
    return payment_blueprint
