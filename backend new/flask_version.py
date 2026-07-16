
from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

# Mock middleware
def auth_middleware(func):
    def wrapper(*args, **kwargs):
        # Add authentication logic here
        return func(*args, **kwargs)
    wrapper.__name__ = func.__name__
    return wrapper

def authorize(role):
    def decorator(func):
        def wrapper(*args, **kwargs):
            # Add role-based access control logic here
            if role != 'read':
                return jsonify({"error": "Unauthorized"}), 403
            return func(*args, **kwargs)
        wrapper.__name__ = func.__name__
        return wrapper
    return decorator


# Predict route (AI Integration with RBAC)
@app.route('/predict', methods=['POST'])
@auth_middleware
@authorize('read')
def predict():
    try:
        signal = request.json.get('data')

        response = requests.post(
            "http://127.0.0.1:8000/ai/predict",
            json={"data": signal}
        )

        return jsonify({
            "prediction": response.json().get("prediction")
        })

    except Exception as error:
        print(error)
        return jsonify({"error": "AI server error"}), 500


if __name__ == '__main__':
    app.run(debug=True)
