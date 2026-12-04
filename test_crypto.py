import unittest
from crypto import encrypt, decrypt, stream_xor

class TestXOR(unittest.TestCase):
    key = bytes(range(32))
    def test_roundtrip(self):
        for text in ['', 'Makan pagi habis.', '日本語', 'a'*1000]:
            nonce, cipher = encrypt(text, self.key)
            self.assertEqual(decrypt(nonce, cipher, self.key), text)
    def test_nonce(self):
        n1, c1 = encrypt('Catatan sama', self.key)
        n2, c2 = encrypt('Catatan sama', self.key)
        self.assertNotEqual(n1, n2)
        self.assertNotEqual(c1, c2)
    def test_xor(self):
        data = b'abc'
        nonce = bytes(16)
        self.assertEqual(stream_xor(stream_xor(data, self.key, nonce), self.key, nonce), data)

if __name__ == '__main__':
    unittest.main()
