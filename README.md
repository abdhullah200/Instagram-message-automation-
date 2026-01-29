# Instagram Automation Messenger

This script automatically sends a "Hi" message to your friend on Instagram at 8:30 AM daily and stores all message data in an Excel sheet.

## ⚠️ Important Notes

- Instagram automation may violate Instagram's Terms of Service. Use at your own risk.
- Instagram may require additional verification (2FA, challenge) when logging in.
- Keep your credentials secure and never share them.

## 📋 Prerequisites

- Python 3.7 or higher
- Instagram account credentials
- Your friend's Instagram username

## 🚀 Setup Instructions

1. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Create a `.env` file:**
   - Copy `.env.example` to `.env`
   - Fill in your Instagram credentials and friend's username:
     ```
     INSTAGRAM_USERNAME=your_username
     INSTAGRAM_PASSWORD=your_password
     FRIEND_USERNAME=friend_username
     ```

3. **Test it first:**
   ```bash
   python test_message.py
   ```

4. **Run the scheduler:**
   ```bash
   python instagram_messenger.py
   ```

5. **To unsend a message (if sent to wrong user):**
   ```bash
   python unsend_message.py
   ```

## 📊 Features

- ✅ Automatic login with session persistence
- ✅ Scheduled daily message at 8:30 AM
- ✅ Excel logging of all messages (sent/failed/unsent)
- ✅ **Unsend messages** sent to wrong users
- ✅ Error handling and retry logic
- ✅ Session management (saves login session)

## 📁 Output

The script creates `instagram_messages.xlsx` with the following columns:
- **timestamp**: When the message was sent
- **recipient**: Friend's username
- **message**: Message content
- **status**: Sent, failed, or unsent
- **thread_id**: Instagram thread ID
- **message_id**: Unique message ID (for unsending)

## 🗑️ Unsend Messages

If you accidentally sent a message to the wrong user, you can unsend it:

```bash
python unsend_message.py
```

This will:
1. Show your recent messages
2. Let you select a message by Message ID
3. Unsend the message from Instagram
4. Update the Excel file to mark it as "unsent"

## ⚙️ Customization

To change the scheduled time, modify the time in `instagram_messenger.py`:
```python
messenger.start_scheduler("08:30")  # Change to your desired time (24-hour format)
```

## 🔒 Security

- Never commit your `.env` file to version control
- The `.env` file is already in `.gitignore`
- Session data is stored locally in `session.json`

## 🛠️ Troubleshooting

- **Login issues**: Instagram may require manual verification. Complete any challenges that appear.
- **Message fails**: Check if the friend's username is correct and you're following each other.
- **Scheduler not working**: Make sure the script is running continuously (don't close the terminal).

