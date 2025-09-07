import requests
import os
import hashlib

IP = "0.0.0.0"
PORT = 80
BASE_URL = f"http://{IP}:{PORT}"

def generate_md5(file):
    with open(file, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()

def main():
    while True:
        print("1. POST")
        print("2. GET")
        print("3. PATCH")
        print("4. Leave")

        choice = input("Option: ").strip()

        if choice == "1":
            filepath = input("Enter filename: ").strip()

            if not os.path.isfile(filepath):
                print("File not found!")
                continue
            
            filename = os.path.basename(filepath)
            sizeBytes = os.path.getsize(filepath)
            md5 = generate_md5(filepath)

            payload = {
                "file" : filepath,
                "sizeBytes" : sizeBytes,
                "md5" : md5
            }

            URL = f'{BASE_URL}/transfer'
            try:
                response = requests.post(URL, json=payload)
                if response.status_code == 200:
                    print(f"File '{filename}' sent! Transfer ID: {response.text}")
                else:
                    print(f"Error : {response.status_code}")
            except Exception as e:
                print(f"Error: {e}")
        
        elif choice == "2":
            URL = f'{BASE_URL}/stats'
            try:
                response = requests.get(URL)
                print(response.text)
            except Exception as e:
                print(f"Error: {e}")

        elif choice == "3":
            t_id = input("Write a valid transfer-id: ").strip()
            URL = f'{BASE_URL}/transfer/{t_id}'
            try:
                response = requests.patch(URL)
                print(response)
            except Exception as e:
                print(f"Error: {e}")

        elif choice == 4:
            print("Leaving..")
            break

        else:
            print("Invalid Option")

if __name__ == "__main__":
    main()