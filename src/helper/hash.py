import bcrypt
import logging
from typing import Optional
from pydantic_settings import BaseSettings
from src.config import Config

# PasswordHasher helper class
class PasswordHasher:
    def __init__(self):
        self.config = Config 
        self.logger = self._setup_logger()

    def _setup_logger(self):
        """Setup logger for error handling."""
        logger = logging.getLogger("PasswordHasher")
        logger.setLevel(self.config.LOG_LEVEL.upper())
        handler = logging.StreamHandler()
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        return logger

    def hash_password(self, plain_password: str) -> str:
        """
        Hash the password using bcrypt with salt.
        :param plain_password: The plain-text password to be hashed.
        :return: The hashed password.
        """
        try:
            if not plain_password:
                raise ValueError("Password cannot be empty.")

            # Generate salt and hash password
            salt = bcrypt.gensalt(rounds=self.config.BCRYPT_SALT_ROUND)
            hashed_password = bcrypt.hashpw(plain_password.encode('utf-8'), salt)

            return hashed_password.decode('utf-8')
        except Exception as e:
            self.logger.error(f"Error in hashing password: {e}")
            raise

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """
        Verify if the provided password matches the hashed password.
        :param plain_password: The plain-text password to verify.
        :param hashed_password: The hashed password to compare with.
        :return: True if password matches, otherwise False.
        """
        try:
            if not plain_password or not hashed_password:
                raise ValueError("Both password and hashed password are required.")

            # Check if the passwords match
            return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))
        except Exception as e:
            self.logger.error(f"Error in verifying password: {e}")
            raise

    def change_password(self, plain_password: str, new_plain_password: str) -> str:
        """
        Change password by hashing a new one.
        :param plain_password: Old plain-text password (for validation)
        :param new_plain_password: New plain-text password to hash.
        :return: The new hashed password.
        """
        try:
            # Verify the old password if necessary (you can customize this part)
            if not self.verify_password(plain_password, new_plain_password):
                raise ValueError("Old password doesn't match.")
            
            # Hash new password
            return self.hash_password(new_plain_password)
        except Exception as e:
            self.logger.error(f"Error in changing password: {e}")
            raise
