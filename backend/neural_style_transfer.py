import tensorflow_hub as hub
import numpy as np
import tensorflow as tf
import cv2
import flask
from flask import Flask, request, jsonify
import io

app = Flask(__name__)

# Load the pre-trained model from TensorFlow Hub
MODEL_URL = "https://tfhub.dev/google/magenta/arbitrary-image-stylization-v1-256/2"
model = hub.load(MODEL_URL)

def load_image(image_bytes):
    image = cv2.imdecode(np.frombuffer(image_bytes, np.uint8), cv2.IMREAD_COLOR)
    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    image = cv2.resize(image, (256, 256))  # Resize to speed up processing
    image = np.array(image, dtype=np.float32) / 255.0  # Normalize
    return tf.convert_to_tensor(image, dtype=tf.float32)

def apply_style(content_image, style_image):
    content_tensor = load_image(content_image)
    style_tensor = load_image(style_image)

    content_tensor = tf.expand_dims(content_tensor, axis=0)
    style_tensor = tf.expand_dims(style_tensor, axis=0)

    stylized_image = model(content_tensor, style_tensor)[0]
    stylized_image = tf.image.convert_image_dtype(stylized_image, dtype=tf.uint8)

    return cv2.cvtColor(stylized_image.numpy()[0], cv2.COLOR_RGB2BGR)

@app.route('/api/style-transfer', methods=['POST'])
def style_transfer():
    if 'contentImage' not in request.files or 'styleImage' not in request.files:
        return jsonify({"error": "Missing files"}), 400

    content_image = request.files['contentImage'].read()
    style_image = request.files['styleImage'].read()

    output_image = apply_style(content_image, style_image)
    
    _, buffer = cv2.imencode('.jpg', output_image)
    return flask.send_file(io.BytesIO(buffer), mimetype='image/jpeg')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
