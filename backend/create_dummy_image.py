from PIL import Image
import numpy as np
import os

def create_dummy_image(path="dummy_leaf.png"):
    # Create a 224x224 green-ish image (simulating a leaf)
    data = np.zeros((224, 224, 3), dtype=np.uint8)
    data[:, :, 1] = 120  # Green channel
    data[:, :, 0] = 50   # Red channel
    data[:, :, 2] = 30   # Blue channel
    
    # Add some "disease-like" spots
    data[50:70, 50:70, 0] = 150 # Brownish spot
    data[150:180, 100:130, 0] = 100 # Another spot
    
    img = Image.fromarray(data)
    img.save(path)
    print(f"✅ Dummy leaf image created at {path}")

if __name__ == "__main__":
    create_dummy_image()
