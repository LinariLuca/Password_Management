import json
import os
import tempfile
import unittest

from vault import CorruptedVault, Vault, WrongPassword


class VaultTest(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.folder.name, "vault.json")

    def tearDown(self):
        self.folder.cleanup()

    def new_vault(self, password="correct horse"):
        vault = Vault(self.path)
        vault.create(password)
        return vault

    def test_entries_survive_closing_and_reopening(self):
        self.new_vault().add("Gmail", "luca", "s3cret!")
        reopened = Vault(self.path)
        reopened.unlock("correct horse")
        self.assertEqual(reopened.entries, [{"service": "Gmail", "account": "luca", "password": "s3cret!"}])

    def test_wrong_master_password_is_rejected(self):
        self.new_vault()
        with self.assertRaises(WrongPassword):
            Vault(self.path).unlock("not the password")

    def test_nothing_is_readable_in_the_file(self):
        self.new_vault().add("Gmail", "luca", "s3cret!")
        with open(self.path, encoding="utf-8") as f:
            text = f.read()
        for secret in ("Gmail", "luca", "s3cret!", "correct horse"):
            self.assertNotIn(secret, text)

    def test_delete_removes_only_the_chosen_entry(self):
        vault = self.new_vault()
        vault.add("A", "a", "1")
        vault.add("B", "b", "2")
        vault.delete(0)
        reopened = Vault(self.path)
        reopened.unlock("correct horse")
        self.assertEqual([e["service"] for e in reopened.entries], ["B"])

    def test_delete_with_a_missing_number_fails_without_changes(self):
        vault = self.new_vault()
        vault.add("A", "a", "1")
        with self.assertRaises(IndexError):
            vault.delete(5)
        self.assertEqual(len(vault.entries), 1)

    def test_master_password_limit_is_exactly_12_characters(self):
        with self.assertRaises(ValueError):
            Vault(self.path).create("a" * 11)
        self.assertFalse(os.path.exists(self.path))      # a refused password creates nothing
        Vault(self.path).create("a" * 12)
        self.assertTrue(os.path.exists(self.path))

    @unittest.skipIf(os.name == "nt", "file permissions work differently on Windows")
    def test_vault_file_is_private_and_no_temporary_copy_is_left(self):
        vault = self.new_vault()
        vault.add("Gmail", "luca", "s3cret!")
        self.assertEqual(os.stat(self.path).st_mode & 0o777, 0o600)
        self.assertEqual(os.listdir(self.folder.name), ["vault.json"])

    def test_short_master_password_and_empty_fields_are_refused(self):
        with self.assertRaises(ValueError):
            Vault(self.path).create("short")
        vault = self.new_vault()
        with self.assertRaises(ValueError):
            vault.add("", "luca", "x")
        with self.assertRaises(ValueError):
            vault.add("Gmail", "luca", "")

    def test_a_tampered_or_broken_file_is_detected(self):
        self.new_vault().add("A", "a", "1")
        with open(self.path, encoding="utf-8") as f:
            content = json.load(f)
        content["data"] = content["data"][:-4] + "AAAA"
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(content, f)
        with self.assertRaises(WrongPassword):
            Vault(self.path).unlock("correct horse")
        with open(self.path, "w", encoding="utf-8") as f:
            f.write("not json")
        with self.assertRaises(CorruptedVault):
            Vault(self.path).unlock("correct horse")

    def test_two_vaults_with_the_same_password_have_different_salts(self):
        self.new_vault()
        other = Vault(os.path.join(self.folder.name, "other.json"))
        other.create("correct horse")
        with open(self.path) as a, open(other.path) as b:
            self.assertNotEqual(json.load(a)["salt"], json.load(b)["salt"])


if __name__ == "__main__":
    unittest.main()
