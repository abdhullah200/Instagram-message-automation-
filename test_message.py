"""
Test script to send a message immediately (for testing purposes)
"""
import os
from instagram_messenger import InstagramMessenger
from dotenv import load_dotenv

load_dotenv()

def main():
    messenger = InstagramMessenger()
    
    # Login
    if not messenger.login():
        print("\n⚠ Please check your credentials in .env file")
        return
    
    # Get friend username
    friend_username = os.getenv('FRIEND_USERNAME', '')
    
    if not friend_username:
        print("⚠ Please set FRIEND_USERNAME in .env file")
        return
    
    # Send test message
    print(f"\n📤 Sending test message to {friend_username}...")
    messenger.send_message(friend_username, "Hi")
    print("\n✓ Test complete! Check instagram_messages.xlsx for the log.")

if __name__ == "__main__":
    main()

