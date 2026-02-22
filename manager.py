import json
import os
import getpass
from base64 import urlsafe_b64encode
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from typing import Dict, Optional

# --- Configuration ---
STORAGE_FILE = 'passwords.enc'
ENCODING = 'utf-8'

def derive_key(master_pwd: str, salt: bytes) -> bytes:
    """Derive a secure key from a master password and salt using PBKDF2."""
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100000,
    )
    return urlsafe_b64encode(kdf.derive(master_pwd.encode(ENCODING)))

def authenticate_and_get_cipher() -> Optional[Fernet]:
    """Prompts for master password, authenticates, and returns a Fernet cipher."""
    if not os.path.exists('master.key'):
        setup_master_password()

    with open('master.key', 'rb') as f:
        salt = f.read()

    master_pwd = getpass.getpass("Enter master password: ")
    key = derive_key(master_pwd, salt)
    return Fernet(key)

def setup_master_password():
    """Initial setup to create a salt and store it."""
    salt = os.urandom(16)
    with open('master.key', 'wb') as f:
        f.write(salt)
    print("Master key generated and stored securely.")

def load_passwords(cipher: Fernet) -> Dict:
    """Loads and decrypts the password database."""
    if not os.path.exists(STORAGE_FILE):
        return {}

    with open(STORAGE_FILE, 'rb') as f:
        encrypted_data = f.read()

    decrypted_data = cipher.decrypt(encrypted_data).decode(ENCODING)
    return json.loads(decrypted_data)

def save_passwords(cipher: Fernet, data: Dict):
    """Encrypts and saves the password database."""
    encrypted_data = cipher.encrypt(json.dumps(data).encode(ENCODING))
    with open(STORAGE_FILE, 'wb') as f:
        f.write(encrypted_data)
    print("Passwords saved successfully.")

def add_password(data: Dict, service: str, username: str, password: str):
    """Adds a new entry to the in-memory dictionary."""
    data[service] = {"username": username, "password": password}
    print(f"Added password for {service}.")

def get_password(data: Dict, service: str):
    """Retrieves and displays a specific password."""
    entry = data.get(service)
    if entry:
        print(f"Service: {service}")
        print(f"Username: {entry['username']}")
        print(f"Password: {entry['password']}")
    else:
        print(f"No entry found for '{service}'.")

def delete_password(data: Dict, service: str):
    """Deletes an entry from the in-memory dictionary."""
    if service in data:
        del data[service]
        print(f"Deleted entry for {service}.")
    else:
        print(f"No entry found for '{service}'.")

def main():
    cipher = authenticate_and_get_cipher()
    if not cipher:
        return

    passwords_db = load_passwords(cipher)

    while True:
        print("\nMenu:")
        print("1. Add Password")
        print("2. Retrieve Password")
        print("3. Delete Password")
        print("4. Exit and Save")
        choice = input("Choose an option: ")

        if choice == '1':
            service = input("Enter service name: ")
            username = input("Enter username: ")
            password = getpass.getpass("Enter password: ")
            add_password(passwords_db, service, username, password)
        elif choice == '2':
            service = input("Enter service name to retrieve: ")
            get_password(passwords_db, service)
        elif choice == '3':
            service = input("Enter service name to delete: ")
            delete_password(passwords_db, service)
        elif choice == '4':
            save_passwords(cipher, passwords_db)
            break
        else:
            print("Invalid choice.")

if __name__ == "__main__":
    main()
