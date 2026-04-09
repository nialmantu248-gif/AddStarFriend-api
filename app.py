import requests
import AddStarFriend_pb2
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad

# --- USER CONFIGURATION ---
CONFIG = {
    "JWT_TOKEN": "PASTE_YOUR_TOKEN_HERE",
    "ADDEE": 123456789, # THE UID OF THE FRIEND YOU WANT TO MARK AS A STAR ⭐
    "BASE_URL": "https://clientbp.ggwhitehawk.com/AddStarFriend" # CHANGE URL BASED ON YOUR ACCOUNT REGION FROM (ServerURL.txt)
}

# --- AES CONFIGURATION ---
KEY = bytes([89, 103, 38, 116, 99, 37, 68, 69, 117, 104, 54, 37, 90, 99, 94, 56])
IV  = bytes([54, 111, 121, 90, 68, 114, 50, 50, 69, 51, 121, 99, 104, 106, 77, 37])

def encrypt_payload(data):
    cipher = AES.new(KEY, AES.MODE_CBC, IV)
    return cipher.encrypt(pad(data, AES.block_size))

def decrypt_payload(data):
    cipher = AES.new(KEY, AES.MODE_CBC, IV)
    return unpad(cipher.decrypt(data), AES.block_size)

def send_request():
    # 1. Prepare Protobuf Message
    req = AddStarFriend_pb2.CSAddStarFriendReq()
    req.addee = CONFIG["ADDEE"]

    serialized_data = req.SerializeToString()

    # 2. Encrypt Payload
    encrypted_data = encrypt_payload(serialized_data)

    # 3. Setup Headers
    headers = {
        "X-GA": "v1 1",
        "Content-Type": "application/octet-stream",
        "Authorization": f"Bearer {CONFIG['JWT_TOKEN']}",
        "ReleaseVersion": "OB53",
        "User-Agent": "UnityPlayer/2022.3.47f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)"
    }

    # 4. Send Request
    print(f"[*] Sending request to {CONFIG['BASE_URL']}...")

    try:
        response = requests.post(
            CONFIG["BASE_URL"],
            data=encrypted_data,
            headers=headers,
            verify=False
        )

        if response.status_code == 200:
            print(f"✅ Your friend {CONFIG['ADDEE']} is successfully starred ⭐")

            if response.content:
                try:
                    decrypted_res = decrypt_payload(response.content)
                    print(f"📦 Decrypted Response (Hex): {decrypted_res.hex()}")
                except:
                    print("⚠️ Response received but decryption failed.")

        else:
            print(f"❌ Failed to star your friend {CONFIG['ADDEE']}!")
            print(f"❌ Status: {response.status_code}")
            print(f"❌ Response Content: {response.text}")

    except Exception as e:
        print(f"⚠️ An error occurred while starring your friend {CONFIG['ADDEE']}: {e}")

if __name__ == "__main__":
    send_request()