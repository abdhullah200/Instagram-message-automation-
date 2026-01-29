"""
Utility script to unsend messages sent to the wrong user
"""
import os
import pandas as pd
from instagram_messenger import InstagramMessenger
from dotenv import load_dotenv

load_dotenv()

def main():
    messenger = InstagramMessenger()
    
    # Login first
    print("🔐 Logging in to Instagram...")
    if not messenger.login():
        print("\n⚠ Please check your credentials in .env file")
        return
    
    # Show recent messages
    print("\n" + "="*80)
    recent_messages = messenger.list_recent_messages(limit=20)
    
    if recent_messages is None or recent_messages.empty:
        print("\n⚠ No messages available to unsend.")
        return
    
    # Interactive menu
    print("\n" + "="*80)
    print("🗑️  UNSEND MESSAGE MENU")
    print("="*80)
    
    while True:
        print("\nOptions:")
        print("1. Unsend a message by Message ID")
        print("2. View recent messages again")
        print("3. Exit")
        
        choice = input("\nEnter your choice (1-3): ").strip()
        
        if choice == '1':
            message_id = input("\nEnter the Message ID to unsend: ").strip()
            
            if not message_id:
                print("⚠ Message ID cannot be empty.")
                continue
            
            # Verify message exists
            if os.path.exists(messenger.excel_file):
                df = pd.read_excel(messenger.excel_file)
                matching = df[df['message_id'] == message_id]
                
                if matching.empty:
                    print(f"✗ Message ID '{message_id}' not found in records.")
                    continue
                
                msg_info = matching.iloc[0]
                print(f"\n📋 Message Details:")
                print(f"  To: {msg_info['recipient']}")
                print(f"  Message: {msg_info['message']}")
                print(f"  Sent at: {msg_info['timestamp']}")
                print(f"  Status: {msg_info['status']}")
                
                if msg_info['status'] == 'unsent':
                    print("\n⚠ This message has already been unsent.")
                    continue
                
                confirm = input(f"\n⚠ Are you sure you want to unsend this message? (yes/no): ").strip().lower()
                
                if confirm in ['yes', 'y']:
                    thread_id = msg_info.get('thread_id', 'N/A')
                    messenger.unsend_message(message_id, thread_id if thread_id != 'N/A' else None)
                else:
                    print("❌ Unsend cancelled.")
            else:
                print("⚠ Excel file not found.")
        
        elif choice == '2':
            print("\n" + "="*80)
            messenger.list_recent_messages(limit=20)
        
        elif choice == '3':
            print("\n👋 Goodbye!")
            break
        
        else:
            print("⚠ Invalid choice. Please enter 1, 2, or 3.")

if __name__ == "__main__":
    main()

