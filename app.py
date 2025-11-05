"""
Flask API Backend for Elliptic Curve Order Calculator
Connects HTML/CSS/JS frontend with SageMath backend
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import subprocess
import json
import os
import time

app = Flask(__name__, static_folder='.')
CORS(app)

@app.route('/')
def index():
    """Serve the main HTML page"""
    return send_from_directory('.', 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    """Serve static files (CSS, JS)"""
    return send_from_directory('.', path)

@app.route('/api/calculate', methods=['POST'])
def calculate_curve_order():
    """
    API endpoint to calculate elliptic curve order
    Expects JSON with:
    - baseField: prime number
    - degree: field extension degree
    - coeffChoice: '0' for manual, '1' for random
    - coeff_a1, coeff_a2, coeff_a3, coeff_a4, coeff_a6 (if coeffChoice='0')
    """
    try:
        data = request.json
        
        # Validate input
        if not data:
            return jsonify({'success': False, 'error': 'No data provided'}), 400
        
        base_field = data.get('baseField')
        degree = data.get('degree')
        coeff_choice = data.get('coeffChoice')
        
        if not base_field or not degree or coeff_choice is None:
            return jsonify({'success': False, 'error': 'Missing required fields'}), 400
        
        # Build command for SageMath
        sage_script = os.path.join(os.path.dirname(__file__), '..', 'find_Curve_Order.py')
        
        cmd = ['sage', sage_script, str(base_field), str(degree), str(coeff_choice)]
        
        # Add coefficients if manual input
        if coeff_choice == '0':
            coeff_a1 = data.get('coeff_a1', '0')
            coeff_a2 = data.get('coeff_a2', '0')
            coeff_a3 = data.get('coeff_a3', '0')
            coeff_a4 = data.get('coeff_a4', '0')
            coeff_a6 = data.get('coeff_a6', '0')
            
            cmd.extend([coeff_a1, coeff_a2, coeff_a3, coeff_a4, coeff_a6])
        
        # Execute SageMath script
        start_time = time.time()
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        compute_time = round(time.time() - start_time, 2)
        
        if result.returncode != 0:
            return jsonify({
                'success': False, 
                'error': f'Computation failed: {result.stderr}'
            }), 500
        
        # Parse output
        output = result.stdout.strip()
        parsed_result = parse_sage_output(output)
        parsed_result['computeTime'] = str(compute_time)
        parsed_result['success'] = True
        
        return jsonify(parsed_result)
        
    except subprocess.TimeoutExpired:
        return jsonify({
            'success': False, 
            'error': 'Computation timeout (>5 minutes)'
        }), 408
        
    except Exception as e:
        return jsonify({
            'success': False, 
            'error': str(e)
        }), 500

def parse_sage_output(output):
    """
    Parse the output from SageMath script
    Expected format:
    Elliptic Curve defined by y^2 = x^3 + 3*x + 14 over Finite Field of size 17 :: Curve Order = 12 :: Generator_Point = [(1 : 1 : 1)]
    """
    result = {
        'curveEquation': '',
        'fieldInfo': '',
        'curveOrder': 0,
        'isPrime': False,
        'generatorPoint': ''
    }
    
    try:
        # Split by " :: "
        parts = output.split(' :: ')
        
        # First part contains curve equation and field
        if len(parts) >= 1:
            curve_field = parts[0]
            
            # Extract curve equation
            if 'defined by' in curve_field:
                eq_start = curve_field.find('defined by') + len('defined by')
                eq_end = curve_field.find('over')
                result['curveEquation'] = curve_field[eq_start:eq_end].strip()
                
                # Extract field info
                field_start = curve_field.find('over') + len('over')
                result['fieldInfo'] = curve_field[field_start:].strip()
        
        # Second part contains curve order
        if len(parts) >= 2:
            order_part = parts[1]
            
            # Check if PRIME
            if 'Curve Order (It is PRIME)' in order_part:
                result['isPrime'] = True
                order_str = order_part.replace('Curve Order (It is PRIME) =', '').strip()
            else:
                order_str = order_part.replace('Curve Order =', '').strip()
            
            # Extract just the number (remove any text after it)
            order_str = order_str.split()[0]
            result['curveOrder'] = int(order_str)
        
        # Third part contains generator point
        if len(parts) >= 3:
            gen_part = parts[2]
            if 'Generator_Point' in gen_part:
                gen_str = gen_part.replace('Generator_Point =', '').strip()
                result['generatorPoint'] = gen_str
        
    except Exception as e:
        print(f"Error parsing output: {e}")
        # Return raw output if parsing fails
        result['curveEquation'] = output
    
    return result

@app.route('/api/test', methods=['GET'])
def test():
    """Test endpoint to check if API is working"""
    return jsonify({
        'success': True,
        'message': 'API is working',
        'sage_available': check_sage_available()
    })

def check_sage_available():
    """Check if SageMath is available"""
    try:
        result = subprocess.run(['sage', '--version'], capture_output=True, text=True, timeout=5)
        return result.returncode == 0
    except:
        return False

if __name__ == '__main__':
    print("Starting Elliptic Curve Order Calculator API...")
    print("Server running at http://localhost:5000")
    print("Make sure SageMath is installed and available in PATH")
    app.run(debug=True, host='0.0.0.0', port=5000)
