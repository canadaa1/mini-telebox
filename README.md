# Mini Telebox 🌸

A beautiful, minimal CLI tool for managing your Telegram account.

```
     *          MINI TELEBOX          *
    /|\         ───────────────        /|\
   / | \     Telegram Account Manager   / | \
     |                                  |
```

## Features

| Option | Description |
|--------|-------------|
| **1** | 📊 View Account Info - Shows account details, dialog stats, active sessions |
| **2** | 👥 Mass Leave Groups - Leave all groups with safety confirmations |
| **3** | 📢 Mass Leave Channels - Leave all channels (skips ones you own) |
| **4** | 🧹 Delete Empty Chats - Clean up deleted accounts & never-messaged chats |

## Installation

```bash
# Clone the repository
git clone https://github.com/canadaa1/mini-telebox.git
cd mini-telebox

# Install dependencies
pip install -r requirements.txt
```

## Usage

```bash
python mini_telebox.py
```

On first run, you'll need to enter your Telegram API credentials.  
Get them from: https://my.telegram.org/apps

## Safety Features

- ✅ Double confirmation required for destructive actions
- ✅ Channels/groups you own are automatically skipped
- ✅ Chat deletion only affects your side (doesn't delete for others)
- ✅ Create a `TERMINATE` file to emergency stop any operation

## Requirements

- Python 3.8+
- Telegram API credentials (free from my.telegram.org)

## License

MIT License - feel free to use and modify!

---

Made with ❤️ by [@canadaa1](https://github.com/canadaa1)  
Powered by [Telethon](https://github.com/LonamiWebs/Telethon) & [Rich](https://github.com/Textualize/rich)
