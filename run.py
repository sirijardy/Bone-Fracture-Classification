from __future__ import division, print_function
import os
import numpy as np

# Keras / TensorFlow
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image
from tensorflow.keras.utils import load_img

# Flask
from flask import Flask, redirect, url_for, request, render_template
from werkzeug.utils import secure_filename

# Initialize Flask app
app = Flask(__name__)

# Load model
MODEL_PATH = 'ann_model.h5'
model = load_model(MODEL_PATH)

# Prediction function
def predictions(img_path, model):
    img = load_img(img_path, target_size=(224, 224))
    x = image.img_to_array(img)
    x = x / 255.0
    x = np.expand_dims(x, axis=0)

    preds = model.predict(x)[0]

    # Handle binary or multi-class
    if preds.shape[0] == 1:  
        pred = int(preds[0] > 0.5)
    else:  
        pred = np.argmax(preds, axis=-1)

    if pred == 0:
        return "fractured"
    else:
        return "Not a fractured"

# Dummy credentials
USERNAME = "admin"
PASSWORD = "admin"

# Routes
@app.route('/')
def home():
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    password = request.form['password']
    
    if username == USERNAME and password == PASSWORD:
        return redirect(url_for('index'))
    else:
        return "Invalid credentials, please try again!"

@app.route('/index')
def index():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def upload():
    if 'file' not in request.files:
        return "No file uploaded"
    
    img = request.files['file']
    if img.filename == '':
        return "No selected file"

    basepath = os.path.dirname(__file__)
    upload_folder = os.path.join(basepath, 'uploads')
    os.makedirs(upload_folder, exist_ok=True)

    file_path = os.path.join(upload_folder, secure_filename(img.filename))
    img.save(file_path)

    result = predictions(file_path, model)
    return result

if __name__ == '__main__':
    app.run(debug=True)
