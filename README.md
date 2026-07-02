# Video Compressor

A self-contained Python script to automatically compress `.mp4` and `.mpeg` videos using `ffmpeg`.

## Features
- **Zero Setup:** Automatically creates a temporary virtual environment and installs required dependencies (`imageio-ffmpeg`).
- **Clean Workspace:** Deletes the original video after successful compression.
- **Easy to Use:** Just drop files in the `input` folder and run the script.

## Usage
1. Place your video files in the `input` directory (the script creates this folder if it doesn't exist).
2. Run the script:
   ```bash
   python3 video-compress.py
   ```
3. Compressed videos will be saved to the `output` directory.
