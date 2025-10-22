from flask import Flask, request, jsonify, render_template, redirect, url_for
from models import init_db, get_db, create_parking, get_parking, extend_parking, list_parkings, expire_parking_check
from datetime import datetime, timedelta
import threading

app = Flask(__name__)
init_db()

@app.route('/')
def index():
    return render_template('index.html', parkings=list_parkings())

# USSD simulation: accept JSON {sessionId, phone, input, action}
@app.route('/ussd', methods=['POST'])
def ussd():
    data = request.json or {}
    action = data.get('action')
    phone = data.get('phone')
    if action == 'menu':
        return jsonify({
            "message":"Welcome to KISII Smart Parking\n1. Park 1 Hour - Ksh 40\n2. Park 2 Hours - Ksh 60\n3. Extend Parking - Ksh 20\n4. Check Parking Status"
        })
    if action == 'park':
        plate = data.get('plate','').upper()
        duration_hours = int(data.get('hours',1))
        amount = 40 if duration_hours==1 else 60
        # create parking with expiry
        expiry = datetime.utcnow() + timedelta(hours=duration_hours)
        create_parking(plate, amount, expiry.isoformat(), phone)
        # simulate STK push by returning payment request payload
        return jsonify({"message":f"Pay Ksh {amount} to [Town Name] Parking. Use /mpesa/stkpush to simulate payment.","amount":amount,"plate":plate})
    if action == 'extend':
        plate = data.get('plate','').upper()
        # by policy extend adds one hour and amount 50 (as in pdf)
        new_expiry, amount = extend_parking(plate, hours=1, amount=50)
        if new_expiry:
            return jsonify({"message":f"Parking extended. New expiry: {new_expiry}","amount":amount})
        else:
            return jsonify({"error":"No active parking found for plate"}),404
    if action == 'status':
        plate = data.get('plate','').upper()
        p = get_parking(plate)
        if not p:
            return jsonify({"message":"No parking record found"}),404
        return jsonify({"plate":p['plate'],"expiry":p['expiry'],"status":p['status']})
    return jsonify({"error":"unknown action"}),400

# MPESA STK push simulation (stub). POST {plate, phone, amount} -> mark paid.
@app.route('/mpesa/stkpush', methods=['POST'])
def mpesa_stk():
    data = request.json or {}
    plate = data.get('plate','').upper()
    phone = data.get('phone')
    amount = data.get('amount')
    # For demo immediately mark parking active / paid (real integrations use callbacks)
    p = get_parking(plate)
    if not p:
        return jsonify({"error":"No parking reservation exists for this plate"}),404
    # mark as active and set expiry unchanged (already set on reservation)
    return jsonify({"message":"Payment received (simulated). Parking confirmed.","plate":plate,"amount":amount})

# Enforcement officer manual check
@app.route('/officer/check', methods=['GET'])
def officer_check():
    plate = request.args.get('plate','').upper()
    p = get_parking(plate)
    if not p:
        return jsonify({"plate":plate,"status":"No record"})
    return jsonify({"plate":p['plate'],"expiry":p['expiry'],"status":p['status']})

# Automatic scan simulation: query with plate -> returns details
@app.route('/scan', methods=['POST'])
def scan():
    data = request.json or {}
    plate = data.get('plate','').upper()
    p = get_parking(plate)
    if not p:
        return jsonify({"error":"not found"}),404
    return jsonify(p)

# Simple cron-like expiry check endpoint (could be called via scheduler)
@app.route('/maintenance/expire', methods=['POST'])
def maintenance_expire():
    expired = expire_parking_check()
    return jsonify({"expired_count": expired})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
