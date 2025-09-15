import os
import requests
from urllib.parse import urlparse, unquote
from pathlib import Path
import mimetypes

def download_image():
    # Prompt user for URL
    url = input("Please enter the URL of the image to download: ").strip()
    
    if not url:
        print("Error: No URL provided.")
        return
    
    # Create directory if it doesn't exist
    directory = "Fetched_Images"
    try:
        os.makedirs(directory, exist_ok=True)
        print(f"Directory '{directory}' is ready.")
    except OSError as e:
        print(f"Error: Could not create directory '{directory}': {e}")
        return
    
    # Extract filename from URL or generate one
    try:
        parsed_url = urlparse(url)
        path = unquote(parsed_url.path)  # Handle URL-encoded characters
        
        # Try to get filename from URL path
        if path and '/' in path:
            filename = path.split('/')[-1]
        else:
            filename = "downloaded_image"
        
        # If no extension, we'll try to determine it from content type
        if '.' not in filename:
            # Make a HEAD request first to check content type
            try:
                response = requests.head(url, timeout=10, allow_redirects=True)
                response.raise_for_status()
                
                content_type = response.headers.get('content-type', '')
                if content_type.startswith('image/'):
                    extension = content_type.split('/')[-1]
                    if extension == 'jpeg':
                        extension = 'jpg'
                    filename = f"{filename}.{extension}"
                else:
                    filename = f"{filename}.jpg"  # default fallback
            except:
                filename = f"{filename}.jpg"  # default fallback if HEAD fails
        
    except Exception as e:
        print(f"Error parsing URL: {e}")
        filename = "downloaded_image.jpg"
    
    # Ensure filename is safe and unique
    safe_filename = "".join(c for c in filename if c.isalnum() or c in (' ', '-', '_', '.')).rstrip()
    if not safe_filename:
        safe_filename = "downloaded_image.jpg"
    
    filepath = os.path.join(directory, safe_filename)
    
    # Check if file already exists and make unique if needed
    counter = 1
    base, ext = os.path.splitext(safe_filename)
    while os.path.exists(filepath):
        safe_filename = f"{base}_{counter}{ext}"
        filepath = os.path.join(directory, safe_filename)
        counter += 1
    
    # Download the image
    print(f"Downloading image from {url}...")
    
    try:
        response = requests.get(url, stream=True, timeout=30)
        response.raise_for_status()  # Raise an exception for bad status codes
        
        # Verify it's actually an image
        content_type = response.headers.get('content-type', '')
        if not content_type.startswith('image/'):
            print("Warning: The URL does not appear to point to an image file.")
            proceed = input("Do you want to continue downloading anyway? (y/n): ").lower()
            if proceed != 'y':
                print("Download cancelled.")
                return
        
        # Save the image
        with open(filepath, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        print(f"Successfully downloaded: {safe_filename}")
        print(f"Image saved to: {os.path.abspath(filepath)}")
        
    except requests.exceptions.RequestException as e:
        print(f"Error downloading image: {e}")
        # Clean up empty file if it was created
        if os.path.exists(filepath) and os.path.getsize(filepath) == 0:
            os.remove(filepath)
    except Exception as e:
        print(f"Unexpected error: {e}")
        # Clean up empty file if it was created
        if os.path.exists(filepath) and os.path.getsize(filepath) == 0:
            os.remove(filepath)

if __name__ == "__main__":
    print("Image Downloader")
    print("================")
    download_image()