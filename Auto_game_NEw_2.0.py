import sys
import logging
from PyQt5.QtGui import QColor, QFont
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, \
    QRadioButton, QPushButton, QTableWidget, QTableWidgetItem, QButtonGroup, QDialog, QScrollArea, QCheckBox, \
    QDialogButtonBox, QProgressBar
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QTimer
import threading
from queue import Queue
import random
from playwright.sync_api import sync_playwright
import requests
import time
import base64
from io import BytesIO
from PIL import Image
import pytesseract
import os
import re
import csv
from datetime import datetime
import json
import webbrowser
import subprocess # <-- THÊM MỚI

# KHAI BÁO PHIÊN BẢN HIỆN TẠI CỦA ỨNG DỤNG
CURRENT_VERSION = "1.0.0"



# Cấu hình logging
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')

# Cấu hình môi trường Playwright
file_lock = threading.Lock()
if getattr(sys, 'frozen', False):
    os.environ["PLAYWRIGHT_BROWSERS_PATH"] = os.path.join(os.path.dirname(sys.executable), ".playwright")
else:
    os.environ["PLAYWRIGHT_BROWSERS_PATH"] = ".playwright"

# Các biến toàn cục
headless_mode = True
use_api = True

# Các biến toàn cục
GAME_OPTIONS = {
    "JDB": ("/Account/LoginToSupplier?supplierType=26&gId=792&cId=2", "JDB"),
    "SSBR": ("/Account/LoginToSupplier?supplierType=9&gId=2944&cId=2", "SSBR"),
    "SNOW&SABLE": ("/Account/LoginToSupplier?supplierType=9&gId=1606&cId=1", "SNOW&SABLE"),
    "JDB_KEONO_0.4": ("/Account/LoginToSupplier?supplierType=26&gId=7791&cId=1", "JDB_KEONO_0.4"),
    "JDB_TCMM_0.4": ("/Account/LoginToSupplier?supplierType=26&gId=7790&cId=1", "JDB_TCMM_0.4"),
    "JDB_RB_0.17": ("/Account/LoginToSupplier?supplierType=26&gId=6760&cId=1", "JDB_RB_0.17"),
    "JDB_VDV": ("/Account/LoginToSupplier?supplierType=26&gId=2302&cId=1", "JDB_VDV"),
    "JDB_CGTM_0.2": ("/Account/LoginToSupplier?supplierType=26&gId=785&cId=1", "JDB_CGTM_0.2"),
    "JDB_VOMR_0.4": ("/Account/LoginToSupplier?supplierType=26&gId=5794&cId=1", "JDB_VOMR_0.4"),
    "JDB_TCMM2_0.4": ("/Account/LoginToSupplier?supplierType=26&gId=5792&cId=1", "JDB_TCMM2_0.4"),
    "JDB_KN2_0.4": ("/Account/LoginToSupplier?supplierType=26&gId=5795&cId=1", "JDB_KN2_0.4"),
    "JDB_KBCC_0.25": ("/Account/LoginToSupplier?supplierType=26&gId=7139&cId=1", "JDB_KBCC_0.25"),
    "CUON_TIEN": ("/Account/LoginToSupplier?supplierType=15&gId=2439&cId=1", "CUON_TIEN"),
    "THAN_LONG": ("/Account/LoginToSupplier?supplierType=101&gId=3271&cId=1", "THAN_LONG"),
    # New PG games
    "QUYẾT CHIẾN": ("/Account/LoginToSupplier?gId=4345&cId=2&groupName=Pg", "PG"),
    "KỲ LÂN MÁCH NƯỚC": ("/Account/LoginToSupplier?gId=3037&cId=2&groupName=Pg", "PG"),
    "NEKO MÈO THẦN": ("/Account/LoginToSupplier?gId=1573&cId=2&groupName=Pg", "PG"),
    "CTL BÁNH": ("/Account/LoginToSupplier?gId=4956&cId=1&groupName=Pg", "PG"),
    "WILD ĐẠO TẶC": ("/Account/LoginToSupplier?gId=3036&cId=2&groupName=Pg", "PG"),
    "KHO BÁU AZTEC": ("/Account/LoginToSupplier?gId=702&cId=2&groupName=Pg", "PG"),
    "CAI SHEN": ("/Account/LoginToSupplier?gId=688&cId=2&groupName=Pg", "PG"),
    "THỎ MAY MẮN": ("/Account/LoginToSupplier?gId=4914&cId=2&groupName=Pg", "PG"),
    "QUÝ BÀ SAY RƯỢU": ("/Account/LoginToSupplier?gId=3492&cId=2&groupName=Pg", "PG"),
    "KHO BÁU GANESHA": ("/Account/LoginToSupplier?gId=693&cId=2&groupName=Pg", "PG"),
    "PHÁO HOA WILD": ("/Account/LoginToSupplier?gId=699&cId=2&groupName=Pg", "PG"),
    "GIẤC MƠ MA CAO": ("/Account/LoginToSupplier?gId=696&cId=2&groupName=Pg", "PG"),
    "NỮ HOÀNG TIỀN THƯỞNG": ("/Account/LoginToSupplier?gId=706&cId=2&groupName=Pg", "PG"),
    "CHUỘT MAY MẮN": ("/Account/LoginToSupplier?gId=684&cId=2&groupName=Pg", "PG"),
    "KHO BÁU THUYỀN TRƯỞNG": ("/Account/LoginToSupplier?gId=676&cId=2&groupName=Pg", "PG"),
    # New CQ9 games
    "CQ9-BC1L": ("/Account/LoginToSupplier?supplierType=28&gId=478&cId=2", "CQ9-BC1L"),
    "CQ9-CHK": ("/Account/LoginToSupplier?supplierType=28&gId=394&cId=2", "CQ9-CHK"),
    # New fishing games
    "ĐÁNH CÁ VUI VẺ": ("/Account/LoginToSupplier?supplierType=101&gId=3293&cId=2", "FISHING"),
    "NỔ CÁ ĐẾN RỒI": ("/Account/LoginToSupplier?supplierType=101&gId=3287&cId=2", "FISHING"),
    "VUA ĐÁNH CÁ": ("/Account/LoginToSupplier?supplierType=101&gId=3291&cId=2", "FISHING"),
    "JACKPOT VUA MAY MẮN": ("/Account/LoginToSupplier?supplierType=101&gId=6785&cId=2", "FISHING"),
    "CHUYÊN GIA SĂN RỒNG": ("/Account/LoginToSupplier?supplierType=101&gId=3288&cId=2", "FISHING"),
    "JACKPOT VUA ĐẠI DƯƠNG": ("/Account/LoginToSupplier?supplierType=101&gId=5638&cId=2", "FISHING"),
    "KHỦNG LONG 2": ("/Account/LoginToSupplier?supplierType=101&gId=5212&cId=2", "FISHING"),
    "TIỀN LONG ĐÁNH CÁ": ("/Account/LoginToSupplier?supplierType=101&gId=3286&cId=2", "FISHING"),
}

# Các hàm hỗ trợ
class ProxyHandler:
    def __init__(self, api_key):
        self.api_key = api_key

    def change_ip_using_api(self, retry_limit=3):
        url = f"https://app.proxyno1.com/api/change-key-ip/{self.api_key}"
        headers = {"Accept": "application/json", "Content-Type": "application/json"}
        retry_count = 0
        while retry_count < retry_limit:
            try:
                response = requests.get(url, headers=headers, timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    if data.get('status', 1) == 0:
                        time.sleep(10)
                        return True
                    else:
                        error_msg = data.get('message', 'Không có thông tin lỗi')
                        if retry_count < retry_limit - 1:
                            match = re.search(r'Đợi (\d+) giây', error_msg)
                            wait_time = int(match.group(1)) if match else 10
                            time.sleep(wait_time)
                            retry_count += 1
                        else:
                            return False
                elif response.status_code == 429:
                    wait_time = int(response.headers.get("Retry-After", 10))
                    time.sleep(wait_time)
                    retry_count += 1
                else:
                    if retry_count < retry_limit - 1:
                        match = re.search(r'Đợi (\d+) giây', response.text)
                        wait_time = int(match.group(1)) if match else 6
                        time.sleep(wait_time)
                        retry_count += 1
                    else:
                        return False
            except requests.RequestException:
                retry_count += 1
                if retry_count < retry_limit:
                    time.sleep(5)
                else:
                    return False
        return False

operating_systems = ['Windows NT 10.0; Win64; x64', 'Windows NT 11.0; Win64; x64', 'Windows NT 11.1.0; Win64; x64', 'Windows NT 11.2.9; Win64; x64']
trinh_duyet = ['Chrome']

def random_version():
    return f"{random.randint(130, 137)}.{random.randint(0, 0)}.{random.randint(100, 999)}.{random.randint(0, 0)}"

def random_safari_version():
    major_version = random.randint(14, 15)
    minor_version = random.randint(0, 2)
    patch_version = random.randint(0, 2)
    webkit_version = f"605.1.{random.randint(1, 999)}"
    return f"{major_version}.{minor_version}.{patch_version}/{webkit_version}"

browsers = {
    'Chrome': [random_version() for _ in range(10)],
    'Firefox': [f"{random.randint(50, 99)}.{random.randint(0, 999)}" for _ in range(10)],
    'Safari': [random_safari_version() for _ in range(10)],
    'Edge': [random_version() for _ in range(10)],
    'Opera': [random_version() for _ in range(10)]
}

def generate_random_user_agent():
    os_ = random.choice(operating_systems)
    browser_name = random.choice(trinh_duyet)
    browser_version = random.choice(browsers[browser_name])
    if browser_name in ['Chrome', 'Opera']:
        return f'Mozilla/5.0 ({os_}) AppleWebKit/537.36 (KHTML, like Gecko) {browser_name}/{browser_version} Safari/537.36'
    elif browser_name == 'Firefox':
        return f'Mozilla/5.0 ({os_}; rv:{browser_version}) Gecko/20100101 Firefox,/{browser_version}'
    elif browser_name == 'Safari':
        version, safari = browser_version.split('/')
        return f'Mozilla/5.0 ({os_}) AppleWebKit/{safari} (KHTML, like Gecko) Version/{version} Safari/{safari}'
    elif browser_name == 'Edge':
        return f'Mozilla/5.0 ({os_}) AppleWebKit/537.36 (KHTML, like Gecko) Edg/{browser_version}'

def check_proxy(proxy, proxy_handler, retry_limit=3):
    attempt = 0
    while attempt < retry_limit:
        try:
            response = requests.get('https://www.google.com', proxies={"http": proxy, "https": proxy}, timeout=20)
            if response.status_code == 200:
                return True
        except requests.RequestException:
            pass
        if proxy_handler.change_ip_using_api():
            attempt += 1
        else:
            return False
    return False

def decode_base64_to_image(base64_str):
    image_data = base64.b64decode(base64_str)
    image_buffer = BytesIO(image_data)
    return Image.open(image_buffer)

def demo_imagetotext(image):
    text = pytesseract.image_to_string(image)
    text = text.replace('/', '').replace("\n", '')
    return text[:4]

def handle_captcha(page):
    captcha_base64 = get_captcha_base64(page)
    if captcha_base64:
        image = decode_base64_to_image(captcha_base64)
        captcha_code = demo_imagetotext(image)
        if not captcha_code:
            captcha_code = '1'
        page.fill('input[ng-model="$ctrl.code"]', captcha_code)
        time.sleep(0.5)
        return captcha_code
    return None

def get_captcha_base64(page):
    try:
        captcha_input = page.query_selector('input[ng-model="$ctrl.code"]')
        if captcha_input:
            captcha_input.click()
            time.sleep(1)
            captcha_image = page.query_selector('img[src^="data:image/png;base64,"]')
            if captcha_image:
                captcha_src = captcha_image.get_attribute("src")
                if captcha_src and captcha_src.startswith("data:image/png;base64,"):
                    return captcha_src.split(",")[1]
    except Exception:
        pass
    return None

def read_all_credentials(file_path):
    credentials = []
    with open(file_path, 'r', encoding='utf-8') as file:
        for line in file.readlines():
            parts = line.strip().split('|')
            if len(parts) >= 2:
                username, password = parts[0], parts[1]
                if len(parts) < 6 or parts[5] != "Xong":
                    credentials.append((username, password))
    return credentials

def perform_clicks(page, game_type, thread_name, username, thread=None):
    click_configs = {
        "SSBR": [
            {"position": {"x": 119, "y": 377}, "clicks": 10, "delay": 0.1},
            {"position": {"x": 462, "y": 376}, "clicks": 1, "delay": 0.3},
            {"position": {"x": 245, "y": 372}, "clicks": 5, "delay": 0.3}  # Click cược
        ],
        "SNOW&SABLE": [
            {"position": {"x": 156, "y": 379}, "clicks": 1, "delay": 1},
            {"position": {"x": 130, "y": 345}, "clicks": 2, "delay": 0.5, "double_click": True},
            {"position": {"x": 466, "y": 378}, "clicks": 1, "delay": 0.3},
            {"position": {"x": 247, "y": 372}, "clicks": 1, "delay": 0.3}
        ]
    }

    insufficient_balance = False
    try:
        logging.debug(f"Starting perform_clicks for {game_type}, username: {username}")
        if game_type == "SNOW&SABLE":
            ui_canvas = page.query_selector('canvas#uiCanvas')
            if ui_canvas and ui_canvas.is_visible():
                if thread:
                    pass
                    # thread.emit_update(username, "Phát hiện uiCanvas, nhấp vào (249, 349) để thoát", "", "", "", game_type)
                page.click('canvas#uiCanvas', position={"x": 249, "y": 349}, timeout=5000)
                time.sleep(1)
                if thread:
                    pass
                    # thread.emit_update(username, "Đã thoát uiCanvas ban đầu", "", "", "", game_type)

        if game_type not in click_configs:
            if thread:
                thread.emit_update(username, f"Game {game_type} không có trong cấu hình, dừng xử lý", "", "", "", game_type)
            raise ValueError(f"Game type {game_type} không được hỗ trợ")

        target_canvas = 'canvas#gameCanvas' if game_type == "SSBR" else 'canvas#uiCanvas'
        page.wait_for_selector(target_canvas, state='visible', timeout=5000)
        if thread:
            pass
            # thread.emit_update(username, f"Sử dụng {target_canvas} để nhấp trong {game_type}", "", "", "", game_type)

        clicks = click_configs[game_type]
        for idx, click in enumerate(clicks, 1):
            x, y = click["position"]["x"], click["position"]["y"]
            num_clicks = click["clicks"]
            delay = click["delay"]
            double_click = click.get("double_click", False) if game_type == "SNOW&SABLE" else False
            if thread:
                pass
                # thread.emit_update(username, f"Điểm {idx}: Nhấp {num_clicks} lần tại ({x}, {y})" +
                #                   (" (click đúp)" if double_click else ""), "", "", "", game_type)

            if double_click and num_clicks >= 2:
                try:
                    page.click(target_canvas, position={"x": x, "y": y}, timeout=5000)
                    time.sleep(0.05)
                    page.click(target_canvas, position={"x": x, "y": y}, timeout=5000)
                    if thread:
                        pass
                        # thread.emit_update(username, f"Đã thực hiện click đúp tại ({x}, {y})", "", "", "", game_type)
                except:
                    if thread:
                        pass
                        # thread.emit_update(username, f"Click đúp thất bại tại ({x}, {y}), dùng JavaScript", "", "", "", game_type)
                    page.evaluate(f"""
                        ({{x, y}}) => {{
                            const canvas = document.query_selector('{target_canvas}');
                            const click1 = new MouseEvent('click', {{bubbles: true, cancelable: true, clientX: x, clientY: y}});
                            const click2 = new MouseEvent('click', {{bubbles: true, cancelable: true, clientX: x, clientY: y}});
                            canvas.dispatchEvent(click1);
                            setTimeout(() => canvas.dispatchEvent(click2), 50);
                        }}
                    """, {"x": x, "y": y})
                time.sleep(delay)
            else:
                for i in range(num_clicks):
                    try:
                        page.click(target_canvas, position={"x": x, "y": y}, timeout=5000)
                        # Kiểm tra "Không đủ tiền" ngay sau lần click đầu tiên ở điểm 3 của SSBR
                        if game_type == "SSBR" and idx == 3 and i == 0:
                            dialog = page.query_selector('div.titan-simple-dialog__dialog')
                            if dialog and "Không đủ tiền" in dialog.inner_text():
                                if thread:
                                    thread.emit_update(username, "Không đủ tiền để cược", "", "", "", game_type)
                                ok_button = page.query_selector('p.titan-simple-dialog__button_primary_mono span')
                                if ok_button and ok_button.inner_text() == "OK":
                                    page.click('p.titan-simple-dialog__button_primary_mono', timeout=5000)
                                    time.sleep(1)
                                insufficient_balance = True
                                return not insufficient_balance  # Thoát sớm nếu không đủ tiền
                    except:
                        if thread:
                            pass
                            # thread.emit_update(username, f"Nhấp thông thường thất bại tại ({x}, {y}), dùng JavaScript", "", "", "", game_type)
                        page.evaluate(f"""
                            ({{x, y}}) => {{
                                const canvas = document.query_selector('{target_canvas}');
                                const event = new MouseEvent('click', {{
                                    bubbles: true,
                                    cancelable: true,
                                    clientX: x,
                                    clientY: y
                                }});
                                canvas.dispatchEvent(event);
                            }}
                        """, {"x": x, "y": y})
                    time.sleep(delay)

        return not insufficient_balance
    except Exception as e:
        logging.error(f"Error in perform_clicks: {str(e)}")
        if thread:
            thread.emit_update(username, f"Lỗi khi nhấp: {str(e)}", "", "", "", game_type)
        # page.screenshot(path=f"error_{game_type}_{username}.png")
        raise
    finally:
        logging.debug(f"Finished perform_clicks for {username}")

def SSBR(page, link, username, password, access_token, browser, game_type="SSBR", thread=None, mode="Lixi API"):
    thread_name = threading.current_thread().name
    base_url = link.split('/Account/LoginToSupplier')[0]
    max_retries = 3
    retry_count = 0
    selector_found = False

    if thread:
        thread.emit_update(username, f"Chơi Game: {game_type}", "", "", "", game_type)

    while retry_count < max_retries and not selector_found:
        try:
            clock_element = page.wait_for_selector('span#titan-infobar-clock-text', timeout=30000)
            if clock_element:
                selector_found = True
                if thread:
                    thread.emit_update(username, "Đang cược", "", "", "", game_type)
        except Exception as e:
            retry_count += 1
            if retry_count < max_retries:
                page.reload()
                time.sleep(1)
            else:
                if thread:
                    thread.emit_update(username, f"Timeout khi tìm selector: {str(e)}", "", "", "", game_type)
                return False

    if selector_found:
        try:
            if thread:
                thread.emit_update(username, "Tìm canvas#gameCanvas hoặc uiCanvas", "", "", "", game_type)
            insufficient_balance = not perform_clicks(page, game_type, thread_name, username, thread)

            time.sleep(1)

            if mode == "Lixi tay":
                handle_activity_list(page, base_url, username, password, game_type, thread)
                browser.close()
                return True

            if mode == "Lixi API":
                session = requests.Session()
                headers = {
                    "Accept": "application/json",
                    "Content-Type": "application/json",
                    "User-Agent": generate_random_user_agent(),
                    "Authorization": f"Bearer {access_token}"
                }
                post_bet_balance = None
                balance_api_url = base_url + "/api/1.0/member/balance"
                try:
                    response = session.get(balance_api_url, headers=headers, timeout=10)
                    if response.status_code == 200:
                        if not response.text.strip():
                            raise Exception("Phản hồi API rỗng")
                        balance_data = response.json()
                        result = balance_data.get("Result", {})
                        post_bet_balance = float(result.get("Balance", 0))
                    else:
                        raise Exception(f"Không lấy được số dư sau đặt cược")
                except Exception as e:
                    if thread:
                        thread.emit_update(username, f"Lỗi lấy số dư sau đặt cược: {str(e)}", "", "", "", game_type)
                    return False

                withdraw_api_url = base_url + "/api/1.0/withdraw/initDigitalBank"
                try:
                    response = session.post(withdraw_api_url, headers=headers, json={}, timeout=10)
                    if response.status_code != 200 and thread:
                        thread.emit_update(username, f"Gọi API withdraw thất bại, mã lỗi: {response.status_code}", "", "", "", game_type)
                except Exception as e:
                    if thread:
                        thread.emit_update(username, f"Lỗi API withdraw: {str(e)}", "", "", "", game_type)

                lixi_total = 0.0
                get_red_envelop_list = base_url + "/api/0.0/RedEnvelope/GetRedEnvelopList"
                red_envelope_received = base_url + "/api/1.0/redEnvelope/received"
                retry_count = 3
                has_lixi = False

                for attempt in range(retry_count):
                    try:
                        response = session.post(get_red_envelop_list, headers=headers, timeout=10)
                        if response.status_code == 200:
                            if not response.text.strip():
                                break
                            red_envelop_list_data = response.json()
                            if isinstance(red_envelop_list_data, list) and len(red_envelop_list_data) > 0:
                                has_lixi = True
                                for red_envelop in red_envelop_list_data:
                                    id_from_list = red_envelop.get("Id")
                                    if id_from_list:
                                        payload = {"id": id_from_list}
                                        response_red_envelope = session.post(
                                            red_envelope_received, headers=headers, json=payload, timeout=10
                                        )
                                        if response_red_envelope.status_code == 200:
                                            amount = red_envelop.get("Amount")
                                            if amount:
                                                lixi_total += float(amount)
                                break
                            else:
                                break
                        else:
                            if attempt < retry_count - 1:
                                time.sleep(5)
                            else:
                                raise Exception(f"Không lấy được danh sách hồng bao, mã lỗi: {response.status_code}")
                    except Exception as e:
                        if attempt < retry_count - 1:
                            time.sleep(5)
                        else:
                            if thread:
                                thread.emit_update(username, f"Lỗi API hồng bao: {str(e)}", "", "", "", game_type)
                            has_lixi = False
                            break

                lixi = lixi_total if has_lixi else "Đell có LIXI"
                final_balance = None
                max_balance_retries = 5
                for attempt in range(max_balance_retries):
                    try:
                        response = session.get(balance_api_url, headers=headers, timeout=10)
                        if response.status_code == 200:
                            if not response.text.strip():
                                raise Exception("Phản hồi API rỗng")
                            balance_data = response.json()
                            result = balance_data.get("Result", {})
                            final_balance = float(result.get("Balance", 0))
                            break
                        else:
                            raise Exception(f"Không lấy được số dư sau lì xì, mã lỗi: {response.status_code}")
                    except Exception as e:
                        if attempt < max_balance_retries - 1:
                            time.sleep(5)
                        else:
                            if thread:
                                thread.emit_update(username, f"Lỗi API số dư sau lì xì: {str(e)}", "", "", "", game_type)
                            return False

                status = "Xong"
                if post_bet_balance is not None and final_balance is not None and not has_lixi and final_balance != post_bet_balance:
                    if thread:
                        thread.emit_update(username, f"Số dư thay đổi sau khi đặt cược (sau: {post_bet_balance}, cuối: {final_balance})", "", "", "", game_type)
                if thread:
                    thread.emit_update(username, status, str(post_bet_balance), str(final_balance), str(lixi), game_type)
            else:  # mode == "Chỉ cược"
                post_bet_balance = "N/A"
                final_balance = "N/A"
                lixi = "N/A"
                status = "Xong"
                if thread:
                    thread.emit_update(username, status, post_bet_balance, final_balance, lixi, game_type)

            with file_lock:
                with open('taikhoan.txt', 'r', encoding='utf-8') as file:
                    lines = file.readlines()
                updated_lines = []
                for line in lines:
                    parts = line.strip().split('|')
                    if len(parts) >= 2 and parts[0] == username and parts[1] == password:
                        if len(parts) >= 6 and parts[5] == "Xong":
                            updated_lines.append(line)
                        else:
                            updated_lines.append(f"{username}|{password}||{final_balance}|{lixi}|{status}\n")
                    else:
                        updated_lines.append(line)
                with open('taikhoan.txt', 'w', encoding='utf-8') as file:
                    file.writelines(updated_lines)
            return True

        except Exception as e:
            if thread:
                thread.emit_update(username, f"Lỗi xử lý {game_type}: {str(e)}", "", "", "", game_type)
            return False
    else:
        if thread:
            thread.emit_update(username, "Không tìm thấy selector, dừng xử lý!", "", "", "", game_type)
        return False

def CUON_TIEN(page, link, username, password, access_token, browser, thread=None, mode="Lixi API", click_count=1):
    thread_name = threading.current_thread().name
    base_url = link.split('/Account/LoginToSupplier')[0]
    game_type = "CUON_TIEN"

    try:
        logging.info(f"[{thread_name}] Bắt đầu xử lý trò chơi {game_type}")

        # Chờ canvas tải hoàn tất để xác nhận trạng thái trang
        logging.info("Chờ canvas tải hoàn tất sau khi đăng nhập")
        page.wait_for_selector('canvas', state='visible', timeout=30000)
        page.wait_for_load_state('networkidle', timeout=30000)

        # Kiểm tra tất cả canvas trên trang
        canvases = page.query_selector_all('canvas')
        logging.info(f"Tìm thấy {len(canvases)} phần tử canvas")
        for i, canvas in enumerate(canvases):
            logging.info(f"Canvas {i}: hiển thị={canvas.is_visible()}, id={canvas.get_attribute('id')}, class={canvas.get_attribute('class')}")

        if not canvases:
            logging.error("Không tìm thấy canvas")
            if thread:
                thread.emit_update(username, "Lỗi: Không tìm thấy canvas", "", "", "", game_type)
            return False

        # Đợi 2 giây để đảm bảo trang sẵn sàng
        logging.info("Đợi 2 giây trước khi thực hiện click")
        time.sleep(2)

        # Thực hiện click theo số lần được chỉ định
        for i in range(click_count):
            logging.info(f"Thực hiện click lần {i+1}/{click_count} tại (443, 385) cho {game_type}")
            page.click('body', position={'x': 443, 'y': 385})
            time.sleep(0.3)
            page.keyboard.press('Space')
            logging.info(f"Đã nhấn phím Space lần {i+1}/{click_count} cho {game_type}")
            time.sleep(1)
            if thread:
                thread.emit_update(username, f"Đã thực hiện click lần {i+1}/{click_count}", "", "", "", game_type)

        if mode == "Lixi tay":
            handle_activity_list(page, base_url, username, password, game_type, thread)
            browser.close()
            return True

        if mode == "Lixi API":
            session = requests.Session()
            headers = {
                "Accept": "application/json",
                "Content-Type": "application/json",
                "User-Agent": generate_random_user_agent(),
                "Authorization": f"Bearer {access_token}"
            }
            post_bet_balance = None
            balance_api_url = base_url + "/api/1.0/member/balance"
            try:
                response = session.get(balance_api_url, headers=headers, timeout=10)
                if response.status_code == 200:
                    if not response.text.strip():
                        raise Exception("Phản hồi API rỗng")
                    balance_data = response.json()
                    result = balance_data.get("Result", {})
                    post_bet_balance = float(result.get("Balance", 0))
                else:
                    raise Exception(f"Không lấy được số dư sau đặt cược")
            except Exception as e:
                if thread:
                    thread.emit_update(username, f"Lỗi lấy số dư sau đặt cược: {str(e)}", "", "", "", game_type)
                return False

            withdraw_api_url = base_url + "/api/1.0/withdraw/initDigitalBank"
            try:
                response = session.post(withdraw_api_url, headers=headers, json={}, timeout=10)
                if response.status_code != 200 and thread:
                    thread.emit_update(username, f"Gọi API withdraw thất bại, mã lỗi: {response.status_code}", "", "", "", game_type)
            except Exception as e:
                if thread:
                    thread.emit_update(username, f"Lỗi API withdraw: {str(e)}", "", "", "", game_type)

            lixi_total = 0.0
            get_red_envelop_list = base_url + "/api/0.0/RedEnvelope/GetRedEnvelopList"
            red_envelope_received = base_url + "/api/1.0/redEnvelope/received"
            retry_count = 3
            has_lixi = False

            for attempt in range(retry_count):
                try:
                    response = session.post(get_red_envelop_list, headers=headers, timeout=10)
                    if response.status_code == 200:
                        if not response.text.strip():
                            break
                        red_envelop_list_data = response.json()
                        if isinstance(red_envelop_list_data, list) and len(red_envelop_list_data) > 0:
                            has_lixi = True
                            for red_envelop in red_envelop_list_data:
                                id_from_list = red_envelop.get("Id")
                                if id_from_list:
                                    payload = {"id": id_from_list}
                                    response_red_envelope = session.post(
                                        red_envelope_received, headers=headers, json=payload, timeout=10
                                    )
                                    if response_red_envelope.status_code == 200:
                                        amount = red_envelop.get("Amount")
                                        if amount:
                                            lixi_total += float(amount)
                            break
                        else:
                            break
                    else:
                        if attempt < retry_count - 1:
                            time.sleep(5)
                        else:
                            raise Exception(f"Không lấy được danh sách hồng bao, mã lỗi: {response.status_code}")
                except Exception as e:
                    if attempt < retry_count - 1:
                        time.sleep(5)
                    else:
                        if thread:
                            thread.emit_update(username, f"Lỗi API hồng bao: {str(e)}", "", "", "", game_type)
                        has_lixi = False
                        break

            lixi = lixi_total if has_lixi else "Đell có LIXI"
            final_balance = None
            max_balance_retries = 5
            for attempt in range(max_balance_retries):
                try:
                    response = session.get(balance_api_url, headers=headers, timeout=10)
                    if response.status_code == 200:
                        if not response.text.strip():
                            raise Exception("Phản hồi API rỗng")
                        balance_data = response.json()
                        result = balance_data.get("Result", {})
                        final_balance = float(result.get("Balance", 0))
                        break
                    else:
                        raise Exception(f"Không lấy được số dư sau lì xì, mã lỗi: {response.status_code}")
                except Exception as e:
                    if attempt < max_balance_retries - 1:
                        time.sleep(5)
                    else:
                        if thread:
                            thread.emit_update(username, f"Lỗi API số dư sau lì xì: {str(e)}", "", "", "", game_type)
                        return False

            status = "Xong"
            if post_bet_balance is not None and final_balance is not None and not has_lixi and final_balance != post_bet_balance:
                if thread:
                    thread.emit_update(username, f"Số dư thay đổi sau khi đặt cược (sau: {post_bet_balance}, cuối: {final_balance})", "", "", "", game_type)
            if thread:
                thread.emit_update(username, status, str(post_bet_balance), str(final_balance), str(lixi), game_type)
        else:  # mode == "Chỉ cược"
            post_bet_balance = "N/A"
            final_balance = "N/A"
            lixi = "N/A"
            status = "Xong"
            if thread:
                thread.emit_update(username, status, post_bet_balance, final_balance, lixi, game_type)

        with file_lock:
            with open('taikhoan.txt', 'r', encoding='utf-8') as file:
                lines = file.readlines()
            updated_lines = []
            for line in lines:
                parts = line.strip().split('|')
                if len(parts) >= 2 and parts[0] == username and parts[1] == password:
                    if len(parts) >= 6 and parts[5] == "Xong":
                        updated_lines.append(line)
                    else:
                        updated_lines.append(f"{username}|{password}||{final_balance}|{lixi}|{status}\n")
                else:
                    updated_lines.append(line)
            with open('taikhoan.txt', 'w', encoding='utf-8') as file:
                file.writelines(updated_lines)
        return True

    except Exception as e:
        if thread:
            thread.emit_update(username, f"Lỗi xử lý {game_type}: {str(e)}", "", "", "", game_type)
        return False

def THAN_LONG(page, link, username, password, access_token, browser, thread=None, mode="Lixi API", click_count=4):
    thread_name = threading.current_thread().name
    base_url = link.split('/Account/LoginToSupplier')[0]
    game_type = "THAN_LONG"

    try:
        logging.info(f"[{thread_name}] Bắt đầu xử lý trò chơi {game_type}")

        # Chờ canvas tải hoàn tất để xác nhận trạng thái trang
        logging.info("Chờ canvas tải hoàn tất sau khi đăng nhập")
        page.wait_for_selector('canvas', state='visible', timeout=30000)
        page.wait_for_load_state('networkidle', timeout=30000)

        # Kiểm tra tất cả canvas trên trang
        canvases = page.query_selector_all('canvas')
        logging.info(f"Tìm thấy {len(canvases)} phần tử canvas")
        for i, canvas in enumerate(canvases):
            logging.info(f"Canvas {i}: hiển thị={canvas.is_visible()}, id={canvas.get_attribute('id')}, class={canvas.get_attribute('class')}")

        if not canvases:
            logging.error("Không tìm thấy canvas")
            if thread:
                thread.emit_update(username, "Lỗi: Không tìm thấy canvas", "", "", "", game_type)
            return False

        # Đợi 2 giây để đảm bảo trang sẵn sàng
        logging.info("Đợi 2 giây trước khi thực hiện click")
        time.sleep(2)


        # Tọa độ click cho THAN_LONG
        click_positions = [
            {'x': 249, 'y': 448},
            {'x': 173, 'y': 422},
            {'x': 173, 'y': 422},
            {'x': 237, 'y': 386}
        ]

        # Kiểm tra click_count
        logging.info(f"Giá trị click_count: {click_count}")
        if click_count != 4:
            logging.warning(f"click_count không bằng 3 ({click_count}), đặt lại thành 3")
            click_count = 4

        # Thực hiện các click theo thứ tự
        for i, position in enumerate(click_positions[:click_count]):
            logging.info(f"Thực hiện click lần {i+1}/{click_count} tại ({position['x']}, {position['y']}) cho {game_type}")
            page.click('body', position=position)
            if thread:
                thread.emit_update(username, f"Đã thực hiện click lần {i+1}/{click_count}", "", "", "", game_type)

            # Điều chỉnh thời gian chờ
            if i == 0:  # Sau click đầu tiên, chờ 2 giây
                time.sleep(2)
            elif i == 1:  # Sau click thứ hai, chờ 0.5 giây
                time.sleep(1)
            elif i == 2:  # Sau click thứ hai, chờ 0.5 giây
                time.sleep(1)
            elif i == 3:  # Sau click thứ hai, chờ 0.5 giây
                time.sleep(1)
            # Sau click thứ ba, không chờ thêm mà nhấn Space

        # Nhấn phím Space sau click thứ ba
        logging.info(f"Đã nhấn phím Space cho {game_type}")
        page.keyboard.press('Space')
        time.sleep(0.5)  # Chờ 0.5 giây sau khi nhấn Space
        if thread:
            thread.emit_update(username, "Đã nhấn phím Space", "", "", "", game_type)

        if mode == "Lixi tay":
            handle_activity_list(page, base_url, username, password, game_type, thread)
            browser.close()
            return True

        if mode == "Lixi API":
            session = requests.Session()
            headers = {
                "Accept": "application/json",
                "Content-Type": "application/json",
                "User-Agent": generate_random_user_agent(),
                "Authorization": f"Bearer {access_token}"
            }
            post_bet_balance = None
            balance_api_url = base_url + "/api/1.0/member/balance"
            try:
                response = session.get(balance_api_url, headers=headers, timeout=10)
                if response.status_code == 200:
                    if not response.text.strip():
                        raise Exception("Phản hồi API rỗng")
                    balance_data = response.json()
                    result = balance_data.get("Result", {})
                    post_bet_balance = float(result.get("Balance", 0))
                else:
                    raise Exception(f"Không lấy được số dư sau đặt cược")
            except Exception as e:
                if thread:
                    thread.emit_update(username, f"Lỗi lấy số dư sau đặt cược: {str(e)}", "", "", "", game_type)
                return False

            withdraw_api_url = base_url + "/api/1.0/withdraw/initDigitalBank"
            try:
                response = session.post(withdraw_api_url, headers=headers, json={}, timeout=10)
                if response.status_code != 200 and thread:
                    thread.emit_update(username, f"Gọi API withdraw thất bại, mã lỗi: {response.status_code}", "", "", "", game_type)
            except Exception as e:
                if thread:
                    thread.emit_update(username, f"Lỗi API withdraw: {str(e)}", "", "", "", game_type)

            lixi_total = 0.0
            get_red_envelop_list = base_url + "/api/0.0/RedEnvelope/GetRedEnvelopList"
            red_envelope_received = base_url + "/api/1.0/redEnvelope/received"
            retry_count = 3
            has_lixi = False

            for attempt in range(retry_count):
                try:
                    response = session.post(get_red_envelop_list, headers=headers, timeout=10)
                    if response.status_code == 200:
                        if not response.text.strip():
                            break
                        red_envelop_list_data = response.json()
                        if isinstance(red_envelop_list_data, list) and len(red_envelop_list_data) > 0:
                            has_lixi = True
                            for red_envelop in red_envelop_list_data:
                                id_from_list = red_envelop.get("Id")
                                if id_from_list:
                                    payload = {"id": id_from_list}
                                    response_red_envelope = session.post(
                                        red_envelope_received, headers=headers, json=payload, timeout=10
                                    )
                                    if response_red_envelope.status_code == 200:
                                        amount = red_envelop.get("Amount")
                                        if amount:
                                            lixi_total += float(amount)
                            break
                        else:
                            break
                    else:
                        if attempt < retry_count - 1:
                            time.sleep(5)
                        else:
                            raise Exception(f"Không lấy được danh sách hồng bao, mã lỗi: {response.status_code}")
                except Exception as e:
                    if attempt < retry_count - 1:
                        time.sleep(5)
                    else:
                        if thread:
                            thread.emit_update(username, f"Lỗi API hồng bao: {str(e)}", "", "", "", game_type)
                        has_lixi = False
                        break

            lixi = lixi_total if has_lixi else "Đell có LIXI"
            final_balance = None
            max_balance_retries = 5
            for attempt in range(max_balance_retries):
                try:
                    response = session.get(balance_api_url, headers=headers, timeout=10)
                    if response.status_code == 200:
                        if not response.text.strip():
                            raise Exception("Phản hồi API rỗng")
                        balance_data = response.json()
                        result = balance_data.get("Result", {})
                        final_balance = float(result.get("Balance", 0))
                        break
                    else:
                        raise Exception(f"Không lấy được số dư sau lì xì, mã lỗi: {response.status_code}")
                except Exception as e:
                    if attempt < max_balance_retries - 1:
                        time.sleep(5)
                    else:
                        if thread:
                            thread.emit_update(username, f"Lỗi API số dư sau lì xì: {str(e)}", "", "", "", game_type)
                        return False

            status = "Xong"
            if post_bet_balance is not None and final_balance is not None and not has_lixi and final_balance != post_bet_balance:
                if thread:
                    thread.emit_update(username, f"Số dư thay đổi sau khi đặt cược (sau: {post_bet_balance}, cuối: {final_balance})", "", "", "", game_type)
            if thread:
                thread.emit_update(username, status, str(post_bet_balance), str(final_balance), str(lixi), game_type)
        else:  # mode == "Chỉ cược"
            post_bet_balance = "N/A"
            final_balance = "N/A"
            lixi = "N/A"
            status = "Xong"
            if thread:
                thread.emit_update(username, status, post_bet_balance, final_balance, lixi, game_type)

        with file_lock:
            with open('taikhoan.txt', 'r', encoding='utf-8') as file:
                lines = file.readlines()
            updated_lines = []
            for line in lines:
                parts = line.strip().split('|')
                if len(parts) >= 2 and parts[0] == username and parts[1] == password:
                    if len(parts) >= 6 and parts[5] == "Xong":
                        updated_lines.append(line)
                    else:
                        updated_lines.append(f"{username}|{password}||{final_balance}|{lixi}|{status}\n")
                else:
                    updated_lines.append(line)
            with open('taikhoan.txt', 'w', encoding='utf-8') as file:
                file.writelines(updated_lines)
        return True

    except Exception as e:
        if thread:
            thread.emit_update(username, f"Lỗi xử lý {game_type}: {str(e)}", "", "", "", game_type)
        return False

def JDB_KEONO_0_4(page, link, username, password, access_token, browser, thread=None, mode="Lixi API", selected_game_type="JDB_KEONO_0.4"):
    thread_name = threading.current_thread().name
    base_url = link.split('/Account/LoginToSupplier')[0]
    max_retries = 3
    retry_count = 0
    selector_found = False
    game_type = selected_game_type  # Sử dụng selected_game_type thay vì gán cứng

    while retry_count < max_retries and not selector_found:
        try:
            page.wait_for_selector('img[src*="https://achvui1688.zyfira69.com/api/icon"]', timeout=30000)
            selector_found = True
        except Exception as e:
            retry_count += 1
            if retry_count < max_retries:
                page.reload()
                time.sleep(1)
            else:
                if thread:
                    thread.emit_update(username, f"Timeout khi tìm selector: {str(e)}", "", "", "", game_type)
                return False

    if selector_found:
        try:
            # Thực hiện các click
            page.click('body', position={'x': 358, 'y': 450})
            time.sleep(2.5)
            page.click('body', position={'x': 232, 'y': 437})
            time.sleep(0.5)

            if mode == "Lixi tay":
                handle_activity_list(page, base_url, username, password, game_type, thread)
                browser.close()
                return True

            if mode == "Lixi API":
                session = requests.Session()
                headers = {
                    "Accept": "application/json",
                    "Content-Type": "application/json",
                    "User-Agent": generate_random_user_agent(),
                    "Authorization": f"Bearer {access_token}"
                }
                post_bet_balance = None
                balance_api_url = base_url + "/api/1.0/member/balance"
                try:
                    response = session.get(balance_api_url, headers=headers, timeout=10)
                    if response.status_code == 200:
                        if not response.text.strip():
                            raise Exception("Phản hồi API rỗng")
                        balance_data = response.json()
                        result = balance_data.get("Result", {})
                        post_bet_balance = float(result.get("Balance", 0))
                    else:
                        raise Exception(f"Không lấy được số dư sau đặt cược")
                except Exception as e:
                    if thread:
                        thread.emit_update(username, f"Lỗi lấy số dư sau đặt cược: {str(e)}", "", "", "", game_type)
                    return False

                withdraw_api_url = base_url + "/api/1.0/withdraw/initDigitalBank"
                try:
                    response = session.post(withdraw_api_url, headers=headers, json={}, timeout=10)
                    if response.status_code != 200 and thread:
                        thread.emit_update(username, f"Gọi API withdraw thất bại, mã lỗi: {response.status_code}", "", "", "", game_type)
                except Exception as e:
                    if thread:
                        thread.emit_update(username, f"Lỗi API withdraw: {str(e)}", "", "", "", game_type)

                lixi_total = 0.0
                get_red_envelop_list = base_url + "/api/0.0/RedEnvelope/GetRedEnvelopList"
                red_envelope_received = base_url + "/api/1.0/redEnvelope/received"
                retry_count = 3
                has_lixi = False

                for attempt in range(retry_count):
                    try:
                        response = session.post(get_red_envelop_list, headers=headers, timeout=10)
                        if response.status_code == 200:
                            if not response.text.strip():
                                break
                            red_envelop_list_data = response.json()
                            if isinstance(red_envelop_list_data, list) and len(red_envelop_list_data) > 0:
                                has_lixi = True
                                for red_envelop in red_envelop_list_data:
                                    id_from_list = red_envelop.get("Id")
                                    if id_from_list:
                                        payload = {"id": id_from_list}
                                        response_red_envelope = session.post(
                                            red_envelope_received, headers=headers, json=payload, timeout=10
                                        )
                                        if response_red_envelope.status_code == 200:
                                            amount = red_envelop.get("Amount")
                                            if amount:
                                                lixi_total += float(amount)
                                break
                            else:
                                break
                        else:
                            if attempt < retry_count - 1:
                                time.sleep(5)
                            else:
                                raise Exception(f"Không lấy được danh sách hồng bao, mã lỗi: {response.status_code}")
                    except Exception as e:
                        if attempt < retry_count - 1:
                            time.sleep(5)
                        else:
                            if thread:
                                thread.emit_update(username, f"Lỗi API hồng bao: {str(e)}", "", "", "", game_type)
                            has_lixi = False
                            break

                lixi = lixi_total if has_lixi else "Đell có LIXI"
                final_balance = None
                max_balance_retries = 5
                for attempt in range(max_balance_retries):
                    try:
                        response = session.get(balance_api_url, headers=headers, timeout=10)
                        if response.status_code == 200:
                            if not response.text.strip():
                                raise Exception("Phản hồi API rỗng")
                            balance_data = response.json()
                            result = balance_data.get("Result", {})
                            final_balance = float(result.get("Balance", 0))
                            break
                        else:
                            raise Exception(f"Không lấy được số dư sau lì xì, mã lỗi: {response.status_code}")
                    except Exception as e:
                        if attempt < max_balance_retries - 1:
                            time.sleep(5)
                        else:
                            if thread:
                                thread.emit_update(username, f"Lỗi API số dư sau lì xì: {str(e)}", "", "", "", game_type)
                            return False

                status = "Xong"
                if post_bet_balance is not None and final_balance is not None and not has_lixi and final_balance != post_bet_balance:
                    if thread:
                        thread.emit_update(username, f"Số dư thay đổi sau khi đặt cược (sau: {post_bet_balance}, cuối: {final_balance})", "", "", "", game_type)
                if thread:
                    thread.emit_update(username, status, str(post_bet_balance), str(final_balance), str(lixi), game_type)
            else:  # mode == "Chỉ cược"
                post_bet_balance = "N/A"
                final_balance = "N/A"
                lixi = "N/A"
                status = "Xong"
                if thread:
                    thread.emit_update(username, status, post_bet_balance, final_balance, lixi, game_type)

            with file_lock:
                with open('taikhoan.txt', 'r', encoding='utf-8') as file:
                    lines = file.readlines()
                updated_lines = []
                for line in lines:
                    parts = line.strip().split('|')
                    if len(parts) >= 2 and parts[0] == username and parts[1] == password:
                        if len(parts) >= 6 and parts[5] == "Xong":
                            updated_lines.append(line)
                        else:
                            updated_lines.append(f"{username}|{password}||{final_balance}|{lixi}|{status}\n")
                    else:
                        updated_lines.append(line)
                with open('taikhoan.txt', 'w', encoding='utf-8') as file:
                    file.writelines(updated_lines)
            return True

        except Exception as e:
            if thread:
                thread.emit_update(username, f"Lỗi xử lý {game_type}: {str(e)}", "", "", "", game_type)
            return False
    else:
        if thread:
            thread.emit_update(username, "Không tìm thấy selector, dừng xử lý!", "", "", "", game_type)
        return False

def JDB_KBCC_0_25(page, link, username, password, access_token, browser, thread=None, mode="Lixi API"):
    thread_name = threading.current_thread().name
    base_url = link.split('/Account/LoginToSupplier')[0]
    max_retries = 3
    retry_count = 0
    selector_found = False
    game_type = "JDB_KBCC_0.25"

    while retry_count < max_retries and not selector_found:
        try:
            page.wait_for_selector('img[src*="https://achvui1688.zyfira69.com/api/icon"]', timeout=30000)
            selector_found = True
        except Exception as e:
            retry_count += 1
            if retry_count < max_retries:
                page.reload()
                time.sleep(1)
            else:
                if thread:
                    thread.emit_update(username, f"Timeout khi tìm selector: {str(e)}", "", "", "", game_type)
                return False

    if selector_found:
        try:
            page.click('body', position={'x': 179, 'y': 442})
            time.sleep(2.5)
            # Thực hiện 5 lần click vào tọa độ đầu tiên
            for _ in range(7):
                page.click('body', position={'x': 179, 'y': 442})
                time.sleep(0.3)  # Thêm độ trễ nhỏ giữa các click để đảm bảo ổn định
            # Click vào tọa độ thứ hai
            page.click('body', position={'x': 232, 'y': 437})
            time.sleep(0.5)
            if mode == "Lixi tay":
                handle_activity_list(page, base_url, username, password, game_type, thread)
                browser.close()
                return True

            if mode == "Lixi API":
                session = requests.Session()
                headers = {
                    "Accept": "application/json",
                    "Content-Type": "application/json",
                    "User-Agent": generate_random_user_agent(),
                    "Authorization": f"Bearer {access_token}"
                }
                post_bet_balance = None
                balance_api_url = base_url + "/api/1.0/member/balance"
                try:
                    response = session.get(balance_api_url, headers=headers, timeout=10)
                    if response.status_code == 200:
                        if not response.text.strip():
                            raise Exception("Phản hồi API rỗng")
                        balance_data = response.json()
                        result = balance_data.get("Result", {})
                        post_bet_balance = float(result.get("Balance", 0))
                    else:
                        raise Exception(f"Không lấy được số dư sau đặt cược")
                except Exception as e:
                    if thread:
                        thread.emit_update(username, f"Lỗi lấy số dư sau đặt cược: {str(e)}", "", "", "", game_type)
                    return False

                withdraw_api_url = base_url + "/api/1.0/withdraw/initDigitalBank"
                try:
                    response = session.post(withdraw_api_url, headers=headers, json={}, timeout=10)
                    if response.status_code != 200 and thread:
                        thread.emit_update(username, f"Gọi API withdraw thất bại, mã lỗi: {response.status_code}", "", "", "", game_type)
                except Exception as e:
                    if thread:
                        thread.emit_update(username, f"Lỗi API withdraw: {str(e)}", "", "", "", game_type)

                lixi_total = 0.0
                get_red_envelop_list = base_url + "/api/0.0/RedEnvelope/GetRedEnvelopList"
                red_envelope_received = base_url + "/api/1.0/redEnvelope/received"
                retry_count = 3
                has_lixi = False

                for attempt in range(retry_count):
                    try:
                        response = session.post(get_red_envelop_list, headers=headers, timeout=10)
                        if response.status_code == 200:
                            if not response.text.strip():
                                break
                            red_envelop_list_data = response.json()
                            if isinstance(red_envelop_list_data, list) and len(red_envelop_list_data) > 0:
                                has_lixi = True
                                for red_envelop in red_envelop_list_data:
                                    id_from_list = red_envelop.get("Id")
                                    if id_from_list:
                                        payload = {"id": id_from_list}
                                        response_red_envelope = session.post(
                                            red_envelope_received, headers=headers, json=payload, timeout=10
                                        )
                                        if response_red_envelope.status_code == 200:
                                            amount = red_envelop.get("Amount")
                                            if amount:
                                                lixi_total += float(amount)
                                break
                            else:
                                break
                        else:
                            if attempt < retry_count - 1:
                                time.sleep(5)
                            else:
                                raise Exception(f"Không lấy được danh sách hồng bao, mã lỗi: {response.status_code}")
                    except Exception as e:
                        if attempt < retry_count - 1:
                            time.sleep(5)
                        else:
                            if thread:
                                thread.emit_update(username, f"Lỗi API hồng bao: {str(e)}", "", "", "", game_type)
                            has_lixi = False
                            break

                lixi = lixi_total if has_lixi else "Đell có LIXI"
                final_balance = None
                max_balance_retries = 5
                for attempt in range(max_balance_retries):
                    try:
                        response = session.get(balance_api_url, headers=headers, timeout=10)
                        if response.status_code == 200:
                            if not response.text.strip():
                                raise Exception("Phản hồi API rỗng")
                            balance_data = response.json()
                            result = balance_data.get("Result", {})
                            final_balance = float(result.get("Balance", 0))
                            break
                        else:
                            raise Exception(f"Không lấy được số dư sau lì xì, mã lỗi: {response.status_code}")
                    except Exception as e:
                        if attempt < max_balance_retries - 1:
                            time.sleep(5)
                        else:
                            if thread:
                                thread.emit_update(username, f"Lỗi API số dư sau lì xì: {str(e)}", "", "", "", game_type)
                            return False

                status = "Xong"
                if post_bet_balance is not None and final_balance is not None and not has_lixi and final_balance != post_bet_balance:
                    if thread:
                        thread.emit_update(username, f"Số dư thay đổi sau khi đặt cược (sau: {post_bet_balance}, cuối: {final_balance})", "", "", "", game_type)
                if thread:
                    thread.emit_update(username, status, str(post_bet_balance), str(final_balance), str(lixi), game_type)
            else:  # mode == "Chỉ cược"
                post_bet_balance = "N/A"
                final_balance = "N/A"
                lixi = "N/A"
                status = "Xong"
                if thread:
                    thread.emit_update(username, status, post_bet_balance, final_balance, lixi, game_type)

            with file_lock:
                with open('taikhoan.txt', 'r', encoding='utf-8') as file:
                    lines = file.readlines()
                updated_lines = []
                for line in lines:
                    parts = line.strip().split('|')
                    if len(parts) >= 2 and parts[0] == username and parts[1] == password:
                        if len(parts) >= 6 and parts[5] == "Xong":
                            updated_lines.append(line)
                        else:
                            updated_lines.append(f"{username}|{password}||{final_balance}|{lixi}|{status}\n")
                    else:
                        updated_lines.append(line)
                with open('taikhoan.txt', 'w', encoding='utf-8') as file:
                    file.writelines(updated_lines)
            return True

        except Exception as e:
            if thread:
                thread.emit_update(username, f"Lỗi xử lý {game_type}: {str(e)}", "", "", "", game_type)
            return False
    else:
        if thread:
            thread.emit_update(username, "Không tìm thấy selector, dừng xử lý!", "", "", "", game_type)
        return False

def JDB_BCB(page, link, username, password, access_token, browser, thread=None, mode="Lixi API"):
    thread_name = threading.current_thread().name
    base_url = link.split('/Account/LoginToSupplier')[0]
    max_retries = 3
    retry_count = 0
    selector_found = False
    game_type = "JDB"

    while retry_count < max_retries and not selector_found:
        try:
            page.wait_for_selector('img[src*="https://achvui1688.zyfira69.com/api/icon"]', timeout=30000)
            selector_found = True
        except Exception as e:
            retry_count += 1
            if retry_count < max_retries:
                page.reload()
                time.sleep(1)
            else:
                if thread:
                    thread.emit_update(username, f"Timeout khi tìm selector: {str(e)}", "", "", "", game_type)
                return False

    if selector_found:
        try:
            page.click('body', position={'x': 182, 'y': 442})
            time.sleep(1)
            for i, x in enumerate([160, 179, 180, 180, 356], 1):
                page.click('body', position={'x': x, 'y': 442})
                time.sleep(0.2)
            time.sleep(0.5)
            page.click('body', position={'x': 358, 'y': 450})
            wait_time = random.uniform(1, 2)
            time.sleep(wait_time)

            if mode == "Lixi tay":
                handle_activity_list(page, base_url, username, password, game_type, thread)
                browser.close()
                return True

            if mode == "Lixi API":
                session = requests.Session()
                headers = {
                    "Accept": "application/json",
                    "Content-Type": "application/json",
                    "User-Agent": generate_random_user_agent(),
                    "Authorization": f"Bearer {access_token}"
                }
                post_bet_balance = None
                balance_api_url = base_url + "/api/1.0/member/balance"
                try:
                    response = session.get(balance_api_url, headers=headers, timeout=10)
                    if response.status_code == 200:
                        if not response.text.strip():
                            raise Exception("Phản hồi API rỗng")
                        balance_data = response.json()
                        result = balance_data.get("Result", {})
                        post_bet_balance = float(result.get("Balance", 0))
                    else:
                        raise Exception(f"Không lấy được số dư sau đặt cược")
                except Exception as e:
                    if thread:
                        thread.emit_update(username, f"Lỗi lấy số dư sau đặt cược: {str(e)}", "", "", "", game_type)
                    return False

                withdraw_api_url = base_url + "/api/1.0/withdraw/initDigitalBank"
                try:
                    response = session.post(withdraw_api_url, headers=headers, json={}, timeout=10)
                    if response.status_code != 200 and thread:
                        thread.emit_update(username, f"Gọi API withdraw thất bại, mã lỗi: {response.status_code}", "", "", "", game_type)
                except Exception as e:
                    if thread:
                        thread.emit_update(username, f"Lỗi API withdraw: {str(e)}", "", "", "", game_type)

                lixi_total = 0.0
                get_red_envelop_list = base_url + "/api/0.0/RedEnvelope/GetRedEnvelopList"
                red_envelope_received = base_url + "/api/1.0/redEnvelope/received"
                retry_count = 3
                has_lixi = False

                for attempt in range(retry_count):
                    try:
                        response = session.post(get_red_envelop_list, headers=headers, timeout=10)
                        if response.status_code == 200:
                            if not response.text.strip():
                                break
                            red_envelop_list_data = response.json()
                            if isinstance(red_envelop_list_data, list) and len(red_envelop_list_data) > 0:
                                has_lixi = True
                                for red_envelop in red_envelop_list_data:
                                    id_from_list = red_envelop.get("Id")
                                    if id_from_list:
                                        payload = {"id": id_from_list}
                                        response_red_envelope = session.post(
                                            red_envelope_received, headers=headers, json=payload, timeout=10
                                        )
                                        if response_red_envelope.status_code == 200:
                                            amount = red_envelop.get("Amount")
                                            if amount:
                                                lixi_total += float(amount)
                                break
                            else:
                                break
                        else:
                            if attempt < retry_count - 1:
                                time.sleep(5)
                            else:
                                raise Exception(f"Không lấy được danh sách hồng bao, mã lỗi: {response.status_code}")
                    except Exception as e:
                        if attempt < retry_count - 1:
                            time.sleep(5)
                        else:
                            if thread:
                                thread.emit_update(username, f"Lỗi API hồng bao: {str(e)}", "", "", "", game_type)
                            has_lixi = False
                            break

                lixi = lixi_total if has_lixi else "Đell có LIXI"
                final_balance = None
                max_balance_retries = 5
                for attempt in range(max_balance_retries):
                    try:
                        response = session.get(balance_api_url, headers=headers, timeout=10)
                        if response.status_code == 200:
                            if not response.text.strip():
                                raise Exception("Phản hồi API rỗng")
                            balance_data = response.json()
                            result = balance_data.get("Result", {})
                            final_balance = float(result.get("Balance", 0))
                            break
                        else:
                            raise Exception(f"Không lấy được số dư sau lì xì, mã lỗi: {response.status_code}")
                    except Exception as e:
                        if attempt < max_balance_retries - 1:
                            time.sleep(5)
                        else:
                            if thread:
                                thread.emit_update(username, f"Lỗi API số dư sau lì xì: {str(e)}", "", "", "", game_type)
                            return False

                status = "Xong"
                if post_bet_balance is not None and final_balance is not None and not has_lixi and final_balance != post_bet_balance:
                    if thread:
                        thread.emit_update(username, f"Số dư thay đổi sau khi đặt cược (sau: {post_bet_balance}, cuối: {final_balance})", "", "", "", game_type)
                if thread:
                    thread.emit_update(username, status, str(post_bet_balance), str(final_balance), str(lixi), game_type)
            else:  # mode == "Chỉ cược"
                post_bet_balance = "N/A"
                final_balance = "N/A"
                lixi = "N/A"
                status = "Xong"
                if thread:
                    thread.emit_update(username, status, post_bet_balance, final_balance, lixi, game_type)

            with file_lock:
                with open('taikhoan.txt', 'r', encoding='utf-8') as file:
                    lines = file.readlines()
                updated_lines = []
                for line in lines:
                    parts = line.strip().split('|')
                    if len(parts) >= 2 and parts[0] == username and parts[1] == password:
                        if len(parts) >= 6 and parts[5] == "Xong":
                            updated_lines.append(line)
                        else:
                            updated_lines.append(f"{username}|{password}||{final_balance}|{lixi}|{status}\n")
                    else:
                        updated_lines.append(line)
                with open('taikhoan.txt', 'w', encoding='utf-8') as file:
                    file.writelines(updated_lines)
            return True

        except Exception as e:
            if thread:
                thread.emit_update(username, f"Lỗi xử lý JDB_BCB: {str(e)}", "", "", "", game_type)
            return False
    else:
        if thread:
            thread.emit_update(username, "Không tìm thấy selector, dừng xử lý!", "", "", "", game_type)
        return False

def handle_post_bet_actions(page, link, username, password, access_token, browser, game_type, thread=None, mode="Lixi API"):
    base_url = link.split('/Account/LoginToSupplier')[0]

    if mode == "Lixi tay":
        handle_activity_list(page, base_url, username, password, game_type, thread)
        browser.close()
        return True

    if mode == "Lixi API":
        session = requests.Session()
        headers = {
            "Accept": "application/json",
            "Content-Type": "application/json",
            "User-Agent": generate_random_user_agent(),
            "Authorization": f"Bearer {access_token}"
        }

        # Bước 1 & 2: Gọi API balance và initDigitalBank, lặp lại 2-3 lần
        post_bet_balance = None
        balance_api_url = base_url + "/api/1.0/member/balance"
        withdraw_api_url = base_url + "/api/1.0/withdraw/initDigitalBank"
        max_init_attempts = 3  # Lặp lại 3 lần

        for attempt in range(max_init_attempts):
            # Gọi API balance
            try:
                response = session.get(balance_api_url, headers=headers, timeout=10)
                if response.status_code == 200:
                    if not response.text.strip():
                        raise Exception("Phản hồi API rỗng")
                    balance_data = response.json()
                    logging.info(f"Lần {attempt + 1} - Phản hồi API số dư trước: {balance_data}")
                    result = balance_data.get("Result", {})
                    post_bet_balance = float(result.get("Balance", 0))
                    logging.info(f"Lần {attempt + 1} - Số dư trước (post_bet_balance): {post_bet_balance}")
                else:
                    raise Exception(f"Không lấy được số dư sau đặt cược")
            except Exception as e:
                if thread:
                    thread.emit_update(username, f"Lỗi lấy số dư sau đặt cược (lần {attempt + 1}): {str(e)}", "", "", "", game_type, "")
                return False

            # Gọi API initDigitalBank
            try:
                response = session.post(withdraw_api_url, headers=headers, json={}, timeout=10)
                if response.status_code != 200:
                    if thread:
                        thread.emit_update(username, f"Gọi API withdraw thất bại (lần {attempt + 1}), mã lỗi: {response.status_code}", "", "", "", game_type, "")
                    logging.warning(f"Lần {attempt + 1} - API withdraw thất bại: {response.status_code}, {response.text}")
                else:
                    logging.info(f"Lần {attempt + 1} - API withdraw gọi thành công")
            except Exception as e:
                if thread:
                    thread.emit_update(username, f"Lỗi API withdraw (lần {attempt + 1}): {str(e)}", "", "", "", game_type, "")
                logging.error(f"Lần {attempt + 1} - Lỗi API withdraw: {str(e)}")

            # Chờ 2 giây trước khi lặp lại
            if attempt < max_init_attempts - 1:
                time.sleep(2)

        # Bước 3: Gọi API lì xì
        lixi_total = 0.0
        get_red_envelop_list = base_url + "/api/0.0/RedEnvelope/GetRedEnvelopList"
        red_envelope_received = base_url + "/api/1.0/redEnvelope/received"
        retry_count = 3
        has_lixi = False

        for attempt in range(retry_count):
            try:
                response = session.post(get_red_envelop_list, headers=headers, timeout=10)
                if response.status_code == 200:
                    if not response.text.strip():
                        break
                    red_envelop_list_data = response.json()
                    if isinstance(red_envelop_list_data, list) and len(red_envelop_list_data) > 0:
                        has_lixi = True
                        for red_envelop in red_envelop_list_data:
                            id_from_list = red_envelop.get("Id")
                            if id_from_list:
                                payload = {"id": id_from_list}
                                response_red_envelope = session.post(
                                    red_envelope_received, headers=headers, json=payload, timeout=10
                                )
                                if response_red_envelope.status_code == 200:
                                    amount = red_envelop.get("Amount")
                                    if amount:
                                        lixi_total += float(amount)
                        break
                    else:
                        break
                else:
                    if attempt < retry_count - 1:
                        time.sleep(5)
                    else:
                        raise Exception(f"Không lấy được danh sách hồng bao, mã lỗi: {response.status_code}")
            except Exception as e:
                if attempt < retry_count - 1:
                    time.sleep(5)
                else:
                    if thread:
                        thread.emit_update(username, f"Lỗi API hồng bao: {str(e)}", "", "", "", game_type, "")
                    has_lixi = False
                    break

        lixi = lixi_total if has_lixi else "Đell có LIXI"
        time.sleep(2)  # Chờ 2 giây để số dư được cập nhật sau khi nhận lì xì

        # Bước 4: Gọi lại API balance để lấy số dư sau
        final_balance = None
        max_balance_retries = 5
        for attempt in range(max_balance_retries):
            try:
                response = session.get(balance_api_url, headers=headers, timeout=10)
                if response.status_code == 200:
                    if not response.text.strip():
                        raise Exception("Phản hồi API rỗng")
                    balance_data = response.json()
                    logging.info(f"Phản hồi API số dư sau: {balance_data}")
                    result = balance_data.get("Result", {})
                    final_balance = float(result.get("Balance", 0))
                    logging.info(f"Số dư sau (final_balance): {final_balance}")
                    break
                else:
                    raise Exception(f"Không lấy được số dư sau lì xì, mã lỗi: {response.status_code}")
            except Exception as e:
                if attempt < max_balance_retries - 1:
                    time.sleep(5)
                else:
                    if thread:
                        thread.emit_update(username, f"Lỗi API số dư sau lì xì: {str(e)}", "", "", "", game_type, "")
                    return False

        # Kiểm tra và cập nhật giao diện
        status = "Xong"
        if post_bet_balance is not None and final_balance is not None:
            if not has_lixi and final_balance != post_bet_balance:
                if thread:
                    thread.emit_update(username, f"Số dư thay đổi sau khi đặt cược (sau: {post_bet_balance}, cuối: {final_balance})", "", "", "", game_type, "")
            # Kiểm tra nếu final_balance bất thường (giống lixi)
            if has_lixi and final_balance == lixi_total:
                logging.warning(f"Số dư sau ({final_balance}) giống với số tiền lì xì ({lixi_total}), có thể API chưa cập nhật số dư")
                if thread:
                    thread.emit_update(username, "Cảnh báo: Số dư sau chưa được cập nhật đúng", str(post_bet_balance), str(final_balance), str(lixi), game_type, "")
                final_balance = post_bet_balance + lixi_total  # Sửa tạm thời
        if thread:
            thread.emit_update(username, status, str(post_bet_balance), str(final_balance), str(lixi), game_type, "")
    else:  # mode == "Chỉ cược"
        post_bet_balance = "N/A"
        final_balance = "N/A"
        lixi = "N/A"
        status = "Xong"
        if thread:
            thread.emit_update(username, status, post_bet_balance, final_balance, lixi, game_type, "")

    # Ghi kết quả vào file taikhoan.txt
    with file_lock:
        with open('taikhoan.txt', 'r', encoding='utf-8') as file:
            lines = file.readlines()
        updated_lines = []
        for line in lines:
            parts = line.strip().split('|')
            if len(parts) >= 2 and parts[0] == username and parts[1] == password:
                if len(parts) >= 6 and parts[5] == "Xong":
                    updated_lines.append(line)
                else:
                    updated_lines.append(f"{username}|{password}||{final_balance}|{lixi}|{status}\n")
            else:
                updated_lines.append(line)
        with open('taikhoan.txt', 'w', encoding='utf-8') as file:
            file.writelines(updated_lines)

    return True

def SSBR(page, link, username, password, access_token, browser, game_type="SSBR", thread=None, mode="Lixi API"):
    thread_name = threading.current_thread().name
    base_url = link.split('/Account/LoginToSupplier')[0]
    max_retries = 3
    retry_count = 0
    selector_found = False

    if thread:
        thread.emit_update(username, f"Chơi Game: {game_type}", "", "", "", game_type)

    while retry_count < max_retries and not selector_found:
        try:
            clock_element = page.wait_for_selector('span#titan-infobar-clock-text', timeout=30000)
            if clock_element:
                selector_found = True
                if thread:
                    thread.emit_update(username, "Đang cược", "", "", "", game_type)
        except Exception as e:
            retry_count += 1
            if retry_count < max_retries:
                page.reload()
                time.sleep(1)
            else:
                if thread:
                    thread.emit_update(username, f"Timeout khi tìm selector: {str(e)}", "", "", "", game_type)
                return False

    if selector_found:
        try:
            if thread:
                thread.emit_update(username, "Tìm canvas#gameCanvas hoặc uiCanvas", "", "", "", game_type)
            insufficient_balance = not perform_clicks(page, game_type, thread_name, username, thread)

            time.sleep(1)

            if insufficient_balance:
                return False  # Thoát sớm nếu không đủ tiền

            # Gọi hàm chung để xử lý các bước tiếp theo
            return handle_post_bet_actions(page, link, username, password, access_token, browser, game_type, thread, mode)

        except Exception as e:
            if thread:
                thread.emit_update(username, f"Lỗi xử lý {game_type}: {str(e)}", "", "", "", game_type)
            return False
    else:
        if thread:
            thread.emit_update(username, "Không tìm thấy selector, dừng xử lý!", "", "", "", game_type)
        return False

def PG(page, link, username, password, access_token, browser, thread=None, mode="Lixi API",click_count=1):
    thread_name = threading.current_thread().name
    base_url = link.split('/Account/LoginToSupplier')[0]
    game_type = "PG"

    if thread:
        thread.emit_update(username, f"Chơi Game: {game_type}", "", "", "", game_type)

    # # Tùy chỉnh tọa độ click dựa trên gId
    # if "gId=4345" in link:  # Quyết chiến
    #     click_position = {'x': 145, 'y': 444}
    #     specific_game = "Quyết Chiến"
    # elif "gId=3037" in link:  # Kỳ lân mách nước
    #     click_position = {'x': 145, 'y': 444}
    #     specific_game = "Kỳ Lân Mách Nước"
    # elif "gId=1573" in link:  # Neko mèo thần
    #     click_position = {'x': 145, 'y': 444}
    #     specific_game = "Neko Mèo Thần"
    # elif "gId=4956" in link:  # CTL bánh
    #     click_position = {'x': 145, 'y': 444}
    #     specific_game = "CTL Bánh"
    # elif "gId=3036" in link:  # Wild Đạo Tặc
    #     click_position = {'x': 145, 'y': 444}
    #     specific_game = "Wild Đạo Tặc"
    # elif "gId=702" in link:  # Kho Báu Aztec
    #     click_position = {'x': 145, 'y': 444}
    #     specific_game = "Kho Báu Aztec"
    # elif "gId=688" in link:  # Cai Shen
    #     click_position = {'x': 145, 'y': 444}
    #     specific_game = "Cai Shen"
    # elif "gId=4914" in link:  # Thỏ May Mắn
    #     click_position = {'x': 145, 'y': 444}
    #     specific_game = "Thỏ May Mắn"
    # elif "gId=3492" in link:  # Quý Bà Say Rượu
    #     click_position = {'x': 145, 'y': 444}
    #     specific_game = "Quý Bà Say Rượu"
    # elif "gId=693" in link:  # Kho Báu Ganesha
    #     click_position = {'x': 145, 'y': 444}
    #     specific_game = "Kho Báu Ganesha"
    # elif "gId=699" in link:  # Pháo Hoa Wild
    #     click_position = {'x': 145, 'y': 444}
    #     specific_game = "Pháo Hoa Wild"
    # elif "gId=696" in link:  # Giấc Mơ Ma Cao
    #     click_position = {'x': 145, 'y': 444}
    #     specific_game = "Giấc Mơ Ma Cao"
    # elif "gId=706" in link:  # Nữ Hoàng Tiền Thưởng
    #     click_position = {'x': 145, 'y': 444}
    #     specific_game = "Nữ Hoàng Tiền Thưởng"
    # elif "gId=684" in link:  # Chuột May Mắn
    #     click_position = {'x': 145, 'y': 444}
    #     specific_game = "Chuột May Mắn"
    # elif "gId=676" in link:  # Kho Báu Thuyền Trưởng
    #     click_position = {'x': 145, 'y': 444}
    #     specific_game = "Kho Báu Thuyền Trưởng"
    # else:
    #     click_position = {'x': 145, 'y': 444}
    #     specific_game = "PG mặc định"
    #
    # if thread:
    #     thread.emit_update(username, f"Đang chơi game cụ thể: {specific_game}", "", "", "", game_type)

    try:
        # Chuẩn bị cược: Tìm nút Tiếp tục Ván chơi
        try:
            if thread:
                thread.emit_update(username, "Chuẩn bị cược: Tìm nút Tiếp tục Ván chơi", "", "", "", game_type)
            continue_button = page.wait_for_selector('div.npve_continue_button_port', timeout=20000)
            if continue_button and continue_button.is_visible() and "Tiếp tục Ván chơi" in continue_button.inner_text():
                continue_button.click()
                if thread:
                    thread.emit_update(username, "Chuẩn bị cược: Đã click nút Tiếp tục Ván chơi", "", "", "", game_type)
                page.wait_for_load_state('networkidle', timeout=30000)
        except Exception:
            pass  # Không ghi nhận lỗi, tiếp tục xử lý

        # Chuẩn bị cược: Tìm và click nút "Bắt đầu"
        try:
            if thread:
                thread.emit_update(username, "Chuẩn bị cược: Tìm nút Bắt đầu", "", "", "", game_type)
            start_button = page.wait_for_selector('div#__startedButton.start-button-container-port', timeout=60000)
            if start_button and start_button.is_visible():
                start_button.click()
                if thread:
                    thread.emit_update(username, "Chuẩn bị cược: Đã click nút Bắt đầu", "", "", "", game_type)
                page.wait_for_load_state('networkidle', timeout=30000)
            else:
                if thread:
                    thread.emit_update(username, "Chuẩn bị cược: Không tìm thấy nút Bắt đầu", "", "", "", game_type)
                return False
        except Exception as e:
            if thread:
                thread.emit_update(username, f"Chuẩn bị cược: Timeout khi tìm nút Bắt đầu: {str(e)}", "", "", "", game_type)
            return False

        # Chuẩn bị cược: Tìm và click nút "Bỏ qua" nếu có
        try:
            if thread:
                thread.emit_update(username, "Chuẩn bị cược: Tìm nút Bỏ qua", "", "", "", game_type)
            skip_button = page.wait_for_selector('div.gh-btn-opacity-effect', timeout=10000)
            if skip_button and skip_button.is_visible() and "Bỏ qua" in skip_button.inner_text():
                skip_button.click()
                if thread:
                    thread.emit_update(username, "Chuẩn bị cược: Đã click nút Bỏ qua", "", "", "", game_type)
                page.wait_for_load_state('networkidle', timeout=30000)
            else:
                if thread:
                    thread.emit_update(username, "Chuẩn bị cược: Không tìm thấy nút Bỏ qua, bỏ qua", "", "", "", game_type)
        except Exception:
            if thread:
                thread.emit_update(username, "Chuẩn bị cược: Không tìm thấy nút Bỏ qua, bỏ qua", "", "", "", game_type)


        for i in range(click_count):
            logging.info(f"Thực hiện nhấn phím Space lần {i + 1}/{click_count} cho {game_type}")
            page.keyboard.press('Space')
            logging.info(f"Đã nhấn phím Space lần {i + 1}/{click_count} cho {game_type}")
            time.sleep(2)
            if thread:
                thread.emit_update(username, f"Đã thực hiện nhấn phím Space lần {i + 1}/{click_count}", "", "", "",
                                   game_type)

        # Gọi hàm chung để xử lý các bước tiếp theo
        return handle_post_bet_actions(page, link, username, password, access_token, browser, game_type, thread, mode)

    except :
        # if thread:
        #     thread.emit_update(username, f"Lỗi xử lý {specific_game}: {str(e)}", "", "", "", game_type)
        return False

from playwright.sync_api import Page

def CQ9_BC1L(page: Page, link: str, username: str, password: str, access_token: str, browser, thread=None, mode="Lixi API"):
    """
    Hàm xử lý trò chơi CQ9-BC1L: Kiểm tra canvas, đợi 5 giây, click vào body, và xử lý tiếp.

    Args:
        page: Đối tượng Playwright Page để tương tác với trang web.
        link: URL của trang game.
        username: Tên người dùng để log.
        password: Mật khẩu của user.
        access_token: Token truy cập.
        browser: Đối tượng Playwright Browser.
        thread: Đối tượng thread để emit thông báo (nếu có).
        mode: Chế độ hoạt động (mặc định là "Lixi API").

    Returns:
        bool: True nếu xử lý thành công, False nếu thất bại.
    """
    thread_name = threading.current_thread().name
    base_url = link.split('/Account/LoginToSupplier')[0]
    game_type = "CQ9-BC1L"

    try:
        logging.info(f"[{thread_name}] Bắt đầu xử lý trò chơi {game_type}")

        # Chờ canvas tải hoàn tất để xác nhận trạng thái trang
        logging.info("Chờ canvas tải hoàn tất sau khi đăng nhập")
        page.wait_for_selector('canvas', state='visible', timeout=30000)
        page.wait_for_load_state('networkidle', timeout=30000)

        # Kiểm tra tất cả canvas trên trang
        canvases = page.query_selector_all('canvas')
        logging.info(f"Tìm thấy {len(canvases)} phần tử canvas")
        for i, canvas in enumerate(canvases):
            logging.info(f"Canvas {i}: hiển thị={canvas.is_visible()}, id={canvas.get_attribute('id')}, class={canvas.get_attribute('class')}")

        if not canvases:
            logging.error("Không tìm thấy canvas")
            if thread:
                thread.emit_update(username, "Lỗi: Không tìm thấy canvas", "", "", "", game_type)
            return False

        # Đợi 5 giây để đảm bảo trang sẵn sàng
        logging.info("Đợi 5 giây trước khi thực hiện click")
        time.sleep(5)

        # Thực hiện các click trên body như mã gốc
        logging.info("Thực hiện click đầu tiên tại tọa độ (240, 118) trên body")
        page.click('body', position={'x': 240, 'y': 118})
        logging.info("Đợi 2 giây sau click đầu tiên")
        time.sleep(2)

        random_clicks = random.randint(2, 4)
        logging.info(f"Thực hiện {random_clicks} click ngẫu nhiên tại tọa độ (240, 118) trên body")
        for i in range(random_clicks):
            page.click('body', position={'x': 240, 'y': 118})
            logging.info(f"Click ngẫu nhiên {i+1}/{random_clicks}")
            time.sleep(0.5)

        # Đợi 1 giây trước khi gọi handle_post_bet_actions
        logging.info("Đợi 1 giây trước khi xử lý các bước tiếp theo")
        time.sleep(1)

        # Gọi hàm chung để xử lý các bước tiếp theo
        logging.info(f"[{thread_name}] Gọi handle_post_bet_actions cho {game_type}")
        return handle_post_bet_actions(page, link, username, password, access_token, browser, game_type, thread, mode)

    except Exception as e:
        logging.error(f"[{thread_name}] Lỗi trong CQ9_BC1L: {e}")
        if thread:
            thread.emit_update(username, f"Lỗi: {str(e)}", "", "", "", game_type)
        return False

import logging
import threading
import time
import random
from playwright.sync_api import Page

def CQ9_CHK(page: Page, link: str, username: str, password: str, access_token: str, browser, thread=None, mode="Lixi API"):
    """
    Hàm xử lý trò chơi CQ9-CHK: Kiểm tra canvas, đợi 5 giây, click vào canvas, và xử lý tiếp.

    Args:
        page: Đối tượng Playwright Page để tương tác với trang web.
        link: URL của trang game.
        username: Tên người dùng để log.
        password: Mật khẩu của user.
        access_token: Token truy cập.
        browser: Đối tượng Playwright Browser.
        thread: Đối tượng thread để emit thông báo (nếu có).
        mode: Chế độ hoạt động (mặc định là "Lixi API").

    Returns:
        bool: True nếu xử lý thành công, False nếu thất bại.
    """
    thread_name = threading.current_thread().name
    base_url = link.split('/Account/LoginToSupplier')[0]
    game_type = "CQ9-CHK"

    try:
        logging.info(f"[{thread_name}] Bắt đầu xử lý trò chơi {game_type}")

        # Chờ canvas tải hoàn tất để xác nhận trạng thái trang
        logging.info("Chờ canvas tải hoàn tất sau khi đăng nhập")
        page.wait_for_selector('canvas', state='visible', timeout=30000)
        page.wait_for_load_state('networkidle', timeout=30000)

        # Kiểm tra tất cả canvas trên trang
        canvas_elements = page.query_selector_all('canvas')
        logging.info(f"Tìm thấy {len(canvas_elements)} phần tử canvas")
        for i, canvas in enumerate(canvas_elements):
            logging.info(f"Canvas {i}: hiển thị={canvas.is_visible()}, id={canvas.get_attribute('id')}, class={canvas.get_attribute('class')}")

        if not canvas_elements:
            logging.error("Không tìm thấy phần tử canvas trên trang")
            if thread:
                thread.emit_update(username, "Lỗi: Không tìm thấy canvas", "", "", "", game_type)
            return False

        # Chọn canvas đầu tiên và kiểm tra hiển thị
        canvas = canvas_elements[0]
        is_visible = canvas.is_visible()
        if not is_visible:
            logging.error("Canvas không hiển thị")
            if thread:
                thread.emit_update(username, "Lỗi: Canvas không hiển thị", "", "", "", game_type)
            return False

        # Lấy kích thước canvas để log
        canvas_size = page.evaluate('''canvas => ({width: canvas.width, height: canvas.height})''', canvas)
        logging.info(f"Kích thước canvas: {canvas_size}")

        # Đợi 5 giây để đảm bảo canvas sẵn sàng
        logging.info("Đợi 5 giây trước khi thực hiện click")
        time.sleep(5)

        # Tọa độ click (giữ nguyên từ mã gốc)
        click_x, click_y = 91, 222
        logging.info(f"Chuẩn bị click tại tọa độ ({click_x}, {click_y}) trên canvas")

        # Cách 1: Sử dụng Playwright Mouse API
        logging.info("Thử click bằng Playwright Mouse API")
        mouse = page.mouse
        mouse.move(click_x, click_y)
        mouse.click(click_x, click_y)
        logging.info("Đợi 1 giây sau click đầu tiên")
        time.sleep(1)

        # Click ngẫu nhiên 2-4 lần
        random_clicks = random.randint(2, 4)
        logging.info(f"Thực hiện {random_clicks} click ngẫu nhiên tại tọa độ ({click_x}, {click_y})")
        for i in range(random_clicks):
            mouse.move(click_x, click_y)
            mouse.click(click_x, click_y)
            logging.info(f"Click ngẫu nhiên {i+1}/{random_clicks}")
            time.sleep(0.5)

        # Cách 2: Mô phỏng pointerdown/pointerup bằng JavaScript
        logging.info("Thực hiện mô phỏng pointerdown/pointerup")
        page.evaluate(f'''
            (canvas => {{
                const pointerdownEvent = new PointerEvent('pointerdown', {{
                    bubbles: true,
                    cancelable: true,
                    clientX: {click_x},
                    clientY: {click_y},
                    pointerType: 'mouse',
                    button: 0,
                    isPrimary: true
                }});
                const pointerupEvent = new PointerEvent('pointerup', {{
                    bubbles: true,
                    cancelable: true,
                    clientX: {click_x},
                    clientY: {click_y},
                    pointerType: 'mouse',
                    button: 0,
                    isPrimary: true
                }});
                const mousemoveEvent = new MouseEvent('mousemove', {{
                    bubbles: true,
                    cancelable: true,
                    clientX: {click_x},
                    clientY: {click_y}
                }});
                canvas.dispatchEvent(mousemoveEvent);
                canvas.dispatchEvent(pointerdownEvent);
                canvas.dispatchEvent(pointerupEvent);
            }})(document.querySelector('canvas'))
        ''')
        logging.info(f"Đã thực hiện pointerdown/pointerup tại tọa độ ({click_x}, {click_y})")

        # Đợi 1 giây trước khi gọi handle_post_bet_actions
        logging.info("Đợi 1 giây trước khi xử lý các bước tiếp theo")
        time.sleep(1)

        # Gọi hàm chung để xử lý các bước tiếp theo
        logging.info(f"[{thread_name}] Gọi handle_post_bet_actions cho {game_type}")
        return handle_post_bet_actions(page, link, username, password, access_token, browser, game_type, thread, mode)

    except Exception as e:
        logging.error(f"[{thread_name}] Lỗi trong CQ9_CHK: {e}")
        if thread:
            thread.emit_update(username, f"Lỗi: {str(e)}", "", "", "", game_type)
        return False

def NEW_FISHING_GAMES(page, link, username, password, access_token, browser, thread=None, mode="Lixi API"):
    thread_name = threading.current_thread().name
    base_url = link.split('/Account/LoginToSupplier')[0]
    game_type = "FISHING"

    try:
        logging.info(f"[{thread_name}] Bắt đầu xử lý trò chơi {game_type}")

        # Chờ canvas tải hoàn tất để xác nhận trạng thái trang
        logging.info("Chờ canvas tải hoàn tất sau khi đăng nhập")
        page.wait_for_selector('canvas', state='visible', timeout=30000)
        page.wait_for_load_state('networkidle', timeout=30000)

        # Kiểm tra tất cả canvas trên trang
        canvases = page.query_selector_all('canvas')
        logging.info(f"Tìm thấy {len(canvases)} phần tử canvas")
        for i, canvas in enumerate(canvases):
            logging.info(f"Canvas {i}: hiển thị={canvas.is_visible()}, id={canvas.get_attribute('id')}, class={canvas.get_attribute('class')}")

        if not canvases:
            logging.error("Không tìm thấy canvas")
            if thread:
                thread.emit_update(username, "Lỗi: Không tìm thấy canvas", "", "", "", game_type)
            return False

        # Đợi 2 giây trước khi thực hiện click
        logging.info("Đợi 2 giây trước khi thực hiện click")
        time.sleep(2)

        # Thực hiện click theo quy trình: click 1 lần tại tọa độ (443, 385), đợi 1s, click 2 lần tại (232, 437) cách nhau 0.5s
        target_canvas = 'canvas'
        logging.info(f"Thực hiện click tại (443, 385) cho {game_type}")
        page.click(target_canvas, position={'x': 243, 'y': 367}, timeout=5000)
        time.sleep(1)
        if thread:
            thread.emit_update(username, "Đã thực hiện click tại (243, 367)", "", "", "", game_type)

        logging.info(f"Thực hiện click lần 1 tại (347, 261) cho {game_type}")
        page.click(target_canvas, position={'x': 347, 'y': 261}, timeout=5000)
        time.sleep(2)
        logging.info(f"Thực hiện click lần 2 tại (232, 437) cho {game_type}")
        page.click(target_canvas, position={'x': 347, 'y': 261}, timeout=5000)
        if thread:
            thread.emit_update(username, "Đã thực hiện 2 click tại (232, 437)", "", "", "", game_type)

        if mode == "Lixi tay":
            handle_activity_list(page, base_url, username, password, game_type, thread)
            browser.close()
            return True

        if mode == "Lixi API":
            session = requests.Session()
            headers = {
                "Accept": "application/json",
                "Content-Type": "application/json",
                "User-Agent": generate_random_user_agent(),
                "Authorization": f"Bearer {access_token}"
            }
            post_bet_balance = None
            balance_api_url = base_url + "/api/1.0/member/balance"
            try:
                response = session.get(balance_api_url, headers=headers, timeout=10)
                if response.status_code == 200:
                    if not response.text.strip():
                        raise Exception("Phản hồi API rỗng")
                    balance_data = response.json()
                    result = balance_data.get("Result", {})
                    post_bet_balance = float(result.get("Balance", 0))
                else:
                    raise Exception(f"Không lấy được số dư sau đặt cược")
            except Exception as e:
                if thread:
                    thread.emit_update(username, f"Lỗi lấy số dư sau đặt cược: {str(e)}", "", "", "", game_type)
                return False

            withdraw_api_url = base_url + "/api/1.0/withdraw/initDigitalBank"
            try:
                response = session.post(withdraw_api_url, headers=headers, json={}, timeout=10)
                if response.status_code != 200 and thread:
                    thread.emit_update(username, f"Gọi API withdraw thất bại, mã lỗi: {response.status_code}", "", "", "", game_type)
            except Exception as e:
                if thread:
                    thread.emit_update(username, f"Lỗi API withdraw: {str(e)}", "", "", "", game_type)

            lixi_total = 0.0
            get_red_envelop_list = base_url + "/api/0.0/RedEnvelope/GetRedEnvelopList"
            red_envelope_received = base_url + "/api/1.0/redEnvelope/received"
            retry_count = 3
            has_lixi = False

            for attempt in range(retry_count):
                try:
                    response = session.post(get_red_envelop_list, headers=headers, timeout=10)
                    if response.status_code == 200:
                        if not response.text.strip():
                            break
                        red_envelop_list_data = response.json()
                        if isinstance(red_envelop_list_data, list) and len(red_envelop_list_data) > 0:
                            has_lixi = True
                            for red_envelop in red_envelop_list_data:
                                id_from_list = red_envelop.get("Id")
                                if id_from_list:
                                    payload = {"id": id_from_list}
                                    response_red_envelope = session.post(
                                        red_envelope_received, headers=headers, json=payload, timeout=10
                                    )
                                    if response_red_envelope.status_code == 200:
                                        amount = red_envelop.get("Amount")
                                        if amount:
                                            lixi_total += float(amount)
                            break
                        else:
                            break
                    else:
                        if attempt < retry_count - 1:
                            time.sleep(5)
                        else:
                            raise Exception(f"Không lấy được danh sách hồng bao, mã lỗi: {response.status_code}")
                except Exception as e:
                    if attempt < retry_count - 1:
                        time.sleep(5)
                    else:
                        if thread:
                            thread.emit_update(username, f"Lỗi API hồng bao: {str(e)}", "", "", "", game_type)
                        has_lixi = False
                        break

            lixi = lixi_total if has_lixi else "Đell có LIXI"
            final_balance = None
            max_balance_retries = 5
            for attempt in range(max_balance_retries):
                try:
                    response = session.get(balance_api_url, headers=headers, timeout=10)
                    if response.status_code == 200:
                        if not response.text.strip():
                            raise Exception("Phản hồi API rỗng")
                        balance_data = response.json()
                        result = balance_data.get("Result", {})
                        final_balance = float(result.get("Balance", 0))
                        break
                    else:
                        raise Exception(f"Không lấy được số dư sau lì xì, mã lỗi: {response.status_code}")
                except Exception as e:
                    if attempt < max_balance_retries - 1:
                        time.sleep(5)
                    else:
                        if thread:
                            thread.emit_update(username, f"Lỗi API số dư sau lì xì: {str(e)}", "", "", "", game_type)
                        return False

            status = "Xong"
            if post_bet_balance is not None and final_balance is not None and not has_lixi and final_balance != post_bet_balance:
                if thread:
                    thread.emit_update(username, f"Số dư thay đổi sau khi đặt cược (sau: {post_bet_balance}, cuối: {final_balance})", "", "", "", game_type)
            if thread:
                thread.emit_update(username, status, str(post_bet_balance), str(final_balance), str(lixi), game_type)

            with file_lock:
                with open('taikhoan.txt', 'r', encoding='utf-8') as file:
                    lines = file.readlines()
                updated_lines = []
                for line in lines:
                    parts = line.strip().split('|')
                    if len(parts) >= 2 and parts[0] == username and parts[1] == password:
                        if len(parts) >= 6 and parts[5] == "Xong":
                            updated_lines.append(line)
                        else:
                            updated_lines.append(f"{username}|{password}||{final_balance}|{lixi}|{status}\n")
                    else:
                        updated_lines.append(line)
                with open('taikhoan.txt', 'w', encoding='utf-8') as file:
                    file.writelines(updated_lines)
            return True

    except Exception as e:
        if thread:
            thread.emit_update(username, f"Lỗi xử lý {game_type}: {str(e)}", "", "", "", game_type)
        return False
    finally:
        try:
            if browser:
                browser.close()
        except Exception as e:
            logging.error(f"Lỗi khi đóng trình duyệt: {str(e)}")

def handle_activity_list(page, base_url, username, password, game_type, thread=None):
    """Xử lý các hành động sau khi cược trong chế độ Lixi tay."""
    try:
        # Gọi link + /WithdrawApplication
        withdraw_url = base_url + "/WithdrawApplication"
        page.goto(withdraw_url)
        if thread:
            thread.emit_update(username, "Đã gọi WithdrawApplication", "", "", "", game_type)

        # Tìm thẻ <h2> "Tin tức mới nhất" với thời gian chờ 30 giây
        try:
            news_header = page.wait_for_selector('h2[translate="Shared_NewsInfo_Title"].ng-scope', timeout=30000)
            if news_header and "Tin tức mới nhất" in news_header.inner_text():
                if thread:
                    thread.emit_update(username, "Đã tìm thấy 'Tin tức mới nhất', nhấn Esc", "", "", "", game_type)
                page.keyboard.press("Escape")
                time.sleep(1)
            else:
                if thread:
                    thread.emit_update(username, "Không thấy nội dung 'Tin tức mới nhất' trong thẻ h2", "", "", "", game_type)
        except Exception as e:
            if thread:
                thread.emit_update(username, f"Lỗi khi tìm thẻ h2 'Tin tức mới nhất' sau 30 giây: {str(e)}", "", "", "", game_type)

        # Tìm và nhấp vào nút "Cập nhật" với thời gian chờ 30 giây
        try:
            update_button = page.wait_for_selector('button.btn.btn-link[title="Cập nhật"]', timeout=30000)
            if update_button:
                click_count = random.randint(4, 5)
                for i in range(click_count):
                    update_button.click()
                    time.sleep(0.5)
                if thread:
                    thread.emit_update(username, f"Đã nhấp nút Cập nhật {click_count} lần", "", "", "", game_type)
            else:
                if thread:
                    thread.emit_update(username, "Không tìm thấy nút Cập nhật sau 30 giây", "", "", "", game_type)
        except Exception as e:
            if thread:
                thread.emit_update(username, f"Lỗi khi tìm nút Cập nhật sau 30 giây: {str(e)}", "", "", "", game_type)

        # Tìm số dư trước
        balance_before = "N/A"
        try:
            balance_element = page.wait_for_selector('span[ng-bind="$ctrl.userInfo.balance | currencyDefault"]', timeout=10000)
            if balance_element:
                balance_before = balance_element.inner_text().strip()
                if thread:
                    thread.emit_update(username, "Đang xử lý", balance_before, "", "", game_type)
            else:
                if thread:
                    thread.emit_update(username, "Không tìm thấy số dư trước", "", "", "", game_type)
        except Exception as e:
            if thread:
                thread.emit_update(username, f"Lỗi khi tìm số dư trước: {str(e)}", "", "", "", game_type)

        # Tìm và nhấp vào "Khu sự kiện"
        try:
            events_area = page.wait_for_selector('span[translate="MemberCenter_Events"].ng-scope', timeout=10000)
            if events_area and "Khu sự kiện" in events_area.inner_text():
                events_area.click()
                if thread:
                    thread.emit_update(username, "Đã nhấp vào Khu sự kiện", balance_before, "", "", game_type)
                time.sleep(1)  # Đợi trang tải sau khi nhấp
            else:
                if thread:
                    thread.emit_update(username, "Không tìm thấy Khu sự kiện", balance_before, "", "", game_type)
        except Exception as e:
            if thread:
                thread.emit_update(username, f"Lỗi khi tìm Khu sự kiện: {str(e)}", balance_before, "", "", game_type)

        # Tìm và nhấp vào "Hồng Bao May Mắn" với thời gian chờ 10 giây
        lixi_status = "Không có Lixi"
        total_lixi = 0.0
        try:
            red_envelope_button = page.wait_for_selector('button.btn-link span[translate="MemberCenter_RedEnvelopes"].ng-scope', timeout=10000)
            if red_envelope_button and "Hồng Bao May Mắn" in red_envelope_button.inner_text():
                red_envelope_button.click()
                if thread:
                    thread.emit_update(username, "Đã nhấp vào Hồng Bao May Mắn", balance_before, "", "", game_type)
                time.sleep(1)  # Đợi trang tải sau khi nhấp

                # Lặp tối đa 3 lần để tìm và nhận hồng bao
                for i in range(3):
                    try:
                        # Tìm và nhấp vào thẻ <img> để nhận hồng bao
                        withdraw_img = page.wait_for_selector('img[ng-click="$ctrl.withdraw(redEnvelope)"]', timeout=3000)
                        if withdraw_img:
                            withdraw_img.click()
                            if thread:
                                thread.emit_update(username, f"Đã nhấp để nhận hồng bao thứ {i+1}", balance_before, "", "", game_type)
                            time.sleep(1)  # Đợi sau khi nhấp

                            # Tìm số tiền lì xì
                            lixi_amount_element = page.wait_for_selector('span[ng-bind="redEnvelope.amount | currencyDefault:undefined:2"]', timeout=3000)
                            if lixi_amount_element:
                                lixi_amount = float(lixi_amount_element.inner_text().strip())
                                total_lixi += lixi_amount
                                if thread:
                                    thread.emit_update(username, f"Số tiền lì xì hồng bao thứ {i+1}: {lixi_amount}", balance_before, "", str(total_lixi), game_type)

                                # Nhấp vào nút "vui vẻ thu lại thôi"
                                try:
                                    withdraw_button = page.wait_for_selector('button[ng-click="$ctrl.remove(redEnvelope)"][translate="RedEnvelope_Withdraw"]', timeout=5000)
                                    if withdraw_button:
                                        withdraw_button.click()
                                        if thread:
                                            thread.emit_update(username, f"Đã nhấp 'vui vẻ thu lại thôi' cho hồng bao thứ {i+1}", balance_before, "", str(total_lixi), game_type)
                                        time.sleep(1)  # Đợi sau khi nhấp
                                    else:
                                        if thread:
                                            thread.emit_update(username, f"Không tìm thấy nút 'vui vẻ thu lại thôi' cho hồng bao thứ {i+1}", balance_before, "", str(total_lixi), game_type)
                                except Exception as e:
                                    if thread:
                                        thread.emit_update(username, f"Lỗi khi nhấp 'vui vẻ thu lại thôi' cho hồng bao thứ {i+1}: {str(e)}", balance_before, "", str(total_lixi), game_type)
                            else:
                                if thread:
                                    thread.emit_update(username, f"Không tìm thấy số tiền lì xì hồng bao thứ {i+1}", balance_before, "", str(total_lixi), game_type)
                                break  # Thoát nếu không lấy được số tiền
                        else:
                            if thread:
                                thread.emit_update(username, f"Không tìm thấy hồng bao thứ {i+1}, dừng tìm", balance_before, "", str(total_lixi), game_type)
                            break  # Thoát vòng lặp nếu không còn hồng bao
                    except Exception as e:
                        if thread:
                            thread.emit_update(username, f"Lỗi khi xử lý hồng bao thứ {i+1}: {str(e)}", balance_before, "", str(total_lixi), game_type)
                        break  # Thoát vòng lặp nếu có lỗi

                # Tìm và nhấp vào nút "Đóng"
                try:
                    close_button = page.wait_for_selector('button[ng-click="$ctrl.closed()"][title="Đóng"]', timeout=5000)
                    if close_button:
                        close_button.click()
                        if thread:
                            thread.emit_update(username, "Đã nhấp nút Đóng", balance_before, "", str(total_lixi), game_type)
                        time.sleep(1)  # Đợi sau khi đóng
                    else:
                        if thread:
                            thread.emit_update(username, "Không tìm thấy nút Đóng", balance_before, "", str(total_lixi), game_type)
                except Exception as e:
                    if thread:
                        thread.emit_update(username, f"Lỗi khi tìm nút Đóng: {str(e)}", balance_before, "", str(total_lixi), game_type)

                lixi_status = f"{total_lixi}" if total_lixi > 0 else "Đã nhận Lixi nhưng không lấy được số tiền"
                if thread:
                    thread.emit_update(username, f"Tổng số tiền lì xì: {total_lixi}", balance_before, "", lixi_status, game_type)
            else:
                if thread:
                    thread.emit_update(username, "Không tìm thấy Hồng Bao May Mắn sau 10 giây", balance_before, "", "", game_type)
        except Exception as e:
            if thread:
                thread.emit_update(username, f"Lỗi khi tìm Hồng Bao May Mắn: {str(e)}", balance_before, "", "", game_type)

        # Nhấp lại nút "Cập nhật" 4-5 lần
        try:
            update_button = page.wait_for_selector('button.btn.btn-link[title="Cập nhật"]', timeout=30000)
            if update_button:
                click_count = random.randint(4, 5)
                for i in range(click_count):
                    update_button.click()
                    time.sleep(0.5)
                if thread:
                    thread.emit_update(username, f"Đã nhấp nút Cập nhật {click_count} lần", balance_before, "", lixi_status, game_type)
            else:
                if thread:
                    thread.emit_update(username, "Không tìm thấy nút Cập nhật sau 30 giây", balance_before, "", lixi_status, game_type)
        except Exception as e:
            if thread:
                thread.emit_update(username, f"Lỗi khi tìm nút Cập nhật sau 30 giây: {str(e)}", balance_before, "", lixi_status, game_type)

        # Tìm số dư sau
        balance_after = "N/A"
        try:
            balance_element = page.wait_for_selector('span[ng-bind="$ctrl.userInfo.balance | currencyDefault"]', timeout=10000)
            if balance_element:
                balance_after = balance_element.inner_text().strip()
                if thread:
                    thread.emit_update(username, "Xong", balance_before, balance_after, lixi_status, game_type)
            else:
                if thread:
                    thread.emit_update(username, "Không tìm thấy số dư sau", balance_before, "", lixi_status, game_type)
        except Exception as e:
            if thread:
                thread.emit_update(username, f"Lỗi khi tìm số dư sau: {str(e)}", balance_before, "", lixi_status, game_type)

        # Ghi số dư trước, số dư sau và trạng thái Lixi vào file
        with file_lock:
            with open('taikhoan.txt', 'r', encoding='utf-8') as file:
                lines = file.readlines()
            updated_lines = []
            for line in lines:
                parts = line.strip().split('|')
                if len(parts) >= 2 and parts[0] == username:
                    if len(parts) >= 6 and parts[5] == "Xong":
                        updated_lines.append(line)
                    else:
                        updated_lines.append(f"{username}|{password}|{balance_before}|{balance_after}|{lixi_status}|Xong\n")
                else:
                    updated_lines.append(line)
            with open('taikhoan.txt', 'w', encoding='utf-8') as file:
                file.writelines(updated_lines)

    except Exception as e:
        if thread:
            thread.emit_update(username, f"Lỗi khi xử lý WithdrawApplication: {str(e)}", "", "", "", game_type)


def login_with_playwright(link, username, password, proxy, user_agent, proxy_handler, thread=None, selected_game_type=None, mode="Lixi API", click_count=1):
    thread_name = threading.current_thread().name

    if not check_network():
        with file_lock:
            with open('taikhoan.txt', 'r', encoding='utf-8') as file:
                lines = file.readlines()
            updated_lines = []
            found = False
            for line in lines:
                parts = line.strip().split('|')
                if len(parts) >= 2 and parts[0] == username and parts[1] == password:
                    while len(parts) < 6:
                        parts.append('')
                    parts[5] = "MANG LOI"
                    updated_lines.append('|'.join(parts) + '\n')
                    found = True
                else:
                    updated_lines.append(line)
            if not found:
                updated_lines.append(f"{username}|{password}||||MANG LOI\n")
            with open('taikhoan.txt', 'w', encoding='utf-8') as file:
                file.writelines(updated_lines)
        if thread:
            thread.emit_update(username, "Không có kết nối mạng", "", "", "", selected_game_type)
        return

    current_ip = get_current_ip(proxy=None)
    if thread:
        if current_ip:
            thread.emit_update(username, "Kiểm tra mạng thành công", "", "", "", selected_game_type, current_ip)
        else:
            thread.emit_update(username, "Kiểm tra mạng thành công nhưng không lấy được IP", "", "", "", selected_game_type)

    if not check_proxy(proxy, proxy_handler):
        with file_lock:
            with open('taikhoan.txt', 'r', encoding='utf-8') as file:
                lines = file.readlines()
            updated_lines = []
            found = False
            for line in lines:
                parts = line.strip().split('|')
                if len(parts) >= 2 and parts[0] == username and parts[1] == password:
                    while len(parts) < 6:
                        parts.append('')
                    parts[5] = "PROXY LOI"
                    updated_lines.append('|'.join(parts) + '\n')
                    found = True
                else:
                    updated_lines.append(line)
            if not found:
                updated_lines.append(f"{username}|{password}||||PROXY LOI\n")
            with open('taikhoan.txt', 'w', encoding='utf-8') as file:
                file.writelines(updated_lines)
        if thread:
            thread.emit_update(username, "Proxy lỗi", "", "", "", selected_game_type, current_ip if current_ip else "")
        return

    proxy_ip = get_current_ip(proxy=proxy)
    if thread:
        if proxy_ip:
            thread.emit_update(username, "Proxy hoạt động", "", "", "", selected_game_type, proxy_ip)
        else:
            thread.emit_update(username, "Proxy hoạt động nhưng không lấy được IP", "", "", "", selected_game_type, current_ip if current_ip else "")

    browser = None
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(proxy={"server": f"http://{proxy}"}, headless=headless_mode)
            page = browser.new_page(user_agent=user_agent, viewport={'width': 500, 'height': 500})
            access_token = None
            token_found = False

            def handle_request(request):
                nonlocal access_token, token_found
                if not token_found and mode == "Lixi API":
                    headers = request.headers
                    if "authorization" in headers and headers["authorization"].startswith("Bearer "):
                        access_token = headers["authorization"].replace("Bearer ", "")
                        token_found = True

            page.on("request", handle_request)

            page.goto(link)
            page.wait_for_selector('button[type="submit"]', timeout=60000)
            time.sleep(1)
            page.fill('input[ng-model="$ctrl.user.account.value"]', username)
            page.fill('input[ng-model="$ctrl.user.password.value"]', password)
            max_attempts = 10
            attempt = 0
            login_success = False

            while attempt < max_attempts and not login_success:
                attempt += 1
                captcha_code = handle_captcha(page)
                if not captcha_code:
                    continue
                page.click('button[type="submit"]')
                time.sleep(1)
                error_message = page.query_selector('div[bind-html-compile="$ctrl.content"]')
                if error_message:
                    error_text = error_message.inner_text()
                    if "Lỗi mã xác minh" in error_text or "Lỗi đầu vào" in error_text:
                        if page.query_selector('button.btn.btn-primary.ng-scope'):
                            page.click('button.btn.btn-primary.ng-scope')
                            time.sleep(0.5)
                        continue
                    elif "Tài khoản mật khẩu sai" in error_text:
                        with file_lock:
                            with open('taikhoan.txt', 'r', encoding='utf-8') as file:
                                lines = file.readlines()
                            updated_lines = []
                            found = False
                            for line in lines:
                                parts = line.strip().split('|')
                                if len(parts) >= 2 and parts[0] == username and parts[1] == password:
                                    while len(parts) < 6:
                                        parts.append('')
                                    parts[5] = "TK MK SAI"
                                    updated_lines.append('|'.join(parts) + '\n')
                                    found = True
                                else:
                                    updated_lines.append(line)
                            if not found:
                                updated_lines.append(f"{username}|{password}||||TK MK SAI\n")
                            with open('taikhoan.txt', 'w', encoding='utf-8') as file:
                                file.writelines(updated_lines)
                        if thread:
                            thread.emit_update(username, "Tài khoản hoặc mật khẩu sai", "", "", "", selected_game_type)
                        return
                else:
                    login_success = True

            if login_success:
                if mode == "Lixi API":
                    max_token_attempts = 5
                    token_attempt = 0
                    while token_attempt < max_token_attempts and not token_found:
                        page.reload()
                        time.sleep(2)
                        token_attempt += 1
                        if token_found:
                            break

                    if not access_token:
                        with file_lock:
                            with open('taikhoan.txt', 'r', encoding='utf-8') as file:
                                lines = file.readlines()
                            updated_lines = []
                            found = False
                            for line in lines:
                                parts = line.strip().split('|')
                                if len(parts) >= 2 and parts[0] == username and parts[1] == password:
                                    while len(parts) < 6:
                                        parts.append('')
                                    parts[5] = "NO TOKEN"
                                    updated_lines.append('|'.join(parts) + '\n')
                                    found = True
                                else:
                                    updated_lines.append(line)
                            if not found:
                                updated_lines.append(f"{username}|{password}||||NO TOKEN\n")
                            with open('taikhoan.txt', 'w', encoding='utf-8') as file:
                                file.writelines(updated_lines)
                        if thread:
                            thread.emit_update(username, "Không lấy được token", "", "", "", selected_game_type)
                        return

                if selected_game_type == "JDB":
                    JDB_BCB(page, link, username, password, access_token, browser, thread, mode)
                elif selected_game_type in [
                    "JDB_KEONO_0.4", "JDB_TCMM_0.4", "JDB_RB_0.17",
                    "JDB_VDV", "JDB_CGTM_0.2", "JDB_VOMR_0.4", "JDB_TCMM2_0.4", "JDB_KN2_0.4"
                ]:
                    JDB_KEONO_0_4(page, link, username, password, access_token, browser, thread, mode,
                                  selected_game_type)
                elif selected_game_type == "JDB_KBCC_0.25":
                    JDB_KBCC_0_25(page, link, username, password, access_token, browser, thread, mode)
                elif selected_game_type == "CUON_TIEN":
                    CUON_TIEN(page, link, username, password, access_token, browser, thread, mode, click_count)
                elif selected_game_type == "THAN_LONG":
                    THAN_LONG(page, link, username, password, access_token, browser, thread, mode, click_count)
                elif selected_game_type == "PG":  # Handle all PG games
                    PG(page, link, username, password, access_token, browser, thread, mode, click_count)
                elif selected_game_type == "CQ9-BC1L":
                    CQ9_BC1L(page, link, username, password, access_token, browser, thread, mode)
                elif selected_game_type == "CQ9-CHK":
                    CQ9_CHK(page, link, username, password, access_token, browser, thread, mode)
                elif selected_game_type in [
                    "ĐÁNH CÁ VUI VẺ", "NỔ CÁ ĐẾN RỒI", "VUA ĐÁNH CÁ", "JACKPOT VUA MAY MẮN",
                    "CHUYÊN GIA SĂN RỒNG", "JACKPOT VUA ĐẠI DƯƠNG", "KHỦNG LONG 2", "TIỀN LONG ĐÁNH CÁ"
                ]:
                    NEW_FISHING_GAMES(page, link, username, password, access_token, browser, thread, mode)
                else:
                    SSBR(page, link, username, password, access_token, browser, selected_game_type, thread, mode)

            else:
                with file_lock:
                    with open('taikhoan.txt', 'r', encoding='utf-8') as file:
                        lines = file.readlines()
                    updated_lines = []
                    found = False
                    for line in lines:
                        parts = line.strip().split('|')
                        if len(parts) >= 2 and parts[0] == username and parts[1] == password:
                            while len(parts) < 6:
                                parts.append('')
                            parts[5] = "LOI CAPTCHA"
                            updated_lines.append('|'.join(parts) + '\n')
                            found = True
                        else:
                            updated_lines.append(line)
                    if not found:
                        updated_lines.append(f"{username}|{password}||||LOI CAPTCHA\n")
                    with open('taikhoan.txt', 'w', encoding='utf-8') as file:
                        file.writelines(updated_lines)
                if thread:
                    thread.emit_update(username, "Lỗi CAPTCHA", "", "", "", selected_game_type)

    except Exception as e:
        with file_lock:
            with open('taikhoan.txt', 'r', encoding='utf-8') as file:
                lines = file.readlines()
            updated_lines = []
            found = False
            for line in lines:
                parts = line.strip().split('|')
                if len(parts) >= 2 and parts[0] == username and parts[1] == password:
                    while len(parts) < 6:
                        parts.append('')
                    parts[5] = "LOI"
                    updated_lines.append('|'.join(parts) + '\n')
                    found = True
                else:
                    updated_lines.append(line)
            if not found:
                updated_lines.append(f"{username}|{password}||||LOI\n")
            with open('taikhoan.txt', 'w', encoding='utf-8') as file:
                file.writelines(updated_lines)
        if thread:
            thread.emit_update(username, f"Lỗi không xác định trong Playwright: {str(e)}", "", "", "", selected_game_type)
    finally:
        try:
            if browser:
                browser.close()
        except Exception as e:
            print(f"Lỗi khi đóng trình duyệt: {str(e)}")

def check_network(timeout=5):
    try:
        response = requests.get('https://www.google.com', timeout=timeout)
        if response.status_code == 200:
            return True
        return False
    except requests.RequestException:
        return False

def get_current_ip(proxy=None, timeout=5):
    try:
        if proxy:
            proxies = {"http": proxy, "https": proxy}
            response = requests.get('https://api.ipify.org?format=json', proxies=proxies, timeout=timeout)
        else:
            response = requests.get('https://api.ipify.org?format=json', timeout=timeout)
        if response.status_code == 200:
            return response.json().get("ip")
        return None
    except requests.RequestException:
        return None

def read_proxy_file(file_path):
    proxies = {}
    with open(file_path, 'r') as file:
        for line in file.readlines():
            parts = line.strip().split('|')
            if len(parts) == 2:
                proxies[parts[0]] = parts[1]
    return proxies

def read_link(file_path):
    with open(file_path, 'r', encoding='utf-8') as file:
        return file.read().strip()

def convert_to_csv(input_file, output_file):
    headers = ['Username', 'Password', 'Initial_Balance', 'Final_Balance', 'Lixi', 'Status']
    with open(input_file, 'r', encoding='utf-8') as infile:
        lines = [line.strip().split('|') for line in infile.readlines() if line.strip()]
    with open(output_file, 'w', encoding='utf-8-sig', newline='') as outfile:
        writer = csv.writer(outfile)
        writer.writerow(headers)
        for line in lines:
            while len(line) < 6:
                line.append('')
            writer.writerow(line)

class AutomationThread(QThread):
    update_table = pyqtSignal(str, str, str, str, str, str, str)

    def __init__(self, credential_queue, proxy_queue, proxies, link, game_type, main_window, mode, click_count):
        super().__init__()
        self.credential_queue = credential_queue
        self.proxy_queue = proxy_queue
        self.proxies = proxies
        self.link = link
        self.game_type = game_type
        self.main_window = main_window
        self.mode = mode
        self.click_count = click_count

    def run(self):
        process_account(self.credential_queue, self.proxy_queue, self.proxies, self.link, self.game_type, self, self.main_window, self.mode, self.click_count)

    def emit_update(self, username, status, post_bet_balance="", final_balance="", lixi="", game_type="", ip=""):
        self.update_table.emit(username, status, post_bet_balance, final_balance, lixi, game_type, ip)

def process_account(credential_queue, proxy_queue, proxies, base_link, game_type, thread=None, main_window=None, mode="Lixi API", click_count=1):
    while not credential_queue.empty():
        if main_window and main_window.stop_requested:
            if thread:
                thread.emit_update("", "Luồng dừng do yêu cầu từ người dùng", "", "", "", game_type)
            while not credential_queue.empty():
                credential_queue.get()
                credential_queue.task_done()
            while not proxy_queue.empty():
                proxy_queue.get()
                proxy_queue.task_done()
            break

        api_key = None
        try:
            api_key = proxy_queue.get()
            username, password = credential_queue.get()

            if thread:
                thread.emit_update(username, "Đang khởi động tài khoản", "", "", "", game_type)

            with file_lock:
                with open('taikhoan.txt', 'r', encoding='utf-8') as file:
                    lines = file.readlines()
                for line in lines:
                    parts = line.strip().split('|')
                    if len(parts) >= 6 and parts[0] == username and parts[5] == "Xong":
                        if thread:
                            thread.emit_update(username, "Đã xử lý trước đó (Xong)", "", "", "", game_type)
                        credential_queue.task_done()
                        proxy_queue.task_done()
                        continue

            if main_window and main_window.stop_requested:
                if thread:
                    thread.emit_update(username, "Luồng dừng do yêu cầu từ người dùng", "", "", "", game_type)
                credential_queue.task_done()
                proxy_queue.task_done()
                break

            selected_game_type = game_type
            if game_type == "Random":
                if not main_window.selected_random_games:
                    main_window.selected_random_games = list(GAME_OPTIONS.keys())
                selected_key = random.choice(main_window.selected_random_games)
                selected_path, selected_game_type = GAME_OPTIONS[selected_key]
                link = base_link + selected_path
                if thread:
                    thread.emit_update(username, f"Đã chọn ngẫu nhiên game: {selected_game_type}", "", "", "", selected_game_type)
            else:
                link = base_link
                selected_game_type = game_type

            handler = ProxyHandler(api_key)
            proxy = proxies[api_key]
            if thread:
                thread.emit_update(username, "Đang đổi IP", "", "", "", selected_game_type)
            if handler.change_ip_using_api():
                if thread:
                    thread.emit_update(username, "Đổi IP thành công", "", "", "", selected_game_type)
                user_agent = generate_random_user_agent()
                login_with_playwright(link, username, password, proxy, user_agent, handler, thread, selected_game_type, mode, click_count)
            else:
                with file_lock:
                    with open('taikhoan.txt', 'r', encoding='utf-8') as file:
                        lines = file.readlines()
                    updated_lines = []
                    found = False
                    for line in lines:
                        parts = line.strip().split('|')
                        if len(parts) >= 2 and parts[0] == username and parts[1] == password:
                            while len(parts) < 6:
                                parts.append('')
                            parts[5] = "LOI IP"
                            updated_lines.append('|'.join(parts) + '\n')
                            found = True
                        else:
                            updated_lines.append(line)
                    if not found:
                        updated_lines.append(f"{username}|{password}||||LOI IP\n")
                    with open('taikhoan.txt', 'w', encoding='utf-8') as file:
                        file.writelines(updated_lines)
                if thread:
                    thread.emit_update(username, "Không đổi được IP", "", "", "", selected_game_type)

            credential_queue.task_done()
            proxy_queue.task_done()

        except Exception as e:
            with file_lock:
                with open('taikhoan.txt', 'r', encoding='utf-8') as file:
                    lines = file.readlines()
                updated_lines = []
                found = False
                for line in lines:
                    parts = line.strip().split('|')
                    if len(parts) >= 2 and parts[0] == username and parts[1] == password:
                        while len(parts) < 6:
                            parts.append('')
                        parts[5] = "LOI"
                        updated_lines.append('|'.join(parts) + '\n')
                        found = True
                    else:
                        updated_lines.append(line)
                if not found:
                    updated_lines.append(f"{username}|{password}||||LOI\n")
                with open('taikhoan.txt', 'w', encoding='utf-8') as file:
                    file.writelines(updated_lines)
            if thread:
                thread.emit_update(username, f"Lỗi không xác định trong luồng: {str(e)}", "", "", "", game_type)
            credential_queue.task_done()
            proxy_queue.task_done()

        finally:
            if api_key:
                proxy_queue.put(api_key)


class DownloadThread(QThread):
    progress = pyqtSignal(int)
    finished = pyqtSignal(str)
    error = pyqtSignal(str)

    def __init__(self, url, save_path):
        super().__init__()
        self.url = url
        self.save_path = save_path

    def run(self):
        try:
            response = requests.get(self.url, stream=True)
            response.raise_for_status()

            total_size = int(response.headers.get('content-length', 0))
            bytes_downloaded = 0

            with open(self.save_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
                    bytes_downloaded += len(chunk)
                    if total_size > 0:
                        percentage = int((bytes_downloaded / total_size) * 100)
                        self.progress.emit(percentage)

            self.finished.emit(self.save_path)
        except Exception as e:
            self.error.emit(str(e))


class UpdateDialog(QDialog):
    def __init__(self, parent, title, message):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setMinimumWidth(350)

        layout = QVBoxLayout(self)

        self.message_label = QLabel(message)
        self.message_label.setWordWrap(True)
        layout.addWidget(self.message_label)

        self.skip_checkbox = QCheckBox("Bỏ qua phiên bản này")
        layout.addWidget(self.skip_checkbox)

        self.button_box = QDialogButtonBox(QDialogButtonBox.Yes | QDialogButtonBox.No)
        self.button_box.accepted.connect(self.accept)
        self.button_box.rejected.connect(self.reject)
        layout.addWidget(self.button_box)

from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, \
    QPushButton, QTableWidget, QTableWidgetItem, QDialog, QScrollArea, QCheckBox, QDialogButtonBox, QMessageBox
from PyQt5.QtGui import QColor, QFont
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QLineEdit

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Tool Cược")
        self.setGeometry(100, 100, 775, 550)

        self.proxies = read_proxy_file('proxy.txt')
        self.base_link = read_link('link.txt')
        self.is_running = False
        self.stop_requested = False
        self.account_status = {}
        self.selected_random_games = []  # Khởi tạo rỗng, không tích sẵn
        self.init_ui()
        self.load_config()
        self.load_account_status()
        # <-- THÊM MỚI: KIỂM TRA CẬP NHẬT KHI KHỞI ĐỘNG -->
        # Kiểm tra xem có phải vừa cập nhật xong không
        if getattr(sys, 'frozen', False):
            current_dir = os.path.dirname(sys.executable)
            flag_file_path = os.path.join(current_dir, "update_success.flag")
            if os.path.exists(flag_file_path):
                QMessageBox.information(self, "Thành công", f"Ứng dụng đã được cập nhật thành công lên phiên bản {CURRENT_VERSION}!")
                os.remove(flag_file_path)

        # Gọi hàm kiểm tra cập nhật
        self.check_for_updates()

    def load_account_status(self):
        try:
            with open('taikhoan.txt', 'r', encoding='utf-8') as file:
                lines = file.readlines()
                for line in lines:
                    if not line.strip():
                        continue
                    parts = line.strip().split('|')
                    if len(parts) >= 2:
                        username = parts[0]
                        status = parts[5] if len(parts) >= 6 else ""
                        self.account_status[username] = status
        except Exception as e:
            print(f"Error loading account status: {str(e)}")
            self.status_label.setText(f"Lỗi khi đọc file: {str(e)}")

    def init_ui(self):
        widget = QWidget()
        self.setCentralWidget(widget)
        layout = QVBoxLayout(widget)

        # Hàng 1: 3 QComboBox và QLineEdit
        row1_layout = QHBoxLayout()

        # QComboBox cho chế độ trình duyệt
        self.browser_combo = QComboBox()
        self.browser_combo.addItems(["Ẩn trình duyệt", "Hiện trình duyệt"])
        self.browser_combo.setCurrentText("Ẩn trình duyệt")
        self.browser_combo.setFixedHeight(40)
        font = QFont()
        font.setPointSize(12)
        self.browser_combo.setFont(font)
        row1_layout.addWidget(self.browser_combo)

        # QComboBox cho game
        self.game_combo = QComboBox()
        self.game_combo.addItems([
            "Chọn Game", "Random", "JDB", "JDB_RB_0.17", "JDB_CGTM_0.2", "JDB_KBCC_0.25", "JDB_KEONO_0.4",
            "JDB_TCMM_0.4", "JDB_VDV", "JDB_VOMR_0.4", "JDB_TCMM2_0.4", "JDB_KN2_0.4", "SSBR", "SNOW&SABLE",
            "CUON_TIEN", "THAN_LONG",
            # New PG games
            "QUYẾT CHIẾN", "KỲ LÂN MÁCH NƯỚC", "NEKO MÈO THẦN", "CTL BÁNH", "WILD ĐẠO TẶC",
            "KHO BÁU AZTEC", "CAI SHEN", "THỎ MAY MẮN", "QUÝ BÀ SAY RƯỢU", "KHO BÁU GANESHA",
            "PHÁO HOA WILD", "GIẤC MƠ MA CAO", "NỮ HOÀNG TIỀN THƯỞNG", "CHUỘT MAY MẮN", "KHO BÁU THUYỀN TRƯỞNG",
            # New CQ9 games
            "CQ9-BC1L", "CQ9-CHK",
            # New fishing games
            "ĐÁNH CÁ VUI VẺ", "NỔ CÁ ĐẾN RỒI", "VUA ĐÁNH CÁ", "JACKPOT VUA MAY MẮN",
            "CHUYÊN GIA SĂN RỒNG", "JACKPOT VUA ĐẠI DƯƠNG", "KHỦNG LONG 2", "TIỀN LONG ĐÁNH CÁ"
        ])
        self.game_combo.setCurrentText("Chọn Game")
        self.game_combo.setFixedHeight(40)
        self.game_combo.setFont(font)
        self.game_combo.currentTextChanged.connect(self.on_game_selection_changed)
        row1_layout.addWidget(self.game_combo)

        # QLineEdit cho số lần click
        self.click_count_input = QLineEdit()
        self.click_count_input.setPlaceholderText("Số lần click (mặc định: 1)")
        self.click_count_input.setFixedHeight(40)
        self.click_count_input.setFont(font)
        self.click_count_input.setFixedWidth(150)
        row1_layout.addWidget(self.click_count_input)

        # QComboBox cho chế độ chạy
        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["Lixi API", "Chỉ cược", "Lixi tay"])
        self.mode_combo.setCurrentText("Lixi API")
        self.mode_combo.setFixedHeight(40)
        self.mode_combo.setFont(font)
        row1_layout.addWidget(self.mode_combo)

        layout.addLayout(row1_layout)

        # Các phần còn lại của init_ui giữ nguyên
        button_layout = QHBoxLayout()
        self.start_button = QPushButton("Chạy")
        self.start_button.clicked.connect(self.start_automation)
        self.start_button.setFixedHeight(40)
        self.start_button.setFont(font)
        self.stop_button = QPushButton("Dừng")
        self.stop_button.clicked.connect(self.stop_automation)
        self.stop_button.setEnabled(False)
        self.stop_button.setFixedHeight(40)
        self.stop_button.setFont(font)
        button_layout.addWidget(self.start_button)
        button_layout.addWidget(self.stop_button)
        layout.addLayout(button_layout)

        self.status_label = QLabel("Sẵn sàng")
        self.status_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.status_label)

        # Bảng thống kê
        self.stats_table = QTableWidget()
        self.stats_table.setColumnCount(3)
        self.stats_table.setRowCount(1)
        self.stats_table.setHorizontalHeaderLabels(["Tài khoản Xong", "Tài khoản Còn lại"])
        self.stats_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.stats_table.setFixedHeight(78)
        self.stats_table.verticalHeader().hide()
        table_width = 755
        column_width = table_width // 2
        self.stats_table.setColumnWidth(0, column_width)
        self.stats_table.setColumnWidth(1, column_width)
        font_table = QFont()
        font_table.setPointSize(20)
        self.stats_table.setFont(font_table)
        header = self.stats_table.horizontalHeader()
        header_font = QFont()
        header_font.setPointSize(14)
        header.setFont(header_font)

        done_item = QTableWidgetItem("0")
        done_item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)
        self.stats_table.setItem(0, 0, done_item)
        remaining_item = QTableWidgetItem("0")
        remaining_item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)
        self.stats_table.setItem(0, 1, remaining_item)
        layout.addWidget(self.stats_table)

        # Bảng kết quả chính
        self.result_table = QTableWidget()
        self.result_table.setColumnCount(7)
        self.result_table.setHorizontalHeaderLabels(
            ["Tài Khoản", "Trạng thái", "Số dư trước", "Số dư sau", "Lì xì", "Game", "IP"])
        self.result_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.result_table.setColumnWidth(0, 120)
        self.result_table.setColumnWidth(1, 150)
        self.result_table.setColumnWidth(2, 80)
        self.result_table.setColumnWidth(3, 80)
        self.result_table.setColumnWidth(4, 80)
        self.result_table.setColumnWidth(5, 80)
        self.result_table.setColumnWidth(6, 150)
        layout.addWidget(self.result_table)

        self.progress_bar = QProgressBar(self)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.hide() # Ẩn đi lúc ban đầu
        layout.addWidget(self.progress_bar)

    def check_for_updates(self):
        # !!! THAY THẾ CÁC GIÁ TRỊ SAU !!!
        repo_owner = "blackshark9992"
        repo_name = "AUTO_CUOC"  # Tên kho chứa của tool Auto_game

        api_url = f"https://api.github.com/repos/{repo_owner}/{repo_name}/releases/latest"

        try:
            response = requests.get(api_url, timeout=5)
            response.raise_for_status()
            latest_release = response.json()
            latest_version = latest_release["tag_name"].replace('v', '')

            # Đọc phiên bản đã bỏ qua từ config
            config = self.load_config_data()
            skipped_version = config.get('skipped_version', '')

            # Chỉ hiển thị thông báo nếu phiên bản mới hơn và chưa bị bỏ qua
            if latest_version > CURRENT_VERSION and latest_version != skipped_version:
                message = f"Đã có phiên bản mới ({latest_version})!\nPhiên bản của bạn là ({CURRENT_VERSION}).\n\nBạn có muốn cập nhật không?"

                dialog = UpdateDialog(self, "Thông báo cập nhật", message)
                result = dialog.exec_()

                if result == QDialog.Accepted:
                    download_url = latest_release["assets"][0]["browser_download_url"]
                    self.start_update_process(download_url)
                elif dialog.skip_checkbox.isChecked():
                    self.save_skipped_version(latest_version)

        except Exception as e:
            print(f"Không thể kiểm tra cập nhật: {e}")

    def load_config_data(self):
        """Chỉ đọc và trả về dữ liệu từ file config."""
        try:
            if os.path.exists('config.json'):
                with open('config.json', 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            logging.error(f"Lỗi khi đọc config data: {e}")
        return {}

    def save_skipped_version(self, version_to_skip):
        """Lưu phiên bản cần bỏ qua vào file config."""
        try:
            config = self.load_config_data()
            config['skipped_version'] = version_to_skip
            with open('config.json', 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
            logging.info(f"Đã lưu phiên bản cần bỏ qua: {version_to_skip}")
        except Exception as e:
            logging.error(f"Lỗi khi lưu phiên bản bỏ qua: {e}")

    # --- THÊM MỚI: HÀM TẢI CONFIG ---
    def load_config(self):
        try:
            if not os.path.exists('config.json'):
                default_config = {
                    'skipped_version': ''  # Thêm key mới
                }
                with open('config.json', 'w', encoding='utf-8') as f:
                    json.dump(default_config, f, indent=4, ensure_ascii=False)
        except Exception as e:
            logging.error(f"Lỗi khi tải hoặc tạo config: {e}")

    def start_update_process(self, download_url):
        self.progress_bar.setValue(0)
        self.progress_bar.show()
        self.start_button.setEnabled(False)

        if getattr(sys, 'frozen', False):
            current_dir = os.path.dirname(sys.executable)
        else:
            current_dir = os.path.dirname(__file__)
        self.update_file_path_temp = os.path.join(current_dir, "update.tmp")

        self.download_thread = DownloadThread(download_url, self.update_file_path_temp)
        self.download_thread.progress.connect(self.update_progress)
        self.download_thread.finished.connect(self.on_download_finished)
        self.download_thread.error.connect(self.on_download_error)
        self.download_thread.start()

    def update_progress(self, percentage):
        self.progress_bar.setValue(percentage)

    def on_download_error(self, error_message):
        QMessageBox.critical(self, "Lỗi", f"Tải bản cập nhật thất bại: {error_message}")
        self.progress_bar.hide()
        self.start_button.setEnabled(True)

    def on_download_finished(self, downloaded_file_path):
        self.progress_bar.setFormat("Hoàn thành! Khởi động lại trong 3 giây...")
        QTimer.singleShot(3000, self.launch_updater_and_exit)

    def launch_updater_and_exit(self):
        current_file_path = sys.executable
        file_name = os.path.basename(current_file_path)
        current_dir = os.path.dirname(current_file_path)
        updater_script_path = os.path.join(current_dir, "updater.bat")
        flag_file_path = os.path.join(current_dir, "update_success.flag")

        script_content = f"""
@echo off
echo Vui long cho trong giay lat de hoan tat cap nhat...
TIMEOUT /T 2 /NOBREAK > NUL
DEL "{current_file_path}"
REN "{self.update_file_path_temp}" "{file_name}"
echo. > "{flag_file_path}"
START "" "{current_file_path}"
(DEL "%~f0" & exit)
"""
        with open(updater_script_path, "w") as f:
            f.write(script_content)

        subprocess.Popen([updater_script_path])
        sys.exit(0)

    def on_game_selection_changed(self, game_type):
        """Xử lý khi thay đổi lựa chọn game trong QComboBox."""
        if game_type == "Random":
            self.open_random_games_dialog()
            # Nếu không chọn game nào, đặt lại về giá trị trước đó
            if not self.selected_random_games:
                self.game_combo.blockSignals(True)  # Chặn tín hiệu để tránh đệ quy
                self.game_combo.setCurrentText("Random")  # Hoặc giá trị trước đó nếu cần
                self.game_combo.blockSignals(False)

    def open_random_games_dialog(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Chọn game cho Random")
        dialog.setFixedSize(300, 400)

        layout = QVBoxLayout()
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)

        self.game_checkboxes = {}
        for game in GAME_OPTIONS.keys():
            checkbox = QCheckBox(game)
            # Không tích sẵn bất kỳ game nào
            self.game_checkboxes[game] = checkbox
            scroll_layout.addWidget(checkbox)

        scroll.setWidget(scroll_content)
        layout.addWidget(scroll)

        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(lambda: self.save_random_games(dialog))
        button_box.rejected.connect(dialog.reject)
        layout.addWidget(button_box)

        dialog.setLayout(layout)
        dialog.exec_()

    def save_random_games(self, dialog):
        self.selected_random_games = [game for game, checkbox in self.game_checkboxes.items() if checkbox.isChecked()]
        if not self.selected_random_games:
            QMessageBox.warning(self, "Cảnh báo", "Bạn phải chọn ít nhất một game!")
            return  # Không đóng dialog nếu không chọn game
        dialog.accept()

    def start_automation(self):
        if self.is_running:
            return
        global headless_mode, use_api

        print("Starting automation...")
        print(f"GAME_OPTIONS: {GAME_OPTIONS}")
        print(f"Base link: {self.base_link}")

        try:
            if not GAME_OPTIONS:
                self.status_label.setText("Lỗi: GAME_OPTIONS rỗng hoặc không được khởi tạo")
                return

            # Lấy giá trị từ 3 QComboBox và QLineEdit
            browser_mode = self.browser_combo.currentText()
            game_type = self.game_combo.currentText()
            mode = self.mode_combo.currentText()
            click_count_text = self.click_count_input.text().strip()

            # Xử lý số lần click
            try:
                self.click_count = int(click_count_text) if click_count_text else 1
                if self.click_count < 1:
                    self.status_label.setText("Lỗi: Số lần click phải lớn hơn hoặc bằng 1")
                    return
            except ValueError:
                self.status_label.setText("Lỗi: Số lần click phải là số nguyên")
                return

            headless_mode = browser_mode == "Ẩn trình duyệt"
            use_api = mode == "Lixi API"

            link = None
            if game_type == "Random":
                if not self.base_link:
                    self.status_label.setText("Lỗi: Không đọc được base_link từ link.txt")
                    return
                if not self.selected_random_games:
                    self.open_random_games_dialog()
                    if not self.selected_random_games:
                        self.status_label.setText("Lỗi: Chưa chọn game cho chế độ Random")
                        return
                link = self.base_link
                self.status_label.setText(
                    f"Chế độ {browser_mode} | Random (tùy chỉnh: {', '.join(self.selected_random_games)}) | Click: {self.click_count} | {mode}")
            else:
                if game_type not in GAME_OPTIONS:
                    self.status_label.setText(f"Lỗi: Game {game_type} không hợp lệ")
                    return
                link = self.base_link + GAME_OPTIONS[game_type][0]
                print(f"Generated link: {link}")
                self.status_label.setText(f"Đã chọn: {browser_mode} | {game_type} | Click: {self.click_count} | {mode}")

            if not link or not isinstance(link, str):
                self.status_label.setText("Lỗi: Link không hợp lệ")
                return

            # Làm mới bảng kết quả và thống kê
            self.result_table.setRowCount(0)
            done_count = sum(1 for s in self.account_status.values() if s == "Xong")
            total_accounts = len(self.account_status)
            remaining_count = total_accounts - done_count
            done_item = QTableWidgetItem(str(done_count))
            done_item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)
            self.stats_table.setItem(0, 0, done_item)
            remaining_item = QTableWidgetItem(str(remaining_count))
            remaining_item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)
            self.stats_table.setItem(0, 1, remaining_item)

            self.is_running = True
            self.stop_requested = False
            self.start_button.setEnabled(False)
            self.stop_button.setEnabled(True)
            self.status_label.setText("Đang khởi động...")
            threading.Thread(target=self.run_automation, args=(self.proxies, link, game_type, mode, self.click_count),
                             daemon=True).start()

        except Exception as e:
            print(f"Exception: {str(e)}")
            self.status_label.setText(f"Lỗi khi khởi động: {str(e)}")
            self.is_running = False
            self.start_button.setEnabled(True)
            self.stop_button.setEnabled(False)

    def stop_automation(self):
        if not self.is_running:
            return
        self.stop_requested = True
        self.status_label.setText("Yêu cầu dừng, đang chờ hoàn thành các luồng hiện tại...")

    def run_automation(self, proxies, link, game_type, mode, click_count):
        retry_count = 0
        max_retries = 5
        threads = []
        try:
            while retry_count < max_retries and not self.stop_requested:
                retry_count += 1
                credentials = read_all_credentials('taikhoan.txt')
                retry_credentials = []

                for username, password in credentials:
                    with open('taikhoan.txt', 'r', encoding='utf-8') as file:
                        for line in file.readlines():
                            if not line.strip():
                                continue
                            parts = line.strip().split('|')
                            if len(parts) >= 2 and parts[0] == username:
                                status = parts[5] if len(parts) >= 6 else ""
                                if status not in ["Xong", "TK MK SAI"]:
                                    retry_credentials.append((username, password))
                                    break

                if not retry_credentials:
                    self.status_label.setText(f"Hoàn thành toàn bộ sau {retry_count} vòng!")
                    ngaytao = datetime.now().strftime('%Y%m%d')
                    csv_filename = f'taikhoan_{ngaytao}.csv'
                    convert_to_csv('taikhoan.txt', csv_filename)
                    break

                self.status_label.setText(
                    f"Đang chạy vòng {retry_count}: Có {len(retry_credentials)} tài khoản cần xử lý, mode: {mode}, click: {click_count}")

                credential_queue = Queue()
                for username, password in retry_credentials:
                    credential_queue.put((username, password))

                proxy_queue = Queue()
                for api_key in proxies.keys():
                    proxy_queue.put(api_key)

                threads.clear()
                num_threads = min(len(proxies), len(retry_credentials))
                for _ in range(num_threads):
                    t = AutomationThread(credential_queue, proxy_queue, proxies, link, game_type, self, mode,
                                         click_count)
                    t.update_table.connect(self.add_result_to_table)
                    threads.append(t)
                    t.start()
                    time.sleep(1)

                timeout = 60
                start_time = time.time()
                while not credential_queue.empty() and time.time() - start_time < timeout:
                    if self.stop_requested:
                        break
                    time.sleep(0.1)
                credential_queue.join()

                for t in threads:
                    t.wait()

                self.status_label.setText(f"Đã xong vòng {retry_count}")

                if self.stop_requested:
                    self.status_label.setText("Đã dừng chương trình theo yêu cầu")
                    break

            if retry_count >= max_retries:
                self.status_label.setText(f"Đạt giới hạn {max_retries} vòng. Dừng chương trình.")

        except Exception as e:
            self.status_label.setText(f"Lỗi trong quá trình chạy: {str(e)}")

        finally:
            for t in threads:
                if t.isRunning():
                    t.quit()
                    t.wait()
            self.is_running = False
            self.start_button.setEnabled(True)
            self.stop_button.setEnabled(False)
            if self.status_label.text() == "Yêu cầu dừng, đang chờ hoàn thành các luồng hiện tại...":
                self.status_label.setText("Đã dừng chương trình theo yêu cầu")

    def add_result_to_table(self, username, status, post_bet_balance, final_balance, lixi, game_type, ip=""):
        if not username:  # Trường hợp thông báo lỗi chung
            return

        # Ánh xạ trạng thái hiển thị về trạng thái thô
        status_mapping = {
            "Không có kết nối mạng": "MANG LOI",
            "Proxy lỗi": "PROXY LOI",
            "Tài khoản hoặc mật khẩu sai": "TK MK SAI",
            "Không lấy được token": "NO TOKEN",
            "Lỗi CAPTCHA": "LOI CAPTCHA",
            "Không đổi được IP": "LOI IP",
            "Không đủ tiền để cược": "KHONG DU TIEN",
            "Không tìm thấy selector, dừng xử lý!": "KHONG TIM THAY SELECTOR",
            "Gọi API withdraw thất bại, mã lỗi": "LOI API WITHDRAW",
            "Luồng dừng do yêu cầu từ người dùng": "DUNG YEU CAU"
        }

        # Ánh xạ các trạng thái lỗi có chứa thông tin chi tiết (dùng regex)
        original_status = status
        if re.match(r"Lỗi không xác định trong Playwright:.*", status):
            status = "LOI"
        elif re.match(r"Lỗi không xác định trong luồng:.*", status):
            status = "LOI"
        elif re.match(r"Lỗi khi nhấp:.*", status):
            status = "LOI"
        elif re.match(r"Timeout khi tìm selector:.*", status):
            status = "LOI"
        elif re.match(r"Lỗi xử lý (SSBR|SNOW&SABLE|JDB|CUON_TIEN):.*", status):
            status = "LOI"
        elif re.match(r"Lỗi lấy số dư sau đặt cược:.*", status):
            status = "LOI API BALANCE"
        elif re.match(r"Lỗi API withdraw:.*", status):
            status = "LOI API WITHDRAW"
        elif re.match(r"Lỗi API hồng bao:.*", status):
            status = "LOI API HONG BAO"
        elif re.match(r"Lỗi API số dư sau lì xì:.*", status):
            status = "LOI API BALANCE"
        elif re.match(r"Gọi API withdraw thất bại, mã lỗi:.*", status):
            status = "LOI API WITHDRAW"
        else:
            status = status_mapping.get(status, status)

        # Cập nhật trạng thái trong bộ nhớ
        self.account_status[username] = status

        # Danh sách các trạng thái lỗi
        error_statuses = [
            "MANG LOI", "PROXY LOI", "TK MK SAI", "NO TOKEN", "LOI CAPTCHA", "LOI", "LOI IP",
            "KHONG DU TIEN", "KHONG TIM THAY SELECTOR", "LOI API BALANCE", "LOI API WITHDRAW",
            "LOI API HONG BAO", "DUNG YEU CAU"
        ]

        # Tìm dòng hiện có với username
        row_found = -1
        for row in range(self.result_table.rowCount()):
            if self.result_table.item(row, 0) and self.result_table.item(row, 0).text() == username:
                row_found = row
                break

        # Cài đặt giới hạn số dòng tối đa
        MAX_ROWS = 200

        if row_found >= 0:
            # Cập nhật dòng hiện có
            self.result_table.setItem(row_found, 1, QTableWidgetItem(original_status))
            if post_bet_balance:
                self.result_table.setItem(row_found, 2, QTableWidgetItem(post_bet_balance))
            if final_balance:
                self.result_table.setItem(row_found, 3, QTableWidgetItem(final_balance))
            if lixi:
                self.result_table.setItem(row_found, 4, QTableWidgetItem(str(lixi)))
            if game_type:
                self.result_table.setItem(row_found, 5, QTableWidgetItem(game_type))
            if ip:
                self.result_table.setItem(row_found, 6, QTableWidgetItem(ip))
        else:
            # Thêm dòng mới
            row_count = self.result_table.rowCount()
            self.result_table.insertRow(row_count)
            self.result_table.setItem(row_count, 0, QTableWidgetItem(username))
            self.result_table.setItem(row_count, 1, QTableWidgetItem(original_status))
            self.result_table.setItem(row_count, 2, QTableWidgetItem(post_bet_balance or ""))
            self.result_table.setItem(row_count, 3, QTableWidgetItem(final_balance or ""))
            self.result_table.setItem(row_count, 4, QTableWidgetItem(str(lixi) if lixi else ""))
            self.result_table.setItem(row_count, 5, QTableWidgetItem(game_type or ""))
            self.result_table.setItem(row_count, 6, QTableWidgetItem(ip or ""))

        # Lưu trữ tất cả dữ liệu trong bảng
        rows_data = []
        for row in range(self.result_table.rowCount()):
            row_data = []
            for col in range(self.result_table.columnCount()):
                item = self.result_table.item(row, col)
                row_data.append(item.text() if item else "")
            # Ánh xạ lại trạng thái hiển thị về trạng thái thô để kiểm tra
            display_status = row_data[1]
            mapped_status = display_status
            if re.match(r"Lỗi không xác định trong (Playwright|luồng):.*", display_status):
                mapped_status = "LOI"
            elif re.match(r"Lỗi khi nhấp:.*", display_status):
                mapped_status = "LOI"
            elif re.match(r"Timeout khi tìm selector:.*", display_status):
                mapped_status = "LOI"
            elif re.match(r"Lỗi xử lý (SSBR|SNOW&SABLE|JDB|CUON_TIEN):.*", display_status):
                mapped_status = "LOI"
            elif re.match(r"Lỗi lấy số dư sau đặt cược:.*", display_status):
                mapped_status = "LOI API BALANCE"
            elif re.match(r"Lỗi API (withdraw|hồng bao|số dư sau lì xì):.*", display_status):
                mapped_status = "LOI API WITHDRAW" if "withdraw" in display_status else "LOI API HONG BAO" if "hồng bao" in display_status else "LOI API BALANCE"
            elif re.match(r"Gọi API withdraw thất bại, mã lỗi:.*", display_status):
                mapped_status = "LOI API WITHDRAW"
            else:
                mapped_status = status_mapping.get(display_status, display_status)
            row_data[1] = mapped_status
            rows_data.append(row_data)

        # Định nghĩa các trạng thái cuối cùng
        final_statuses = ["Xong"] + error_statuses

        # Xóa các dòng có trạng thái lỗi, giữ lại "Xong" và trạng thái trung gian
        rows_to_keep = []
        for row_data in rows_data:
            current_status = row_data[1]
            if current_status in final_statuses:
                if current_status == "Xong":
                    rows_to_keep.append(row_data)
            else:
                rows_to_keep.append(row_data)

        # Sắp xếp lại: đẩy các dòng "Xong" xuống dưới
        done_rows = [row for row in rows_to_keep if row[1] == "Xong"]
        intermediate_rows = [row for row in rows_to_keep if row[1] != "Xong"]
        sorted_rows = intermediate_rows + done_rows

        # Nếu số dòng vượt quá giới hạn, xóa các dòng "Xong" cũ nhất (ở cuối bảng)
        while len(sorted_rows) > MAX_ROWS:
            # Tìm dòng "Xong" cuối cùng để xóa
            for i in range(len(sorted_rows) - 1, -1, -1):
                if sorted_rows[i][1] == "Xong":
                    sorted_rows.pop(i)
                    break
            else:
                # Nếu không còn dòng "Xong" để xóa, xóa dòng trung gian cũ nhất (ở đầu danh sách)
                if sorted_rows:
                    sorted_rows.pop(0)

        # Xóa tất cả các dòng hiện tại
        self.result_table.setRowCount(0)

        # Thêm lại các dòng đã sắp xếp và tô màu
        for row_data in sorted_rows:
            row_count = self.result_table.rowCount()
            self.result_table.insertRow(row_count)
            for col, value in enumerate(row_data):
                if col == 1:
                    item = QTableWidgetItem(row_data[1])
                    for display_status, mapped_status in status_mapping.items():
                        if mapped_status == value:
                            item = QTableWidgetItem(display_status)
                            break
                    if re.match(r"Lỗi không xác định trong (Playwright|luồng):.*", value) or \
                            re.match(r"Lỗi khi nhấp:.*", value) or \
                            re.match(r"Timeout khi tìm selector:.*", value) or \
                            re.match(r"Lỗi xử lý (SSBR|SNOW&SABLE|JDB|CUON_TIEN):.*", value) or \
                            re.match(r"Lỗi lấy số dư sau đặt cược:.*", value) or \
                            re.match(r"Lỗi API (withdraw|hồng bao|số dư sau lì xì):.*", value) or \
                            re.match(r"Gọi API withdraw thất bại, mã lỗi:.*", value):
                        item = QTableWidgetItem(value)
                else:
                    item = QTableWidgetItem(value)
                if row_data[1] == "Xong":
                    item.setBackground(QColor(255, 255, 0))
                self.result_table.setItem(row_count, col, item)

        # Cập nhật STT
        total_rows = self.result_table.rowCount()
        for r in range(total_rows):
            stt = total_rows - r
            self.result_table.setVerticalHeaderItem(r, QTableWidgetItem(str(stt)))

        self.result_table.scrollToTop()

        # Cập nhật bảng thống kê
        done_count = sum(1 for s in self.account_status.values() if s == "Xong")
        total_accounts = len(self.account_status)
        remaining_count = total_accounts - done_count

        done_item = QTableWidgetItem(str(done_count))
        done_item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)
        self.stats_table.setItem(0, 0, done_item)

        remaining_item = QTableWidgetItem(str(remaining_count))
        remaining_item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)
        self.stats_table.setItem(0, 1, remaining_item)

        # Đảm bảo GUI được cập nhật ngay lập tức
        QApplication.processEvents()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())