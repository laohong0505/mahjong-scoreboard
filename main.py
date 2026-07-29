import os
import sys
import socket
import threading
import webbrowser
import multiprocessing 
import customtkinter as ctk
import qrcode
import webview
from flask import Flask, render_template
from flask_socketio import SocketIO, emit

def get_resource_path(relative_path):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)

app = Flask(__name__, template_folder=get_resource_path('templates'))
app.config['SECRET_KEY'] = 'secret!'
socketio = SocketIO(app, cors_allowed_origins="*", async_mode=None)

# 初始数据配置
game_data = {
    "font_family": "'Microsoft YaHei', sans-serif",
    "font_size": 19,      # 🚀 默认19号字
    "theme": "gold",       # 🚀 默认黑金皮肤
    "title": "广东红中麻将巅峰赛",
    "subtitle": "仅供娱乐 禁止赌博",
    "players": [
        {"id": "p1", "name": "", "score": "0"},
        {"id": "p2", "name": "", "score": "0"},
        {"id": "p3", "name": "", "score": "0"},
        {"id": "p4", "name": "", "score": "0"}
    ],
    "msg1": ""
}

@app.route('/')
def control(): return render_template('control.html')

@app.route('/display')
def display(): return render_template('display.html')

@socketio.on('connect')
def handle_connect(): emit('update_data', game_data)

@socketio.on('sync_data')
def handle_sync(new_data):
    global game_data
    game_data = new_data
    emit('update_data', game_data, broadcast=True)

def start_server():
    try:
        socketio.run(app, host='0.0.0.0', port=5000, use_reloader=False, allow_unsafe_werkzeug=True)
    except OSError: pass

def run_board_process():
    webview.create_window(
        '直播计分器看板', 
        'http://127.0.0.1:5000/display',
        width=950, height=950, 
        frameless=True, 
        on_top=True, 
        background_color='#00FF00', 
        resizable=True,  # 🚀 允许手动调整窗口大小
        easy_drag=True   # 🚀 无边框模式下按住窗口任意处即可拖动
    )
    webview.start()

class ControlApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("直播计分器 - 控制中心")
        self.geometry("480x680")
        try: self.iconbitmap(get_resource_path("logo.ico"))
        except: pass
        
        local_ip = "127.0.0.1"
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
            s.close()
        except: pass

        ctk.CTkLabel(self, text="🎮 直播计分器控制中心", font=("Microsoft YaHei", 24, "bold")).pack(pady=(20, 10))
        f1 = ctk.CTkFrame(self, fg_color="#f8f9fa")
        f1.pack(pady=10, padx=20, fill="x")
        self.btn_launch = ctk.CTkButton(f1, text="🚀 开启展示看板 (可缩放/拖动)", command=self.toggle_board, fg_color="#e67e22")
        self.btn_launch.pack(pady=20)

        f2 = ctk.CTkFrame(self, fg_color="#f8f9fa")
        f2.pack(pady=10, padx=20, fill="x")
        ctk.CTkButton(f2, text="💻 网页控制台", command=lambda: webbrowser.open("http://127.0.0.1:5000/"), fg_color="#2980b9").pack(pady=(10, 5))
        qr_img = qrcode.make(f"http://{local_ip}:5000/").get_image()
        ctk_qr = ctk.CTkImage(light_image=qr_img, dark_image=qr_img, size=(120, 120))
        ctk.CTkLabel(f2, image=ctk_qr, text="").pack(pady=(5, 10))
        ctk.CTkLabel(f2, text=f"手机扫码控制: {local_ip}", font=("Microsoft YaHei", 10)).pack(pady=(0, 10))
        self.board_process = None

    def toggle_board(self):
        if self.board_process and self.board_process.is_alive():
            self.board_process.terminate()
            self.btn_launch.configure(text="🚀 开启展示看板", fg_color="#e67e22")
        else:
            self.board_process = multiprocessing.Process(target=run_board_process, daemon=True)
            self.board_process.start()
            self.btn_launch.configure(text="❌ 关闭展示看板", fg_color="#c0392b")

if __name__ == '__main__':
    multiprocessing.freeze_support()
    threading.Thread(target=start_server, daemon=True).start()
    ControlApp().mainloop()