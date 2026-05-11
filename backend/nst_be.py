from flask import Flask, request, jsonify, send_file
import os
import tempfile
import threading
import time
import tensorflow as tf
import numpy as np
from PIL import Image
from flask_cors import CORS
import shutil  # Added for file management

app = Flask(__name__)
CORS(app)  # Enable CORS

# Track the current processing status
current_status = {"status": "idle", "latest_image": None}
status_lock = threading.Lock()  # Ensure thread safety

def update_status(status, image_path=None):
    """Safely update the processing status"""
    global current_status
    with status_lock:
        current_status["status"] = status
        if image_path:
            current_status["latest_image"] = image_path
    print(f"Updated status: {current_status}")  # Debug log

# TensorFlow functions
def load_image(image_path):
    """Load and preprocess an image"""
    img = tf.io.read_file(image_path)
    img = tf.image.decode_jpeg(img, channels=3)
    img = tf.image.convert_image_dtype(img, tf.float32)
    img = tf.image.resize(img, (512, 512))
    img = tf.expand_dims(img, axis=0)
    return img

def tensor_to_image(tensor):
    """Convert a TensorFlow tensor into a PIL image"""
    tensor = tensor * 255
    tensor = np.array(tensor, dtype=np.uint8)
    if tensor.ndim > 3:
        tensor = tensor[0]
    return Image.fromarray(tensor)

# Load VGG19 model for style transfer
def vgg_layers(layer_names):
    vgg = tf.keras.applications.VGG19(include_top=False, weights='imagenet')
    vgg.trainable = False
    outputs = [vgg.get_layer(name).output for name in layer_names]
    model = tf.keras.Model([vgg.input], outputs)
    return model

content_layers = ['block5_conv2']
style_layers = ['block1_conv1', 'block2_conv1', 'block3_conv1', 'block4_conv1', 'block5_conv1']

class StyleContentModel(tf.keras.models.Model):
    def __init__(self, style_layers, content_layers):
        super().__init__()
        self.vgg = vgg_layers(style_layers + content_layers)
        self.style_layers = style_layers
        self.content_layers = content_layers
        self.num_style_layers = len(style_layers)
        self.vgg.trainable = False

    def call(self, inputs):
        inputs = inputs * 255.0
        preprocessed_input = tf.keras.applications.vgg19.preprocess_input(inputs)
        outputs = self.vgg(preprocessed_input)
        style_outputs, content_outputs = outputs[:self.num_style_layers], outputs[self.num_style_layers:]
        style_outputs = [gram_matrix(output) for output in style_outputs]
        return {'content': dict(zip(self.content_layers, content_outputs)),
                'style': dict(zip(self.style_layers, style_outputs))}

def gram_matrix(input_tensor):
    """Compute Gram matrix for style representation"""
    result = tf.linalg.einsum('bijc,bijd->bcd', input_tensor, input_tensor)
    num_elements = tf.cast(tf.shape(input_tensor)[1] * tf.shape(input_tensor)[2], tf.float32)
    return result / num_elements

# Style Transfer Processing
def process_images(content_image_path, style_image_path, output_path):
    content_image = load_image(content_image_path)
    style_image = load_image(style_image_path)

    extractor = StyleContentModel(style_layers, content_layers)
    style_targets = extractor(style_image)['style']
    content_targets = extractor(content_image)['content']

    image = tf.Variable(content_image)

    def clip_0_1(image):
        return tf.clip_by_value(image, clip_value_min=0.0, clip_value_max=1.0)

    opt = tf.optimizers.Adam(learning_rate=0.02, beta_1=0.99, epsilon=1e-1)

    style_weight = 1e-2
    content_weight = 1e4

    @tf.function
    def train_step(image):
        with tf.GradientTape() as tape:
            outputs = extractor(image)
            style_outputs = outputs['style']
            content_outputs = outputs['content']

            style_loss = tf.add_n([tf.reduce_mean((style_outputs[name] - style_targets[name])**2) for name in style_outputs.keys()])
            style_loss *= style_weight / len(style_layers)

            content_loss = tf.add_n([tf.reduce_mean((content_outputs[name] - content_targets[name])**2) for name in content_outputs.keys()])
            content_loss *= content_weight / len(style_layers)

            loss = style_loss + content_loss
        grad = tape.gradient(loss, image)
        opt.apply_gradients([(grad, image)])
        image.assign(clip_0_1(image))

    epochs = 10
    steps_per_epoch = 100

    step = 0
    for epoch in range(epochs):
        for step in range(steps_per_epoch):
            train_step(image)
            
            # Save intermediate result every 30 steps in the current directory
            if step % 30 == 0:
                intermediate_image = tensor_to_image(image)
                intermediate_image_path = os.path.join(os.path.dirname(__file__), f'intermediate_image.jpg')
                intermediate_image.save(intermediate_image_path)

                # Update the global status with the intermediate image path
                update_status("processing", intermediate_image_path)

    final_image = tensor_to_image(image)
    final_image.save(output_path)

    # Mark the process as completed with the final image
    update_status("completed", output_path)

@app.route('/api/get-latest-image', methods=['GET'])
def get_latest_image():
    if current_status["latest_image"]:
        image_path = os.path.join(os.path.dirname(__file__), f'intermediate_image.jpg')
        # Debug log: Check if the image path is correct
        print(f"Sending latest image from: {image_path}")
        if os.path.exists(image_path):
            return send_file(image_path, mimetype='image/jpeg')
        else:
            print(f"Image file not found at {image_path}")
            return jsonify({"error": "Image file not found"}), 404
    else:
        # Debug log: No image found
        print("No image available yet")
        return jsonify({"error": "No image available yet"}), 404


@app.route('/api/status', methods=['GET'])
def check_status():
    """Return the current processing status"""
    return jsonify(current_status)

@app.route('/api/style-transfer', methods=['POST'])
def start_processing_route():
    """Handle style transfer request"""
    content_image = request.files['contentImage']
    style_image = request.files['styleImage']

    content_temp = tempfile.NamedTemporaryFile(delete=False, suffix='.jpg')
    style_temp = tempfile.NamedTemporaryFile(delete=False, suffix='.jpg')
    output_temp = tempfile.NamedTemporaryFile(delete=False, suffix='.jpg')

    content_image.save(content_temp.name)
    style_image.save(style_temp.name)

    update_status("processing")

    def process_images_wrapper():
        process_images(content_temp.name, style_temp.name, output_temp.name)
        update_status("completed", output_temp.name)

        # Cleanup temporary files
        os.remove(content_temp.name)
        os.remove(style_temp.name)

    threading.Thread(target=process_images_wrapper).start()

    return jsonify({"message": "Processing started"}), 202

if __name__ == '__main__':
    app.run(debug=True)
