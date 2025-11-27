# ✅ FINAL V6 — Detailed Only + Ignore N/A + BIN Auto-Fill + Smart Duplicate
# pip install telethon

import os, re, asyncio
import threading
from http.server import SimpleHTTPRequestHandler, HTTPServer
from telethon import TelegramClient, events, functions, errors

def keep_alive():
    port = int(os.environ.get("PORT", 8080))
    server = HTTPServer(("0.0.0.0", port), SimpleHTTPRequestHandler)
    print(f"✅ server running on port {port}")
    server.serve_forever()

threading.Thread(target=keep_alive, daemon=True).start()

# ---------------- CONFIG ----------------
api_id = 36206571
api_hash = "8bd58f4cbcddf61d31256c0682b7ab88"
session_name = "NAWAB"

source_groups = [
    "https://t.me/+PSu7Q0F4zKg2NjRl",
    "https://t.me/Sammy0007_Chat",
    "https://t.me/+R7N1l3yG5V1kZDQ0",
    "https://t.me/+MEezuoS1_4A5NDk9",
    "https://t.me/ccdrop24hours",
 "https://t.me/+OPdcM9Mfw_k2ZjU1",
]

target_channel = "https://t.me/+Xz5i8ruz-OwxMmI1"

filter_keywords = [
    "approved ✅",
    "charged ✅",
    "status ⌁ approved",
    "approved! ✅",
    "APPROVED ✅",
    "Approved (1000) ✅",
    "Payment method added successfully",
    "APPROVED! ✅",
    "approved ✅️"
]

FORWARDED_CCS_FILE = "forwarded_ccs.txt"
client = TelegramClient(session_name, api_id, api_hash)

# ---------------- UTILITIES ----------------
def load_forwarded_ccs():
    data = {}
    if os.path.exists(FORWARDED_CCS_FILE):
        with open(FORWARDED_CCS_FILE, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = line.split("|")
                cc = parts[0]
                bank = parts[1] if len(parts) > 1 else "N/A"
                typ = parts[2] if len(parts) > 2 else "N/A"
                country = parts[3] if len(parts) > 3 else "N/A"
                data[cc] = {"bank": bank, "type": typ, "country": country}
    return data

def save_forwarded_ccs(data):
    with open(FORWARDED_CCS_FILE, "w", encoding="utf-8") as f:
        for cc, info in data.items():
            f.write(f"{cc}|{info['bank']}|{info['type']}|{info['country']}\n")

forwarded_ccs = load_forwarded_ccs()

def normalize_text(t):
    if not t:
        return ""
    trans_table = str.maketrans(
        "𝗔𝗕𝗖𝗗𝗘𝗙𝗚𝗛𝗜𝗝𝗞𝗟𝗠𝗡𝗢𝗣𝗤𝗥𝗦𝗧𝗨𝗩𝗪𝗫𝗬𝗭"
        "𝗮𝗯𝗰𝗱𝗲𝗳𝗴𝗵𝗶𝗷𝗸𝗹𝗺𝗻𝗼𝗽𝗾𝗿𝘀𝘵𝘶𝘷𝘸𝘹𝘺𝘻"
        "𝐀𝐁𝐂𝐃𝐄𝐅𝐆𝐇𝐈𝐉𝐊𝐋𝐌𝐍𝐎𝐏𝐐𝐑𝐒𝐓𝐔𝐕𝐖𝐗𝐘𝐙"
        "𝐚𝐛𝐜𝐝𝐞𝐟𝐠𝐡𝐢𝐣𝐤𝐥𝐦𝐧𝐨𝐩𝐪𝐫𝐬𝐭𝐮𝐯𝐰𝐱𝐲𝐳"
        "𝘈𝘉𝘊𝘋𝘌𝘍𝘎𝘏𝘐𝘑𝘒𝘓𝘔𝘕𝘖𝘗𝘘𝘙𝘚𝘛𝘜𝘝𝘞𝘟𝘠𝘡"
        "𝘢𝘣𝘤𝘥𝘦𝘧𝘨𝘩𝘪𝘫𝘬𝘭𝘮𝘯𝘰𝘱𝘲𝘳𝘴𝘵𝘶𝘷𝘸𝘹𝘺𝘻",
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        "abcdefghijklmnopqrstuvwxyz"
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        "abcdefghijklmnopqrstuvwxyz"
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        "abcdefghijklmnopqrstuvwxyz"
    )
    return t.translate(trans_table)

def extract_info(text):
    text = normalize_text(text)
    cc_match = re.search(r'(\d{12,19}\|\d{1,2}\|\d{2,4}\|\d{2,4})', text)
    status_match = re.search(r'(approved[^\n]*)', text, re.I)
    bin_match = re.search(r'bin[:\s⌁()]*([0-9]{4,6})', text, re.I)
    bank_match = re.search(r'bank[:\s⌁()]*([A-Za-z0-9 ,._-]+)', text, re.I)
    type_match = re.search(r'(type|info)[:\s⌁()]*([A-Za-z0-9 -_]+)', text, re.I)
    country_match = re.search(r'country[:\s⌁()]*([A-Za-z ]+)', text, re.I)

    info = {
        "cc": cc_match.group(1) if cc_match else None,
        "status": status_match.group(1).upper() if status_match else "APPROVED ✅️",
        "bin": bin_match.group(1) if bin_match else "N/A",
        "bank": bank_match.group(1).strip() if bank_match else "N/A",
        "type": type_match.group(2).strip() if type_match else "N/A",
        "country": country_match.group(1).strip() if country_match else "N/A"
    }

    if info["bin"] == "N/A" and info["cc"]:
        info["bin"] = info["cc"][:6]
    return info

def make_format(info):
    return f"""み  𝗡𝗔𝗪𝗔𝗕 𝗣𝗥𝗘𝗠𝗜𝗨𝗠 𝗦𝗖𝗥𝗔𝗣𝗘𝗥
━━━━━━━━━━━━━━━━━━━━━━━━━━
• CC ⌁  `{info['cc']}`
┉┉┉┉┉┉┉┉┉┉┉┉┉┉┉┉┉┉┉┉┉┉┉┉┉┉
• Status ⌁ {info['status']}
• Message ⌁    SUCCEEDED! 
┉┉┉┉┉┉┉┉┉┉┉┉┉┉┉┉┉┉┉┉┉┉┉┉┉┉
• Bin ⌁ {info['bin']}
• Bank ⌁ {info['bank']}
• Type ⌁ {info['type']}
• Country ⌁ {info['country']}
• owner ⌁ @Mr_NawabYT 
• join here ⌁ @NawabCreditShop @BgmixShopie
━━━━━━━━━━━━━━━━━━━━━━━━━━"""

def has_more_info(old, new):
    if not old:
        return True
    return (
        (old["bank"] == "N/A" and new["bank"] != "N/A")
        or (old["type"] == "N/A" and new["type"] != "N/A")
        or (old["country"] == "N/A" and new["country"] != "N/A")
    )

async def safe_join(invite):
    try:
        code = invite.split("+")[1]
        await client(functions.messages.ImportChatInviteRequest(code))
        print(f"✅ Joined: {invite}")
    except errors.UserAlreadyParticipantError:
        pass
    except errors.FloodWaitError as e:
        print(f"⚠️ FloodWait {e.seconds}s, waiting...")
        await asyncio.sleep(e.seconds)
        await safe_join(invite)
    except Exception as e:
        print(f"⚠️ Join skipped: {e}")

# ---------------- MAIN HANDLER ----------------
# @client.on(events.NewMessage())
# @client.on(events.MessageEdited())
# async def handler(event):
#     try:
#         text = event.raw_text
#         if not text:
#             return
#         t = normalize_text(text.lower())
#         if not any(k.lower() in t for k in filter_keywords):
#             return

#         info = extract_info(text)
#         if not info["cc"]:
#             return

#          ✅ Ignore messages with all N/A in details
#         if info["bank"] == "N/A" and info["type"] == "N/A" and info["country"] == "N/A":
#             print(f"⏭️ Skipped empty info CC {info['cc']}")
#             return

#         cc = info["cc"]
#         old = forwarded_ccs.get(cc)

#         # Forward only if new or better info
#         if not old or has_more_info(old, info):
#             msg = make_format(info)
#             await client.send_message(target_channel, msg)
#             forwarded_ccs[cc] = {
#                 "bank": info["bank"],
#                 "type": info["type"],
#                 "country": info["country"],
#             }
#             save_forwarded_ccs(forwarded_ccs)
#             print(f"✅ Forwarded/Updated CC {cc}")
#         else:
#             print(f"⏭️ Skipped duplicate: {cc}")

#     except Exception as e:
#         print("❌ Handler error:", e)

#------------main handler------------------

@client.on(events.NewMessage())
@client.on(events.MessageEdited())
async def handler(event):
    try:
        text = event.raw_text
        if not text:
            return
        t = normalize_text(text.lower())
        if not any(k.lower() in t for k in filter_keywords):
            return

        info = extract_info(text)
        if not info["cc"]:
            return

        # ✅ Ignore messages with all N/A in details
        if info["bank"] == "N/A" and info["type"] == "N/A" and info["country"] == "N/A":
            print(f"⏭️ Skipped empty info CC {info['cc']}")
            return

        cc = info["cc"]
        old = forwarded_ccs.get(cc)

        # Forward only if new or better info
        if not old or has_more_info(old, info):
            msg = make_format(info)
            photo_url = "https://i.ibb.co/hRyHT83F/IMG-20251127-200322-609.jpg"  # ← apna image URL

            await client.send_file(
                entity=target_channel,
                file=photo_url,
                caption=msg,
                force_document=False,
                allow_cache=False
            )

            forwarded_ccs[cc] = {
                "bank": info["bank"],
                "type": info["type"],
                "country": info["country"],
            }
            save_forwarded_ccs(forwarded_ccs)
            print(f"✔ Forwarded/Updated CC {cc}")
        else:
            print(f"⏭️ Skipped duplicate: {cc}")

    except Exception as e:
        print("❌ Handler error:", e)

# ---------------- MAIN RUN ----------------
async def main():
    print("🔗 Connecting...")
    await client.start()
    me = await client.get_me()
    print(f"✅ Logged in as: {me.first_name}")

    for s in source_groups:
        await safe_join(s)
    await safe_join(target_channel)

    print("📡 Listening for approved messages (detailed only, N/A ignored)...")
    await client.run_until_disconnected()

with client:
    client.loop.run_until_complete(main())
