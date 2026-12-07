# 🔐 Python Password Manager

A small **console password manager** written in Python.
Every entry (service, account, password) is stored in a single encrypted file, protected by a **master password**.

---

## 🚀 Features

✅ A real master password: nothing can be read without it
✅ Add entries made of service, account and password
✅ View the list with hidden passwords and reveal one at a time
✅ Delete an entry by its number, with confirmation
✅ Wrong master password, damaged or modified files are detected
✅ Logic separated from the console (`vault.py`), so it can be reused (for example by a graphical interface) and is covered by tests

---

## 🔒 How it is protected

- The key is **never saved**: it is derived from the master password with [scrypt](https://cryptography.io/en/latest/hazmat/primitives/key-derivation-functions/#cryptography.hazmat.primitives.kdf.scrypt.Scrypt) and a random salt.
- The whole content is encrypted with [Fernet](https://cryptography.io/en/latest/fernet/), which also detects any change to the file.
- The file `vault.json` shows no service, account or password in clear text, and is readable only by your user.
- ⚠️ If you forget the master password there is **no way to recover** the data.
- This is a learning project: for real passwords use a well-known, audited password manager.

---

## 📂 Project Structure

- **main.py** – Console interface
- **vault.py** – Encryption, storage and deletion logic (no `input`/`print`)
- **test_vault.py** – Automated tests
- **vault.json** – (Auto-generated, not in the repository) your encrypted vault

---

## ⚙️ Requirements

- Python 3.8+
- cryptography library: `pip install cryptography`

---

## 💡 Getting Started

1. Clone this repository: `git clone https://github.com/LinariLuca/Password_Management.git`
2. `cd Password_Management`
3. `python main.py` (the first run asks you to choose a master password)

To run the tests: `python -m unittest -v`

---

## 📌 Future work / possible improvements

1. A graphical interface to try it without the console
2. A password generator and a strength check
3. Export / import of the vault

---

## 📬 Contact & Collaboration

For questions, suggestions, or collaborations on this or **other larger projects**, feel free to reach out:

📧 **luca.linari@gmail.com**
