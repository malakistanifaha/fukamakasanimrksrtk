# -*- coding: utf-8 -*-
import requests
from licensing.methods import Helpers
import sys
# GitHub repository URL
url = "https://raw.githubusercontent.com/Enshteyn40/crdevice/refs/heads/main/mrkt.csv"

# URL'dan CSV faylni yuklab olish
response = requests.get(url)

# Ma'lumotlarni qatorlarga ajratish
lines = response.text.splitlines()

# Olingan qatorlarni tozalash
hash_values_list = [line.strip() for line in lines]

def GetMachineCode():
    machine_code = Helpers.GetMachineCode(v=2)
    return machine_code
def color(text, color_code):
        return f"\033[{color_code}m{text}\033[0m"

machine_code = GetMachineCode()

print(machine_code)

# # Mashina kodini tekshirish
if machine_code in hash_values_list:
    import json
    from telethon.tl.functions.channels import JoinChannelRequest
    import csv
    from telethon import types, utils, errors
    import time
    import random
    from urllib.parse import unquote
    from telethon.sync import TelegramClient
    from telethon.tl.functions.account import UpdateStatusRequest
    from telethon.tl.types import InputUser
    from telethon.tl.functions.messages import RequestAppWebViewRequest
    from telethon.tl.types import InputBotAppShortName
    import requests
    import os
    try:
        from curl_cffi.requests import Session as _CurlSession
        HAS_CURL_CFFI = True
    except Exception:
        _CurlSession = None
        HAS_CURL_CFFI = False
    IOS_USER_AGENT = (
        "Mozilla/5.0 (iPhone; CPU iPhone OS 17_6 like Mac OS X) "
        "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.6 Mobile/15E148 Safari/604.1"
    )
    IMPERSONATE_PROFILES = ["safari17_2_ios", "safari18_0_ios", "safari17_0"]
    print(color("Oxirgi kod yanilangan vaqti 26.04.2026 01:11 AM", "95"))  # magenta
    def ensure_path_and_file(path, filename):
        if not os.path.exists(path):
            print(f"{path} papkasi mavjud emas. Yaratilmoqda...")
            os.makedirs(path)

        filepath = os.path.join(path, filename)
        if not os.path.isfile(filepath):
            print(f"{filename} fayli topilmadi. csv fayl yaratildi.")
            print("Endi gividlarni yozib chiqing")
            with open(filepath, 'w', encoding='utf-8') as f:
                pass
            sys.exit()
        else:
            print(f"{filename} fayli allaqachon mavjud: {filepath}")
        return filepath

    if os.path.exists('/storage/emulated/0/giv'):
        print("Telefon uchun  aniqlandi.")
        mrkt_file = ensure_path_and_file('/storage/emulated/0/giv', 'MRKTGIVLAR.csv')
        giv_ids_ozim = [row[0] for row in csv.reader(open(mrkt_file, 'r', encoding='utf-8')) if row]
    elif os.path.exists('C:\\join'):
        print("Kompyuter uchun  aniqlandi.")
        mrkt_file = ensure_path_and_file('C:\\join', 'MRKTGIVLAR.csv')
        giv_ids_ozim = [row[0] for row in csv.reader(open(mrkt_file, 'r', encoding='utf-8')) if row]
    else:
        print("Hech qanday mos papka topilmadi")

    phonecsv = "phone"
    with open(f'{phonecsv}.csv', 'r') as f:
        phlist = [row[0] for row in csv.reader(f)]
    print(color('Spam bolmagan raqamlar: ' + str(len(phlist)), "94"))  # ko‘k
    qowiwjm = 0
    qowiwjm2 = len(phlist) 
    indexx = 0
    for deltaxd in phlist[qowiwjm:qowiwjm2]:
        try:
            indexx += 1
            phone = deltaxd
            print(color(f"Login {phone}", "92"))  # yashil
            phone = utils.parse_phone(deltaxd)
            api_id = 22962676
            api_hash = '543e9a4d695fe8c6aa4075c9525f7c57'
            client = TelegramClient(f"sessions/{phone}", api_id, api_hash) 
            client.start(phone)
            client(UpdateStatusRequest(offline=False))
            print(color(f'Index : {indexx}', "96"))  # cyan
            if not HAS_CURL_CFFI:
                print(color("[FATAL] `curl_cffi` o'rnatilmagan. 'pip install curl_cffi' bajaring.", "91"))
                raise SystemExit(1)

            async def main():
                impersonate = random.choice(IMPERSONATE_PROFILES)
                with _CurlSession(impersonate=impersonate, timeout=30) as http:
                    http.headers.update({
                        "user-agent": IOS_USER_AGENT,
                        "accept": "application/json, text/plain, */*",
                        "accept-language": "en-US,en;q=0.9",
                        "origin": "https://cdn.tgmrkt.io",
                        "referer": "https://cdn.tgmrkt.io/",
                    })

                    for giveaway_code in giv_ids_ozim:
                        bot_entity = await client.get_entity("@main_mrkt_bot")
                        bot = InputUser(user_id=bot_entity.id, access_hash=bot_entity.access_hash)
                        bot_app = InputBotAppShortName(bot_id=bot, short_name="app")
                        web_view = await client(
                            RequestAppWebViewRequest(
                                peer=bot,
                                app=bot_app,
                                platform="ios",
                                write_allowed=True,
                                start_param=str(giveaway_code),
                            )
                        )
                        auth_url = web_view.url.replace('tgWebAppVersion=7.0', 'tgWebAppVersion=8.0')
                        init_data = unquote(auth_url.split('tgWebAppData=', 1)[1].split('&tgWebAppVersion', 1)[0])
                        init_data_decoded = unquote(init_data)
                        user_json_str = init_data_decoded.split("user=", 1)[1].split("&", 1)[0]
                        user_data = json.loads(user_json_str)
                        photo_url = user_data.get("photo_url") or ""

                        # 1) AUTH birinchi — session cookie (access_token) shu bilan o'rnatiladi
                        r = http.post(
                            "https://api.tgmrkt.io/api/v1/auth",
                            json={"data": init_data, "photo": photo_url, "appId": None},
                            headers={"content-type": "application/json"},
                        )
                        if r.status_code != 200:
                            print(color(f"Auth HTTP {r.status_code}: {r.text[:120]}", "91"))
                            continue
                        try:
                            response_data = r.json()
                        except Exception:
                            print(color(f"Auth javobi JSON emas: {r.text[:120]}", "91"))
                            continue
                        token = response_data.get("token")
                        if not token:
                            print(color(f"Token olinmadi: {r.text[:150]}", "93"))
                            continue
                        giveaway_id = response_data.get("giveawayId") or giveaway_code
                        print(color("Giveaway ID:", "93"), color(str(giveaway_id), "91"))

                        # 2) CSRF — endi cookie bor, real token keladi
                        r = http.get("https://api.tgmrkt.io/api/v1/auth/csrf")
                        if r.status_code != 200:
                            print(color(f"CSRF HTTP {r.status_code}", "91"))
                            continue
                        xsrf_token = (r.json() or {}).get("token")
                        if not xsrf_token:
                            print(color(f"CSRF token olinmadi: {r.text[:120]}", "93"))
                            continue

                        auth_hdr = {"authorization": token}
                        xsrf_hdr = {"authorization": token, "x-xsrf-token": xsrf_token}

                        # 3) Giveaway tafsilotlari
                        r = http.get(
                            f"https://api.tgmrkt.io/api/v1/giveaways/{giveaway_id}",
                            headers=auth_hdr,
                        )
                        try:
                            data = r.json()
                        except Exception:
                            print(color(f"Giveaway ma'lumotini olishda xatolik: {r.text[:120]}", "91"))
                            continue
                        gift_names = [gift['name'] for gift in data.get("gifts", [])]
                        participants_count = data.get("participantsCount")
                        my_tickets_count = data.get("myTicketsCount") or 0
                        print(f"\033[97m O'YNALAYOTGAN GIFT NOMLARI:\033[0m")
                        for name in gift_names:
                            print(f"\033[97m- {name}\033[0m")
                        print(f"\033[97m Ishtirokchilar soni: {participants_count}\033[0m")
                        print(f"\033[97m Mening chiptalarim soni: {my_tickets_count}\033[0m")

                        if my_tickets_count > 0:
                            print(color("GIVEAWAYGA OLDIN QATNASHAN EKAN", "92"))
                            continue

                        print(color("GIVEAWAYA QO'SHILISHNI BOSHLADIM", "95"))

                        # 4) Validations — kanallarga a'zo bo'lish va tasdiqlash
                        r = http.get(
                            f"https://api.tgmrkt.io/api/v1/giveaways/check-validations/{giveaway_id}",
                            headers=auth_hdr,
                        )
                        validations = (r.json() or {}).get("channelValidations", []) or []
                        premium_channels = [v["channel"] for v in validations if v.get("channel")]
                        for ochiq_link in premium_channels:
                            try:
                                await client(JoinChannelRequest(ochiq_link))
                                print(color(f"Kanalga a'zo bo'ldi {ochiq_link}", "92"))
                            except Exception as e:
                                print(color(f"Kanalga qo'shilishda xatolik {ochiq_link}: {e}", "91"))
                        for channel in premium_channels:
                            http.post(
                                f"https://api.tgmrkt.io/api/v1/giveaways/start-validation/{giveaway_id}",
                                params={"channel": channel, "type": "ChannelMember"},
                                headers=xsrf_hdr,
                            )

                        # 5) Bilet sotib olish
                        r = http.post(
                            f"https://api.tgmrkt.io/api/v1/giveaways/buy-tickets/{giveaway_id}",
                            params={"count": 1},
                            headers=xsrf_hdr,
                        )
                        try:
                            data = r.json()
                            if isinstance(data, list) and data:
                                print(color("GIVEAWAYGA MUVAFFAQIYATLI QATNASHDI", "92"))
                            else:
                                print(color(
                                    f"QATNASHOLMADI (HTTP {r.status_code}): {r.text[:150]}",
                                    "93",
                                ))
                        except Exception:
                            print(color(
                                f"buy-tickets javobi noxush (HTTP {r.status_code}): {r.text[:150]}",
                                "91",
                            ))

            with client:
                client.loop.run_until_complete(main())
        except Exception as e:
            print(color("Error:", "91"), color(str(e), "91"))  # qizil
            continue
else:
    print(color("Kodni aktivlashtirish uchun @Enshteyn40  ga murojat qiling", "95"))  # magenta
