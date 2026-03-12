import requests
import os
import hmac
import hashlib
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

SERVER="http://127.0.0.1:5000"
KEY_FILE="key.key"

CHUNK_SIZE=1024*1024

# Load key
def load_key():
    with open(KEY_FILE,"rb") as f:
        return f.read()

key=load_key()

def encrypt(data):

    aes=AESGCM(key)
    nonce=os.urandom(12)

    encrypted=aes.encrypt(nonce,data,None)

    return nonce+encrypted


def upload_file():

    path=input("Enter file path: ")

    if not os.path.exists(path):
        print("File not found")
        return

    filename=os.path.basename(path)

    with open(path,"rb") as f:

        while True:

            chunk=f.read(CHUNK_SIZE)

            if not chunk:
                break

            encrypted=encrypt(chunk)

            digest=hmac.new(key,encrypted,hashlib.sha256).hexdigest()

            files={"chunk":encrypted}

            data={"filename":filename,"hmac":digest}

            r=requests.post(SERVER+"/upload",files=files,data=data)

            print(r.json())


def download_file():

    name=input("Enter filename: ")

    r=requests.get(SERVER+"/download/"+name)

    if r.status_code!=200:
        print("Download error")
        return

    encrypted=r.content

    nonce=encrypted[:12]
    ciphertext=encrypted[12:]

    aes=AESGCM(key)

    decrypted=aes.decrypt(nonce,ciphertext,None)

    save="downloaded_"+name

    with open(save,"wb") as f:
        f.write(decrypted)

    print("File downloaded:",save)


def menu():

    while True:

        print("\nSecure File Transfer")
        print("1 Upload File")
        print("2 Download File")
        print("3 Exit")

        c=input("Choice: ")

        if c=="1":
            upload_file()

        elif c=="2":
            download_file()

        elif c=="3":
            break

        else:
            print("Invalid")

menu()