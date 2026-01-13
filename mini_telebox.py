#!/usr/bin/env python3
"""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  MINI TELEBOX
  A unified CLI for managing your Telegram account
  
  Made by Canada with love ❤️
  Powered by Telethon & Rich
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""

import os
import sys
import subprocess
import asyncio
import time
from datetime import datetime
from collections import Counter

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Auto-install dependencies
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def ensure_dependencies():
    packages = {"telethon": "telethon", "rich": "rich"}
    for module, package in packages.items():
        try:
            __import__(module)
        except ImportError:
            print(f"Installing {package}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", package])

ensure_dependencies()

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Imports
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

from telethon import TelegramClient, functions
from telethon.tl.types import (
    User, Chat, Channel,
    UserStatusOnline, UserStatusOffline, UserStatusRecently,
    UserStatusLastWeek, UserStatusLastMonth
)
from telethon.tl.functions.users import GetFullUserRequest
from telethon.tl.functions.account import GetAuthorizationsRequest

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
from rich.prompt import Prompt, Confirm
from rich import box

console = Console()

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Styling - Minimal 2 Color Design
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

ACCENT = "#637aff"  # Primary accent color
DIM = "dim white"   # Secondary dimmed color

SESSION_NAME = "mini_telebox"
TERMINATE_FILE = "TERMINATE"

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Helper Functions
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def should_terminate():
    return os.path.exists(TERMINATE_FILE)

def format_timestamp(ts):
    return ts.strftime("%B %d, %Y at %I:%M %p") if ts else "Unknown"

def format_date(ts):
    return ts.strftime("%B %d, %Y") if ts else "Unknown"

def calculate_days_since(ts):
    if not ts:
        return "N/A"
    delta = datetime.now(ts.tzinfo) - ts
    years, remainder = divmod(delta.days, 365)
    months, days = divmod(remainder, 30)
    parts = []
    if years: parts.append(f"{years}y")
    if months: parts.append(f"{months}m")
    if days: parts.append(f"{days}d")
    return " ".join(parts) if parts else "Today"

def get_status_string(status):
    if isinstance(status, UserStatusOnline): return "● Online"
    elif isinstance(status, UserStatusOffline): return f"○ {format_timestamp(status.was_online)}"
    elif isinstance(status, UserStatusRecently): return "◐ Recently"
    elif isinstance(status, UserStatusLastWeek): return "◑ Last week"
    elif isinstance(status, UserStatusLastMonth): return "◔ Last month"
    return "○ Unknown"

def get_display_name(entity):
    if getattr(entity, 'deleted', False):
        return f"Deleted Account ({entity.id})"
    parts = []
    if getattr(entity, 'first_name', None): parts.append(entity.first_name)
    if getattr(entity, 'last_name', None): parts.append(entity.last_name)
    name = ' '.join(parts).strip()
    if getattr(entity, 'username', None):
        name = f"{name} (@{entity.username})" if name else f"@{entity.username}"
    if getattr(entity, 'title', None):
        name = entity.title
    if not name:
        name = f"ID: {entity.id}"
    if getattr(entity, 'bot', False):
        name = f"[BOT] {name}"
    return name

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Display
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

GITHUB_URL = "https://github.com/canadaa1"

def print_header():
    console.print()
    # ASCII flower art with title
    header_art = f"""
[{ACCENT}]     *          MINI TELEBOX          *
    /|\\         ───────────────        /|\\
   / | \\    [/{ACCENT}][{DIM}]Telegram Account Manager[/{DIM}][{ACCENT}]   / | \\
     |                                  |[/{ACCENT}]
"""
    console.print(header_art)
    console.print(f"[{DIM}]  Made with ❤️ by [link={GITHUB_URL}][{ACCENT}]@canadaa1[/{ACCENT}][/link] • Telethon & Rich[/{DIM}]")
    console.print(f"[{DIM}]  ─────────────────────────────────────────────[/{DIM}]")

def print_footer():
    console.print()
    console.print(f"[{DIM}]  ─────────────────────────────────────────────[/{DIM}]")
    console.print(f"[{DIM}]  Made with ❤️ by [link={GITHUB_URL}][{ACCENT}]@canadaa1[/{ACCENT}][/link][/{DIM}]")
    console.print(f"[{DIM}]  Powered by Telethon & Rich[/{DIM}]")
    console.print()

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Authentication
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

async def get_client():
    """Connect to Telegram and return authenticated client."""
    api_id = os.environ.get("TELEGRAM_API_ID")
    api_hash = os.environ.get("TELEGRAM_API_HASH")
    phone = os.environ.get("TELEGRAM_PHONE")
    
    if not api_id or not api_hash:
        console.print(f"\n[{ACCENT}]Enter your Telegram API credentials[/{ACCENT}]")
        console.print(f"[{DIM}]Get them from https://my.telegram.org/apps[/{DIM}]\n")
        
        if not api_id:
            api_id = Prompt.ask(f"[{ACCENT}]API ID[/{ACCENT}]")
        if not api_hash:
            api_hash = Prompt.ask(f"[{ACCENT}]API Hash[/{ACCENT}]")
        if not phone:
            phone = Prompt.ask(f"[{ACCENT}]Phone (e.g. +15551234567)[/{ACCENT}]")
    
    api_id = int(api_id)
    client = TelegramClient(SESSION_NAME, api_id, api_hash)
    
    console.print(f"\n[{DIM}]Connecting...[/{DIM}]")
    await client.connect()
    
    if not await client.is_user_authorized():
        if not phone:
            phone = Prompt.ask(f"[{ACCENT}]Phone (e.g. +15551234567)[/{ACCENT}]")
        
        await client.send_code_request(phone)
        code = Prompt.ask(f"[{ACCENT}]Enter the code you received[/{ACCENT}]")
        
        try:
            await client.sign_in(phone, code)
        except Exception as e:
            if "password" in str(e).lower() or "2fa" in str(e).lower():
                password = Prompt.ask(f"[{ACCENT}]Enter your 2FA password[/{ACCENT}]", password=True)
                await client.sign_in(password=password)
            else:
                raise e
    
    console.print(f"[{ACCENT}]✓ Connected[/{ACCENT}]\n")
    return client

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Feature 1: Account Info
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

async def show_account_info(client):
    """Display comprehensive account information."""
    me = await client.get_me()
    full_user = await client(GetFullUserRequest(me.id))
    
    # Basic Info
    table = Table(show_header=False, box=box.SIMPLE, border_style=ACCENT, expand=True)
    table.add_column("Field", style=ACCENT, width=20)
    table.add_column("Value", style="white")
    
    name = f"{me.first_name or ''} {me.last_name or ''}".strip() or "Not Set"
    table.add_row("Name", name)
    table.add_row("User ID", str(me.id))
    table.add_row("Username", f"@{me.username}" if me.username else "Not Set")
    table.add_row("Phone", f"+{me.phone}" if me.phone else "Hidden")
    table.add_row("Premium", "Yes" if getattr(me, 'premium', False) else "No")
    table.add_row("Status", get_status_string(me.status))
    
    about = getattr(full_user.full_user, 'about', None) if hasattr(full_user, 'full_user') else None
    table.add_row("Bio", (about[:50] + "...") if about and len(about) > 50 else (about or "Not Set"))
    
    console.print(Panel(table, title=f"[{ACCENT}]Account Details[/{ACCENT}]", border_style=ACCENT))
    
    # Dialog Stats
    stats = {"private": 0, "groups": 0, "channels": 0, "bots": 0, "unread": 0}
    
    with Progress(SpinnerColumn(style=ACCENT), TextColumn(f"[{DIM}]Analyzing dialogs...[/{DIM}]"), console=console) as progress:
        progress.add_task("", total=None)
        async for dialog in client.iter_dialogs():
            entity = dialog.entity
            if isinstance(entity, User):
                if entity.bot: stats["bots"] += 1
                else: stats["private"] += 1
            elif isinstance(entity, Chat): stats["groups"] += 1
            elif isinstance(entity, Channel):
                if entity.megagroup: stats["groups"] += 1
                else: stats["channels"] += 1
            if dialog.unread_count > 0: stats["unread"] += dialog.unread_count
    
    stats_table = Table(show_header=False, box=box.SIMPLE, border_style=ACCENT, expand=True)
    stats_table.add_column("Category", style=ACCENT, width=20)
    stats_table.add_column("Count", style="white", justify="right")
    
    stats_table.add_row("Private Chats", str(stats["private"]))
    stats_table.add_row("Groups", str(stats["groups"]))
    stats_table.add_row("Channels", str(stats["channels"]))
    stats_table.add_row("Bots", str(stats["bots"]))
    stats_table.add_row("Unread Messages", str(stats["unread"]))
    
    console.print(Panel(stats_table, title=f"[{ACCENT}]Dialog Statistics[/{ACCENT}]", border_style=ACCENT))
    
    # Active Sessions
    try:
        auths = await client(GetAuthorizationsRequest())
        sess_table = Table(box=box.SIMPLE, border_style=ACCENT, expand=True)
        sess_table.add_column("Device", style="white")
        sess_table.add_column("Platform", style=DIM)
        sess_table.add_column("Location", style=DIM)
        sess_table.add_column("Current", style=ACCENT, justify="center")
        
        for auth in auths.authorizations[:5]:  # Limit to 5
            device = (auth.device_model or "Unknown")[:20]
            platform = (auth.platform or "")[:12]
            location = (auth.country or "Unknown")[:15]
            current = "●" if auth.current else ""
            sess_table.add_row(device, platform, location, current)
        
        console.print(Panel(sess_table, title=f"[{ACCENT}]Active Sessions[/{ACCENT}]", border_style=ACCENT))
    except Exception:
        pass

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Feature 2: Mass Leave Groups
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

async def mass_leave_groups(client):
    """Leave groups in bulk with safety confirmations."""
    groups = []
    
    with Progress(SpinnerColumn(style=ACCENT), TextColumn(f"[{DIM}]Scanning groups...[/{DIM}]"), console=console) as progress:
        progress.add_task("", total=None)
        async for dialog in client.iter_dialogs():
            entity = dialog.entity
            if isinstance(entity, Chat):
                groups.append({"dialog": dialog, "name": get_display_name(entity), "type": "basic"})
            elif isinstance(entity, Channel) and entity.megagroup:
                # Skip if you're the creator
                if not getattr(entity, 'creator', False):
                    groups.append({"dialog": dialog, "name": get_display_name(entity), "type": "supergroup"})
    
    if not groups:
        console.print(f"[{DIM}]No groups found.[/{DIM}]")
        return
    
    console.print(f"\n[{ACCENT}]Found {len(groups)} groups[/{ACCENT}]")
    
    # Display groups
    table = Table(box=box.SIMPLE, border_style=ACCENT)
    table.add_column("#", style=DIM, width=4)
    table.add_column("Group Name", style="white")
    table.add_column("Type", style=DIM)
    
    for i, g in enumerate(groups[:20], 1):  # Show first 20
        table.add_row(str(i), g["name"][:40], g["type"])
    
    if len(groups) > 20:
        table.add_row("...", f"[{DIM}]and {len(groups) - 20} more[/{DIM}]", "")
    
    console.print(table)
    
    # Confirm
    if not Confirm.ask(f"\n[{ACCENT}]Leave ALL these groups?[/{ACCENT}]", default=False):
        console.print(f"[{DIM}]Cancelled.[/{DIM}]")
        return
    
    # Double confirm for safety
    confirm_text = Prompt.ask(f"[{ACCENT}]Type 'LEAVE' to confirm[/{ACCENT}]")
    if confirm_text != "LEAVE":
        console.print(f"[{DIM}]Cancelled.[/{DIM}]")
        return
    
    # Leave groups
    left = 0
    console.print()
    for g in groups:
        if should_terminate():
            console.print(f"\n[{DIM}]Terminated by user.[/{DIM}]")
            break
        
        try:
            entity = g["dialog"].entity
            if g["type"] == "basic":
                await client(functions.messages.LeaveChatRequest(chat_id=entity.id))
            else:
                await client(functions.channels.LeaveChannelRequest(channel=entity))
            left += 1
            console.print(f"[{DIM}]Left: {g['name'][:40]}[/{DIM}]")
        except Exception as e:
            console.print(f"[{DIM}]Error: {g['name'][:30]} - {str(e)[:20]}[/{DIM}]")
        
        time.sleep(0.5)
    
    console.print(f"\n[{ACCENT}]✓ Left {left}/{len(groups)} groups[/{ACCENT}]")

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Feature 3: Mass Leave Channels
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

async def mass_leave_channels(client):
    """Leave channels in bulk with safety confirmations."""
    channels = []
    
    with Progress(SpinnerColumn(style=ACCENT), TextColumn(f"[{DIM}]Scanning channels...[/{DIM}]"), console=console) as progress:
        progress.add_task("", total=None)
        async for dialog in client.iter_dialogs():
            entity = dialog.entity
            if isinstance(entity, Channel) and not entity.megagroup:
                # Skip if you're the creator
                if not getattr(entity, 'creator', False):
                    channels.append({"dialog": dialog, "name": get_display_name(entity)})
    
    if not channels:
        console.print(f"[{DIM}]No channels found.[/{DIM}]")
        return
    
    console.print(f"\n[{ACCENT}]Found {len(channels)} channels[/{ACCENT}]")
    
    # Display channels
    table = Table(box=box.SIMPLE, border_style=ACCENT)
    table.add_column("#", style=DIM, width=4)
    table.add_column("Channel Name", style="white")
    
    for i, c in enumerate(channels[:20], 1):
        table.add_row(str(i), c["name"][:50])
    
    if len(channels) > 20:
        table.add_row("...", f"[{DIM}]and {len(channels) - 20} more[/{DIM}]")
    
    console.print(table)
    
    # Confirm
    if not Confirm.ask(f"\n[{ACCENT}]Leave ALL these channels?[/{ACCENT}]", default=False):
        console.print(f"[{DIM}]Cancelled.[/{DIM}]")
        return
    
    confirm_text = Prompt.ask(f"[{ACCENT}]Type 'LEAVE' to confirm[/{ACCENT}]")
    if confirm_text != "LEAVE":
        console.print(f"[{DIM}]Cancelled.[/{DIM}]")
        return
    
    # Leave channels
    left = 0
    console.print()
    for c in channels:
        if should_terminate():
            console.print(f"\n[{DIM}]Terminated by user.[/{DIM}]")
            break
        
        try:
            await client(functions.channels.LeaveChannelRequest(channel=c["dialog"].entity))
            left += 1
            console.print(f"[{DIM}]Left: {c['name'][:40]}[/{DIM}]")
        except Exception as e:
            console.print(f"[{DIM}]Error: {c['name'][:30]} - {str(e)[:20]}[/{DIM}]")
        
        time.sleep(0.5)
    
    console.print(f"\n[{ACCENT}]✓ Left {left}/{len(channels)} channels[/{ACCENT}]")

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Feature 4: Delete Empty/Orphan Chats
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

async def delete_empty_chats(client):
    """Delete empty or orphan private chats."""
    candidates = []
    me = await client.get_me()
    
    with Progress(SpinnerColumn(style=ACCENT), TextColumn(f"[{DIM}]Scanning private chats...[/{DIM}]"), console=console) as progress:
        progress.add_task("", total=None)
        async for dialog in client.iter_dialogs():
            entity = dialog.entity
            
            if not isinstance(entity, User):
                continue
            
            reasons = []
            
            # Deleted account
            if getattr(entity, 'deleted', False):
                reasons.append("deleted account")
            
            # Deleted bot
            if getattr(entity, 'bot', False) and getattr(entity, 'deleted', False):
                reasons.append("deleted bot")
            
            # Never sent a message
            if not reasons:
                try:
                    messages = await client.get_messages(entity, limit=1, from_user=me)
                    if len(messages) == 0:
                        reasons.append("never messaged")
                except Exception:
                    pass
            
            if reasons:
                candidates.append({
                    "dialog": dialog,
                    "name": get_display_name(entity),
                    "reasons": reasons
                })
    
    if not candidates:
        console.print(f"[{DIM}]No empty or orphan chats found.[/{DIM}]")
        return
    
    console.print(f"\n[{ACCENT}]Found {len(candidates)} chats to clean[/{ACCENT}]")
    
    # Display candidates
    table = Table(box=box.SIMPLE, border_style=ACCENT)
    table.add_column("#", style=DIM, width=4)
    table.add_column("Chat", style="white")
    table.add_column("Reason", style=DIM)
    
    for i, c in enumerate(candidates[:20], 1):
        table.add_row(str(i), c["name"][:35], ", ".join(c["reasons"]))
    
    if len(candidates) > 20:
        table.add_row("...", f"[{DIM}]and {len(candidates) - 20} more[/{DIM}]", "")
    
    console.print(table)
    
    # Confirm
    if not Confirm.ask(f"\n[{ACCENT}]Delete ALL these chats?[/{ACCENT}]", default=False):
        console.print(f"[{DIM}]Cancelled.[/{DIM}]")
        return
    
    confirm_text = Prompt.ask(f"[{ACCENT}]Type 'DELETE' to confirm[/{ACCENT}]")
    if confirm_text != "DELETE":
        console.print(f"[{DIM}]Cancelled.[/{DIM}]")
        return
    
    # Delete chats
    deleted = 0
    console.print()
    for c in candidates:
        if should_terminate():
            console.print(f"\n[{DIM}]Terminated by user.[/{DIM}]")
            break
        
        try:
            await client(functions.messages.DeleteHistoryRequest(
                peer=c["dialog"].entity,
                max_id=0,
                just_clear=False,
                revoke=False  # Only delete for yourself - safe
            ))
            deleted += 1
            console.print(f"[{DIM}]Deleted: {c['name'][:40]}[/{DIM}]")
        except Exception as e:
            console.print(f"[{DIM}]Error: {c['name'][:30]} - {str(e)[:20]}[/{DIM}]")
        
        time.sleep(0.5)
    
    console.print(f"\n[{ACCENT}]✓ Deleted {deleted}/{len(candidates)} chats[/{ACCENT}]")

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Menu
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def show_menu():
    """Display the main menu."""
    console.print()
    menu_table = Table(show_header=False, box=box.SIMPLE, border_style=ACCENT, expand=True)
    menu_table.add_column("", style=ACCENT, width=3)
    menu_table.add_column("", style="white")
    
    menu_table.add_row("1", "View Account Info")
    menu_table.add_row("2", "Mass Leave Groups")
    menu_table.add_row("3", "Mass Leave Channels")
    menu_table.add_row("4", "Delete Empty Chats")
    menu_table.add_row("", "")
    menu_table.add_row("0", "Exit")
    
    console.print(Panel(menu_table, title=f"[{ACCENT}]Menu[/{ACCENT}]", border_style=ACCENT))

async def main():
    console.clear()
    print_header()
    
    try:
        client = await get_client()
    except Exception as e:
        console.print(f"[red]Connection failed: {e}[/red]")
        return
    
    while True:
        show_menu()
        
        choice = Prompt.ask(f"\n[{ACCENT}]Select option[/{ACCENT}]", choices=["0", "1", "2", "3", "4"], default="0")
        
        console.print()
        
        try:
            if choice == "1":
                await show_account_info(client)
            elif choice == "2":
                await mass_leave_groups(client)
            elif choice == "3":
                await mass_leave_channels(client)
            elif choice == "4":
                await delete_empty_chats(client)
            elif choice == "0":
                break
        except Exception as e:
            console.print(f"[red]Error: {e}[/red]")
        
        console.print()
        Prompt.ask(f"[{DIM}]Press Enter to continue[/{DIM}]")
        console.clear()
        print_header()
    
    await client.disconnect()
    print_footer()

if __name__ == "__main__":
    asyncio.run(main())
