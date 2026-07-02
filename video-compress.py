#!/usr/bin/env python3

import os
import sys
import subprocess
import venv
import shutil
from pathlib import Path

VENV_DIR = ".venv-compressor"

def setup_and_run():
    # Check if we are running inside a virtual environment
    is_venv = hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix)
    
    if is_venv:
        main()
        return

    # We are not in the venv. Let's create it.
    print("Setting up virtual environment...")
    # Clean up previous venv if it exists and was left behind
    if os.path.exists(VENV_DIR):
        shutil.rmtree(VENV_DIR)
        
    builder = venv.EnvBuilder(with_pip=True)
    builder.create(VENV_DIR)

    # Determine the path to the python executable in the venv
    if os.name == 'nt':
        python_exe = os.path.join(VENV_DIR, 'Scripts', 'python.exe')
    else:
        python_exe = os.path.join(VENV_DIR, 'bin', 'python')

    # Install required packages
    print("Installing requirements (imageio-ffmpeg)...")
    try:
        subprocess.check_call([python_exe, '-m', 'pip', 'install', '--upgrade', 'pip'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.check_call([python_exe, '-m', 'pip', 'install', 'imageio-ffmpeg'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except subprocess.CalledProcessError:
        print("Failed to install requirements. Please ensure you have an active internet connection.")
        shutil.rmtree(VENV_DIR)
        sys.exit(1)

    # Re-run the script using the venv's python
    print("Running script in virtual environment...")
    result = subprocess.run([python_exe, os.path.abspath(__file__)] + sys.argv[1:])
    
    # Clean up venv after successful run
    print("Cleaning up virtual environment...")
    shutil.rmtree(VENV_DIR)
    
    sys.exit(result.returncode)

def main():
    import imageio_ffmpeg
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()

    # Define directories
    base_dir = Path(__file__).parent.absolute()
    input_dir = base_dir / "input"
    output_dir = base_dir / "output"

    # Create directories if they don't exist
    input_dir.mkdir(exist_ok=True)
    output_dir.mkdir(exist_ok=True)

    supported_extensions = {".mp4", ".mpeg", ".mpg"}
    
    # Collect videos
    videos = []
    for f in input_dir.iterdir():
        if f.is_file() and f.suffix.lower() in supported_extensions:
            videos.append(f)

    if not videos:
        print(f"No videos found in '{input_dir}'.")
        print("Please place .mp4 or .mpeg files in the input directory and run the script again.")
        return

    for video in videos:
        print(f"\nProcessing '{video.name}'...")
        output_file = output_dir / video.name
        
        # If output file already exists, overwrite it
        if output_file.exists():
            output_file.unlink()

        # Build ffmpeg command
        # -vcodec libx264 -crf 28 (higher crf = lower quality/smaller size, default is 23)
        # -preset fast (speeds up compression)
        # -acodec aac (standard audio codec)
        cmd = [
            ffmpeg_exe,
            '-i', str(video),
            '-vcodec', 'libx264',
            '-crf', '28',
            '-preset', 'fast',
            '-acodec', 'aac',
            '-y', # overwrite output
            str(output_file)
        ]
        
        try:
            subprocess.run(cmd, check=True)
            print(f"Successfully compressed '{video.name}'. Deleting original...")
            video.unlink()
        except subprocess.CalledProcessError as e:
            print(f"Error compressing '{video.name}': {e}")
            if output_file.exists():
                output_file.unlink()

    print("\nAll done!")

if __name__ == "__main__":
    setup_and_run()
