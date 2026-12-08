"""
Console password manager.

The user can:
- Add a password (service, account, password)
- View the saved entries and reveal one password at a time
- Delete an entry by its number
"""

import getpass

from vault import Vault, WrongPassword, VaultError

MAX_ATTEMPTS = 3


def open_vault():
    """Create the vault on first run, otherwise ask for the master password. Returns None if it fails."""
    vault = Vault()
    if not vault.exists():
        print("No vault found: let's create one.")
        while True:
            password = getpass.getpass("Choose a master password (at least 12 characters) ==> ")
            if password != getpass.getpass("Repeat it ==> "):
                print("The two passwords are different, try again")
                continue
            try:
                vault.create(password)
                return vault
            except ValueError as error:
                print(error)
    for _ in range(MAX_ATTEMPTS):
        try:
            vault.unlock(getpass.getpass("Master password ==> "))
            return vault
        except WrongPassword:
            print("Wrong master password")
    print("Too many wrong attempts")
    return None


def show_list(vault):
    for number, entry in enumerate(vault.entries, start=1):
        print(f"{number}) {entry['service']} | {entry['account']} | ********")


def ask_number(vault, question):
    """Ask for an entry number; return its 0-based index, or None if the user presses Enter or types something invalid."""
    answer = input(question).strip()
    if answer.isdigit() and 1 <= int(answer) <= len(vault.entries):
        return int(answer) - 1
    if answer:
        print("That number does not exist")
    return None


def main():
    try:
        vault = open_vault()
    except VaultError as error:
        print(error)
        return
    if vault is None:
        return

    while True:
        answer = input("What do you want to do? Add / View / Delete (q to exit) ==> ").strip().lower()
        if answer == "add":
            try:
                vault.add(input("Service (e.g. Gmail) ==> "), input("Account / username ==> "),
                          getpass.getpass("Password ==> "))
                print("Saved")
            except ValueError as error:
                print(error)
        elif answer in ("view", "delete"):
            if not vault.entries:
                print("The vault is empty")
                continue
            show_list(vault)
            if answer == "view":
                index = ask_number(vault, "Number of the password to show (Enter to go back) ==> ")
                if index is not None:
                    print("Password:", vault.entries[index]["password"])
            else:
                index = ask_number(vault, "Number of the entry to delete (Enter to go back) ==> ")
                if index is not None and input("Delete it for good? y/n ==> ").strip().lower() == "y":
                    vault.delete(index)
                    print("Deleted")
        elif answer == "q":
            return
        else:
            print("Please write Add / View / Delete / q")


if __name__ == "__main__":
    main()
