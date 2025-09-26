from flask import Blueprint, request, jsonify

driver_blueprint = Blueprint('driver', __name__)

def create_driver_controller(driver_service):
    
    @driver_blueprint.route('/driver/info', methods=['GET'])
    def get_driver_info():
        driver_id = request.args.get("driver_id")
        
        if not driver_id:
            return jsonify({"message": "Missing driver_id"}), 400
        
        result = driver_service.get_driver_info(driver_id)
        
        if not result:
            return jsonify({"message": "Invalid driver_id"}), 400
        
        return jsonify(result)
    
    # maybe wouldn't get called from the frontend, but for testing purposes
    @driver_blueprint.route('/driver/status', methods=["PUT", "OPTIONS"])
    def update_driver_status():
        if request.method == "OPTIONS":
            return "", 200
        
        data = request.get_json()
        
        driver_id = data.get("driver_id")
        status = data.get("status")
        
        if not driver_id or not status:
            return jsonify({"message": "Missing driver_id or status"}), 400
        
        result = driver_service.update_driver_status(driver_id, status)
        
        if not result:
            return jsonify({"message": "Invalid driver_id"}), 400
        
        return jsonify(result)
    
    @driver_blueprint.route('/driver/location', methods=["PUT", "OPTIONS"])
    def update_driver_location():
        if request.method == "OPTIONS":
            return "", 200
        
        data = request.get_json()
        
        driver_id = data.get("driver_id")
        lat = data.get("lat")
        lon = data.get("lon")
        
        if not driver_id or not lat or not lon:
            return jsonify({"message": "Missing driver_id, lat, or lon"}), 400
        
        result = driver_service.update_driver_location(driver_id, lat, lon)
        
        if not result:
            return jsonify({"message": "Invalid driver_id"}), 400
        
        return jsonify(result)
    
    return driver_blueprint