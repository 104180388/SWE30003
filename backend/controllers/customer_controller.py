from flask import Blueprint, request, jsonify

customer_blueprint = Blueprint('customer', __name__)

def create_customer_controller(customer_service):
    
    @customer_blueprint.route('/customer/info', methods=['GET'])
    def get_customer_info():
        customer_id = request.args.get("customer_id")
        
        if not customer_id:
            return jsonify({"message": "Missing customer_id"}), 400
        
        result = customer_service.get_customer_info(customer_id)
        
        if not result:
            return jsonify({"message": "Invalid customer_id"}), 400
        
        return jsonify(result)
    
    # maybe wouldn't get called from the frontend, but for testing purposes
    @customer_blueprint.route('/customer/status', methods=["PUT", "OPTIONS"])
    def update_customer_status():
        if request.method == "OPTIONS":
            return "", 200
        
        data = request.get_json()
        
        customer_id = data.get("customer_id")
        status = data.get("status")
        
        if not customer_id or not status:
            return jsonify({"message": "Missing customer_id or status"}), 400
        
        result = customer_service.update_customer_status(customer_id, status)
        
        if not result:
            return jsonify({"message": "Invalid customer_id"}), 400
        
        return jsonify(result)
    
    return customer_blueprint