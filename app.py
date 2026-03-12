from __future__ import division, print_function
import os
import numpy as np
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image
from tensorflow.keras.utils import load_img
from flask import Flask, redirect, url_for, request, render_template, session
from werkzeug.utils import secure_filename

# Initialize the Flask app
app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Needed for session management

# Load the pre-trained model
model_path = 'ann_model.h5'  # Ensure this file exists in your project directory
model = load_model(model_path)

# Prediction function
def predictions(img_path, model):
    img = load_img(img_path, target_size=(224, 224))
    x = image.img_to_array(img)
    x = x / 255  # Normalize the image
    x = np.expand_dims(x, axis=0)  # Add batch dimension
    pred = np.argmax(model.predict(x)[0], axis=-1)

    if pred == 0:
        return 'Fractured'
    else:
        return 'Not fractured'

# Login credentials
USERNAME = "admin"
PASSWORD = "admin"

# Home route (login page)
@app.route('/')
def home():
    return render_template('login.html')

# Login authentication route
@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    password = request.form['password']
    
    if username == USERNAME and password == PASSWORD:
        session['logged_in'] = True
        return redirect(url_for('index'))
    else:
        return "Invalid credentials, please try again!"

# Index route (after successful login)
@app.route('/index', methods=['GET'])
def index():
    if not session.get('logged_in'):
        return redirect(url_for('home'))
    return render_template('index.html')

# File upload and prediction
@app.route('/predict', methods=['GET', 'POST'])
def upload():
    if not session.get('logged_in'):
        return redirect(url_for('home'))

    if request.method == 'POST':
        if 'file' not in request.files:
            return "No file part"
        
        img = request.files['file']
        
        if img.filename == '':
            return "No selected file"
        
        basepath = os.path.dirname(__file__)
        file_path = os.path.join(basepath, 'uploads', secure_filename(img.filename))
        img.save(file_path)
        
        result = predictions(file_path, model)
        return f"{result}"
    
    return None

# Logout route
@app.route('/logout', methods=['GET'])
def logout():
    session.pop('logged_in', None)
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True)
