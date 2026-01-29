import os
import time
from datetime import datetime
from instagrapi import Client
from instagrapi.exceptions import LoginRequired, ChallengeRequired
import pandas as pd
from dotenv import load_dotenv
import schedule

# Load environment variables
load_dotenv()

class InstagramMessenger:
    def __init__(self):
        self.client = Client()
        self.username = os.getenv('INSTAGRAM_USERNAME')
        self.password = os.getenv('INSTAGRAM_PASSWORD')
        self.friend_username = os.getenv('FRIEND_USERNAME', '')
        self.excel_file = 'instagram_messages.xlsx'
        
    def login(self):
        """Login to Instagram account"""
        try:
            # Try to load session if exists
            if os.path.exists('session.json'):
                self.client.load_settings('session.json')
            
            self.client.login(self.username, self.password)
            
            # Save session for future use
            self.client.dump_settings('session.json')
            print(f"✓ Successfully logged in as {self.username}")
            return True
        except ChallengeRequired:
            print("⚠ Challenge required. Please complete the challenge manually.")
            return False
        except LoginRequired:
            print("⚠ Login required. Please check your credentials.")
            return False
        except Exception as e:
            print(f"✗ Login error: {str(e)}")
            return False
    
    def send_message(self, recipient_username, message="Hi"):
        """Send a message to a user"""
        try:
            # Get user ID from username
            user_id = self.client.user_id_from_username(recipient_username)
            
            # Send direct message
            thread = self.client.direct_send(message, [user_id])
            
            # Extract message ID from thread
            message_id = None
            if 'items' in thread and len(thread['items']) > 0:
                message_id = thread['items'][0].get('item_id', 'N/A')
            elif 'thread_id' in thread:
                # Try to get the latest message ID from the thread
                try:
                    thread_id = thread['thread_id']
                    thread_info = self.client.direct_thread(thread_id)
                    if thread_info.get('items') and len(thread_info['items']) > 0:
                        message_id = thread_info['items'][0].get('item_id', 'N/A')
                except:
                    message_id = 'N/A'
            
            # Log the message
            message_data = {
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'recipient': recipient_username,
                'message': message,
                'status': 'sent',
                'thread_id': thread.get('thread_id', 'N/A'),
                'message_id': message_id if message_id else 'N/A'
            }
            
            self.save_to_excel(message_data)
            print(f"✓ Message sent to {recipient_username}: '{message}'")
            print(f"  Message ID: {message_id if message_id else 'N/A'}")
            return message_id if message_id else True
            
        except Exception as e:
            # Log failed message
            message_data = {
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'recipient': recipient_username,
                'message': message,
                'status': f'failed: {str(e)}',
                'thread_id': 'N/A',
                'message_id': 'N/A'
            }
            self.save_to_excel(message_data)
            print(f"✗ Failed to send message to {recipient_username}: {str(e)}")
            return False
    
    def save_to_excel(self, data):
        """Save message data to Excel file"""
        try:
            # Check if file exists
            if os.path.exists(self.excel_file):
                # Read existing data
                df = pd.read_excel(self.excel_file)
                # Append new data
                df = pd.concat([df, pd.DataFrame([data])], ignore_index=True)
            else:
                # Create new DataFrame
                df = pd.DataFrame([data])
            
            # Save to Excel
            df.to_excel(self.excel_file, index=False)
            print(f"✓ Data saved to {self.excel_file}")
            
        except Exception as e:
            print(f"✗ Error saving to Excel: {str(e)}")
    
    def unsend_message(self, message_id, thread_id=None):
        """Unsend (delete) a message that was sent to the wrong user"""
        try:
            if not self.client.user_id:
                print("⚠ Not logged in. Attempting to login...")
                if not self.login():
                    print("✗ Failed to login.")
                    return False
            
            # Try to find thread_id from Excel if not provided
            if not thread_id or thread_id == 'N/A':
                if os.path.exists(self.excel_file):
                    df = pd.read_excel(self.excel_file)
                    matching_row = df[df['message_id'] == message_id]
                    if not matching_row.empty:
                        thread_id = matching_row.iloc[0]['thread_id']
                    else:
                        print("✗ Message ID not found in records.")
                        return False
                else:
                    print("✗ Excel file not found. Cannot unsend message.")
                    return False
            
            if thread_id == 'N/A':
                print("✗ Thread ID not found. Cannot unsend message.")
                return False
            
            # Try different methods to unsend the message
            result = None
            try:
                # Method 1: direct_thread_delete_item (most common)
                result = self.client.direct_thread_delete_item(thread_id, message_id)
            except AttributeError:
                try:
                    # Method 2: direct_unsend (alternative)
                    result = self.client.direct_unsend(thread_id, message_id)
                except AttributeError:
                    try:
                        # Method 3: direct_delete_item
                        result = self.client.direct_delete_item(thread_id, message_id)
                    except Exception as e2:
                        print(f"✗ Unsend method not available. Error: {str(e2)}")
                        print("⚠ Note: The instagrapi version may not support unsending messages.")
                        return False
            
            # Update Excel record
            if os.path.exists(self.excel_file):
                df = pd.read_excel(self.excel_file)
                df.loc[df['message_id'] == message_id, 'status'] = 'unsent'
                df.to_excel(self.excel_file, index=False)
            
            print(f"✓ Message {message_id} has been unsent successfully")
            return True
            
        except Exception as e:
            print(f"✗ Failed to unsend message: {str(e)}")
            print("⚠ Note: Instagram may have restrictions on unsending messages.")
            return False
    
    def list_recent_messages(self, limit=10):
        """List recent messages from Excel file"""
        try:
            if not os.path.exists(self.excel_file):
                print("⚠ No messages found. Excel file doesn't exist.")
                return None
            
            df = pd.read_excel(self.excel_file)
            
            # Filter only sent messages (not failed or unsent)
            sent_messages = df[df['status'] == 'sent'].copy()
            
            if sent_messages.empty:
                print("⚠ No sent messages found.")
                return None
            
            # Sort by timestamp (most recent first)
            sent_messages = sent_messages.sort_values('timestamp', ascending=False)
            
            # Limit results
            recent = sent_messages.head(limit)
            
            print(f"\n📋 Recent Messages (showing last {min(limit, len(recent))}):")
            print("-" * 80)
            for idx, row in recent.iterrows():
                print(f"\n[{row['timestamp']}]")
                print(f"  To: {row['recipient']}")
                print(f"  Message: {row['message']}")
                print(f"  Message ID: {row.get('message_id', 'N/A')}")
                print(f"  Thread ID: {row.get('thread_id', 'N/A')}")
            
            print("\n" + "-" * 80)
            return recent
            
        except Exception as e:
            print(f"✗ Error reading messages: {str(e)}")
            return None
    
    def scheduled_message(self):
        """Function to be called at scheduled time"""
        print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Running scheduled message...")
        
        if not self.client.user_id:
            print("⚠ Not logged in. Attempting to login...")
            if not self.login():
                print("✗ Failed to login. Skipping message.")
                return
        
        if self.friend_username:
            self.send_message(self.friend_username, "Hi")
        else:
            print("⚠ Friend username not set. Please set FRIEND_USERNAME in .env file")
    
    def start_scheduler(self, time_str="08:30"):
        """Start the scheduler to send message at specified time"""
        print(f"📅 Scheduler started. Message will be sent daily at {time_str}")
        print(f"👤 Friend username: {self.friend_username}")
        print(f"📝 Message: 'Hi'")
        print(f"💾 Excel file: {self.excel_file}")
        print("\n⏳ Waiting for scheduled time... (Press Ctrl+C to stop)")
        
        # Schedule the message
        schedule.every().day.at(time_str).do(self.scheduled_message)
        
        # Keep the script running
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute

def main():
    messenger = InstagramMessenger()
    
    # Login first
    if not messenger.login():
        print("\n⚠ Please check your credentials in .env file")
        return
    
    # Start scheduler for 8:30 AM
    messenger.start_scheduler("08:30")

if __name__ == "__main__":
    main()

