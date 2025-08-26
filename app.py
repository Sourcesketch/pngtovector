from flask import Flask, request, Response, send_file
from PIL import Image
import potrace
import numpy as np
import io
import os

print("Starting Flask application...")
app = Flask(__name__)

def vectorize_image(file, threshold=128):
    """Convert uploaded image into SVG using Potrace."""
    img = Image.open(file).convert("L")
    bitmap_array = np.array(img) > threshold
    bmp = potrace.Bitmap(bitmap_array)
    path = bmp.trace()

    svg_output = '<svg xmlns="http://www.w3.org/2000/svg" version="1.1">\n'
    for curve in path:
        svg_output += '<path d="'
        for segment in curve.segments:
            if segment.is_corner:
                x1, y1 = segment.c
                x2, y2 = segment.end_point
                svg_output += f"L {x1} {y1} L {x2} {y2} "
            else:
                c1, c2, end = segment.c1, segment.c2, segment.end_point
                svg_output += f"C {c1[0]} {c1[1]}, {c2[0]} {c2[1]}, {end[0]} {end[1]} "
        svg_output += '" fill="black" stroke="none"/>\n'
    svg_output += "</svg>"

    return svg_output

@app.route("/vectorize", methods=["POST"])
def vectorize():
    if "image" not in request.files:
        return "No image uploaded", 400

    file = request.files["image"]
    svg = vectorize_image(file)
    return Response(svg, mimetype="image/svg+xml")

@app.route("/")
def index():
    return send_file('index.html')

if __name__ == "__main__":
    print("Running Flask development server...")
    app.run(debug=True)
