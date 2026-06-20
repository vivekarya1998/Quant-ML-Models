from flask import Flask, send_from_directory, request, jsonify
from flask_cors import CORS
import os
import base64
import re  # Add this at the top of your file with other imports

app = Flask(__name__)
CORS(app)  # Allows the frontend to communicate with the backend

# Configuration: Folder where your Excel files are stored
DATA_FOLDER = r'data'


@app.route('/')
def dashboard():
    return send_from_directory('.', 'dashboard.html')

@app.route('/trading-dashboard')
def trading_dashboard():
    return send_from_directory(
        '.',
        'index_with_spot_singlescreen_analytics_dynamic.html'
    )

@app.route('/mlmodel')
def trading_model_analysis():
    return send_from_directory('.', 'trading_model_analysis.html')

@app.route('/mlmodel2')
def complete_trading_model_analysis():
    return send_from_directory('.', 'complete_trading_model_analysis.html')

@app.route('/mlmodel3')
def complete_ml_encyclopedia():
    return send_from_directory('.', 'complete_ml_encyclopedia.html')



@app.route('/server-status')
def server_status():
    return send_from_directory('.', 'server_status.html')


@app.route('/settings')
def settings():
    return send_from_directory('.', 'settings.html')


@app.route('/list-available-data')
def list_available_data():
    if not os.path.exists(DATA_FOLDER):
        return jsonify([])
    

    
    files_info = []
    for filename in os.listdir(DATA_FOLDER):
        
        if filename.endswith(('.xlsx', '.xls')):
            # 1. Remove the extension
            clean_name = filename.replace('.xlsx', '').replace('.xls', '')
            print(filename)
            # 2. Use Regex to find a date (YYYY-MM-DD)
            # This looks for 4 digits, dash, 2 digits, dash, 2 digits
            date_match = re.search(r'(\d{4}-\d{2}-\d{2})', clean_name)
            
            if date_match:
                date = date_match.group(1)
                # The symbol is everything else. 
                # We remove the date and clean up trailing underscores
                symbol = clean_name.replace(date, '').strip('_')
                # Optional: Remove "Ratios_" prefix if it exists to keep UI clean
                symbol = symbol.replace('Ratios_', '')
            else:
                # Fallback if no date found
                date = "Unknown Date"
                symbol = clean_name
            
            files_info.append({
                "filename": filename,
                "symbol": symbol.upper(), # Make symbol uppercase for UI
                "date": date
            })
            
            print("files_info: ", files_info)
            
    # Sort by date descending (newest first)
    files_info.sort(key=lambda x: x['date'], reverse=True)
    return jsonify(files_info)

# Also update your existing get-files route to accept a filename directly
@app.route('/get-file-by-name')
def get_file_by_name():
    filename = request.args.get('filename')
    file_path = os.path.join(DATA_FOLDER, filename)
    
    if os.path.exists(file_path):
        with open(file_path, "rb") as f:
            encoded_content = base64.b64encode(f.read()).decode('utf-8')
            return jsonify({"name": filename, "content": encoded_content})
    return jsonify({"error": "File not found"}), 404


@app.route('/get-files')
def get_files():
    target_date = request.args.get('date') # Expects format YYYY-MM-DD
    if not target_date:
        return jsonify({"error": "No date provided"}), 400

    found_files = []
    
    # Check if data folder exists
    if not os.path.exists(DATA_FOLDER):
        return jsonify({"error": "Data folder not found"}), 404

    # Search for files containing the date string
    for filename in os.listdir(DATA_FOLDER):
        if target_date in filename and (filename.endswith('.xlsx') or filename.endswith('.xls')):
            file_path = os.path.join(DATA_FOLDER, filename)
            
            with open(file_path, "rb") as f:
                # Encode binary Excel data to Base64 so it can be sent via JSON
                encoded_content = base64.b64encode(f.read()).decode('utf-8')
                
                found_files.append({
                    "name": filename,
                    "content": encoded_content
                })

    return jsonify(found_files)

if __name__ == '__main__':
    # Ensure data folder exists
    if not os.path.exists(DATA_FOLDER):
        os.makedirs(DATA_FOLDER)
    print(f"Server running at http://localhost:5757")
    print(f"Place your Excel files in the '{DATA_FOLDER}' folder.")
    app.run(host='0.0.0.0', port=5757, debug=True)