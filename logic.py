from cryptography.fernet import Fernet

def generate_key():
    """توليد مفتاح تشفير جديد"""
    return Fernet.generate_key()

def encrypt_file(file_data, key):
    """تشفير بيانات الملف باستخدام المفتاح"""
    f = Fernet(key)
    return f.encrypt(file_data)

def decrypt_file(encrypted_data, key):
    """فك تشفير البيانات باستخدام المفتاح الصحيح"""
    f = Fernet(key)
    return f.decrypt(encrypted_data)