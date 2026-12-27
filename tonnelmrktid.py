# -*- coding: utf-8 -*-
import asyncio
import csv
import json
import os
import random
import sys
import requests
from urllib.parse import unquote
from licensing.methods import Helpers
from termcolor import colored
from telethon import utils, TelegramClient
from telethon.tl.functions.account import UpdateStatusRequest
from telethon.tl.functions.channels import JoinChannelRequest
from telethon.tl.functions.messages import RequestAppWebViewRequest
from telethon.tl.types import InputUser, InputBotAppShortName

# curl_cffi — Cloudflare TLS fingerprint tekshiruvidan o'tish uchun
try:
    from curl_cffi.requests import AsyncSession as _CurlAsyncSession
    HAS_CURL_CFFI = True
except Exception:
    _CurlAsyncSession = None
    HAS_CURL_CFFI = False

IOS_USER_AGENT = (
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_6 like Mac OS X) "
    "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.6 Mobile/15E148 Safari/604.1"
)
IMPERSONATE_PROFILES = ["safari17_2_ios", "safari18_0_ios", "safari17_0"]

# --- License tekshiruv ---
url = "https://raw.githubusercontent.com/Enshteyn40/crdevice/refs/heads/main/mrkt.csv"
machine_code = Helpers.GetMachineCode(v=2)
hash_values_list = requests.get(url, timeout=15).text.splitlines()
if machine_code not in hash_values_list:
    print(colored("Kodni aktivlashtirish uchun @Enshteyn40 ga murojat qiling", "magenta"))
    sys.exit()
print(colored("Oxirgi kod yangilangan vaqti: 23.05.2025 8:28 PM", "magenta"))

# --- API ---
api_id = 22962676
api_hash = '543e9a4d695fe8c6aa4075c9525f7c57'

# --- Yordamchi ---
def ensure_path_and_file(path, filename):
    if not os.path.exists(path):
        print(f"{path} papkasi mavjud emas. Yaratilmoqda...")
        os.makedirs(path)
    filepath = os.path.join(path, filename)
    if not os.path.isfile(filepath):
        print(f"{filename} fayli topilmadi. csv fayl yaratildi.")
        with open(filepath, 'w', encoding='utf-8') as f:
            pass
        sys.exit("GIV fayl yaratildi. Dastur to'xtadi.")
    return filepath

# GIV faylni aniqlash
giv_path = ('/storage/emulated/0/giv' if os.path.exists('/storage/emulated/0/giv')
            else 'C:\\join' if os.path.exists('C:\\join') else None)
if not giv_path:
    sys.exit("Hech qanday mos papka topilmadi")

mrkt_file = ensure_path_and_file(giv_path, 'MRKTGIVLARid.csv')
giv_ids_ozim = [row[0] for row in csv.reader(open(mrkt_file, 'r', encoding='utf-8')) if row]

# Telefon raqamlarini o'qish
with open('phone.csv', 'r', encoding='utf-8') as f:
    phones = [row[0] for row in csv.reader(f) if row]
print(colored(f"Spam bo‘lmagan raqamlar: {len(phones)}", "blue"))

# sessions papkasini tayyorlab qo'yamiz
os.makedirs('sessions', exist_ok=True)

def color(text, color_code):
    return f"\033[{color_code}m{text}\033[0m"

async def process_account(phone, index):
    try:
        parsed_phone = utils.parse_phone(phone)
        session_path = f"sessions/{parsed_phone}"
        print(colored(f"[{index}] Login: {parsed_phone}", "green"))

        client = TelegramClient(session_path, api_id, api_hash)

        # Faqat sessiya mavjud va avtorizatsiya qilingan bo'lsa ishlatamiz
        await client.connect()
        try:
            authorized = await client.is_user_authorized()
        except Exception as e:
            # Ba'zan connect bo'lib, ammo query xatolik berishi mumkin
            print(colored(f"[{index}] Authorized tekshiruv xatosi: {e}", "red"))
            authorized = False

        if not authorized:
            print(colored(f"[{index}] Sessiya avtorizatsiya qilinmagan. SKIP.", "yellow"))
            await client.disconnect()
            return

        # Online ko'rsatish (ixtiyoriy)
        try:
            await client(UpdateStatusRequest(offline=False))
        except Exception:
            pass

        if not HAS_CURL_CFFI:
            print(colored("[FATAL] `curl_cffi` o'rnatilmagan. 'pip install curl_cffi' bajaring.", "red"))
            await client.disconnect()
            return

        # Bir akkaunt uchun bitta HTTP session — cookie saqlanadi
        impersonate = random.choice(IMPERSONATE_PROFILES)
        async with _CurlAsyncSession(impersonate=impersonate, timeout=30) as http:
            http.headers.update({
                "user-agent": IOS_USER_AGENT,
                "accept": "application/json, text/plain, */*",
                "accept-language": "en-US,en;q=0.9",
                "origin": "https://cdn.tgmrkt.io",
                "referer": "https://cdn.tgmrkt.io/",
            })

            # Har bir giveaway uchun aylanish
            for giveaway_code in giv_ids_ozim:
                try:
                    # Bot entity-ni bir marta olib ishlatamiz
                    bot_entity = await client.get_entity("@main_mrkt_bot")
                    bot = InputUser(user_id=bot_entity.id, access_hash=bot_entity.access_hash)
                    bot_app = InputBotAppShortName(bot_id=bot, short_name="app")

                    web_view = await client(RequestAppWebViewRequest(
                        peer=bot, app=bot_app, platform="ios",
                        write_allowed=True, start_param=str(giveaway_code)
                    ))

                    auth_url = web_view.url.replace('tgWebAppVersion=7.0', 'tgWebAppVersion=8.0')
                    init_data = unquote(auth_url.split('tgWebAppData=')[1].split('&tgWebAppVersion')[0])
                    user_json_str = unquote(init_data).split("user=")[1].split("&")[0]
                    user_data = json.loads(user_json_str)
                    photo_url = user_data.get("photo_url") or ""

                    # 1) AUTH birinchi — session cookie (access_token) shu bilan o'rnatiladi
                    auth_body = {"data": init_data, "photo": photo_url, "appId": None}
                    r = await http.post(
                        "https://api.tgmrkt.io/api/v1/auth",
                        json=auth_body,
                        headers={"content-type": "application/json"},
                    )
                    if r.status_code != 200:
                        print(colored(f"Auth HTTP {r.status_code}: {r.text[:120]}", "red"))
                        continue
                    try:
                        auth_json = r.json()
                    except Exception:
                        print(colored(f"Auth javobi JSON emas: {r.text[:120]}", "red"))
                        continue
                    token = auth_json.get("token")
                    if not token:
                        print(colored(f"Token olinmadi: {r.text[:150]}", "yellow"))
                        continue

                    # 2) CSRF — endi cookie bor, real token keladi
                    r = await http.get("https://api.tgmrkt.io/api/v1/auth/csrf")
                    if r.status_code != 200:
                        print(colored(f"CSRF HTTP {r.status_code}", "red"))
                        continue
                    xsrf_token = (r.json() or {}).get("token")
                    if not xsrf_token:
                        print(colored(f"CSRF token olinmadi: {r.text[:120]}", "yellow"))
                        continue

                    auth_hdr = {"authorization": token}
                    xsrf_hdr = {"authorization": token, "x-xsrf-token": xsrf_token}
                    giveaway_id = giveaway_code

                    # 3) Mening holatim
                    r = await http.get(
                        f"https://api.tgmrkt.io/api/v1/giveaways/{giveaway_id}",
                        headers=auth_hdr,
                    )
                    try:
                        data = r.json()
                    except Exception:
                        print(colored(f"Giveaway ma'lumotini olishda xatolik: {r.text[:120]}", "red"))
                        continue
                    my_tickets_count = data.get("myTicketsCount") or 0
                    if my_tickets_count > 0:
                        print(colored(f"[{giveaway_id}] Allaqachon qatnashgan.", "cyan"))
                        continue

                    # 4) Validations
                    r = await http.get(
                        f"https://api.tgmrkt.io/api/v1/giveaways/check-validations/{giveaway_id}",
                        headers=auth_hdr,
                    )
                    validations = (r.json() or {}).get("channelValidations", []) or []

                    for item in validations:
                        channel = item.get("channel")
                        if not channel:
                            continue
                        try:
                            await client(JoinChannelRequest(channel))
                        except Exception as e:
                            print(colored(f"Kanalga qo'shishda xatolik ({channel}): {e}", "red"))

                        try:
                            await http.post(
                                f"https://api.tgmrkt.io/api/v1/giveaways/start-validation/{giveaway_id}",
                                params={"channel": channel, "type": "ChannelMember"},
                                headers=xsrf_hdr,
                            )
                        except Exception as e:
                            print(colored(f"Validation start xatosi: {e}", "red"))

                    # 5) Bilet sotib olish
                    r = await http.post(
                        f"https://api.tgmrkt.io/api/v1/giveaways/buy-tickets/{giveaway_id}",
                        params={"count": 1},
                        headers=xsrf_hdr,
                    )
                    try:
                        resp_json = r.json()
                        if isinstance(resp_json, list) and resp_json:
                            print(color(f"[{giveaway_id}] GIVEAWAYGA MUVAFFAQIYATLI QATNASHDI", "92"))
                        else:
                            print(color(
                                f"[{giveaway_id}] QATNASHOLMADI (HTTP {r.status_code}): {r.text[:150]}",
                                "93",
                            ))
                    except Exception:
                        print(color(
                            f"[{giveaway_id}] buy-tickets javobi noxush (HTTP {r.status_code}): {r.text[:150]}",
                            "91",
                        ))

                except Exception as e:
                    print(colored(f"Giveaway xatosi: {e}", "red"))

        await client.disconnect()

    except Exception as e:
        print(colored(f"[{index}] Xatolik: {e}", "red"))

async def main():
    batch_size = 5  # bir vaqtda nechta raqam ishlasin
    tasks = []
    for idx, phone in enumerate(phones, 1):
        tasks.append(process_account(phone, idx))
        if len(tasks) == batch_size:
            await asyncio.gather(*tasks, return_exceptions=True)
            tasks = []
    if tasks:
        await asyncio.gather(*tasks, return_exceptions=True)

if __name__ == '__main__':
    asyncio.run(main())
