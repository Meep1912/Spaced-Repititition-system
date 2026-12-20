import hashlib
import os
import shutil
from PIL import Image , ImageTk

BASE_DIR = os.path.dirname(os.path.abspath(__file__)) # path to where media.py is
MEDIA_DIR = os.path.join(BASE_DIR, "Data_Files", "media")  # path to where media files are held


def find_media(name):
    path = os.path.join(MEDIA_DIR, name) # get path using the media name and media directory path
    image = Image.open(path) # open the file as an image 
    image = ImageTk.PhotoImage(image) # connect it to tkinter
    return image # return tkinter image

def import_media(source_path):
    with Image.open(source_path) as img:
        img.verify()

    os.makedirs(MEDIA_DIR, exist_ok=True) # make a media directory if it doesnt already exist

    with open(source_path, "rb") as f:
        digest = hashlib.sha256(f.read()).hexdigest()[:16] # create an ID for the image by hashing it

    ext = os.path.splitext(source_path)[1].lower()   # find the file ending i.e. png/jpg
    name = digest + ext # combine the ID with the  file ending
    dest = os.path.join(MEDIA_DIR, name) # create final destination by combining media directory path and image name

    if not os.path.exists(dest): # if the image doesnt already exist
        shutil.copy2(source_path, dest) # copy the image from where it is on the computer to the media folder

    return name # return the name the image is saved as