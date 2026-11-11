# type: ignore
# src_python\ipc.py

import json
import subprocess
import threading
import uuid
from pathlib import Path

from .preferences import console_flags


def _debug_print(text: str) -> None:
    if console_flags.ipc_console_log:
        print(text)


class IPCManager:
    def __init__(self):
        self.process = None
        self.listener_thread = None
        self.stderr_thread = None
        self.is_running = False
        self.pending_requests = {}
        self.lock = threading.Lock()

        self.start_process()

    def start_process(self):
        exe_path = Path(__file__).parent / "bin" / "ptbd.exe"
        if not exe_path.exists():
            print(f"Python Debug: binary not found at {exe_path}")
            return

        try:
            self.process = subprocess.Popen(
                [str(exe_path)],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                bufsize=1,
            )

            self.is_running = True

            self.listener_thread = threading.Thread(
                target=self._listen_stdout, daemon=True
            )
            self.listener_thread.start()

            self.stderr_thread = threading.Thread(
                target=self._listen_stderr, daemon=True
            )
            self.stderr_thread.start()

        except OSError as e:
            print(f"Python Debug: failed to start process: {e}")

    def _listen_stdout(self):
        while self.is_running and self.process and self.process.stdout:
            line = self.process.stdout.readline()
            if not line:
                break

            trimmed = line.strip()
            _debug_print(f"Rust -> Python (JSON): {trimmed}")

            # 受信したJSONパースと待機解除処理
            try:
                data = json.loads(trimmed)
                req_id = data.get("id")

                with self.lock:
                    if req_id and req_id in self.pending_requests:
                        self.pending_requests[req_id]["response"] = data
                        self.pending_requests[req_id]["event"].set()
            except json.JSONDecodeError:
                pass

    def _listen_stderr(self):
        while self.is_running and self.process and self.process.stderr:
            line = self.process.stderr.readline()
            if not line:
                break
            _debug_print(f"Rust Log: {line.strip()}")

    def send_message(self, message: str):
        if self.process and self.process.stdin:
            try:
                self.process.stdin.write(message + "\n")
                self.process.stdin.flush()
                _debug_print(f"Python Debug: sent message -> {message}")
            except (BrokenPipeError, OSError) as e:
                print(f"Python Debug: failed to send message: {e}")

    # 同期待機リクエスト（レスポンス完了までブロック）
    def send_request_sync(
        self, action: str, params: dict | None = None, timeout: float = 3.0
    ) -> dict:
        req_id = f"req_{uuid.uuid4().hex[:8]}"
        payload = {
            "id": req_id,
            "action": action,
            "params": params if params is not None else {},
        }

        event = threading.Event()

        with self.lock:
            self.pending_requests[req_id] = {"event": event, "response": None}

        json_str = json.dumps(payload, ensure_ascii=False)
        self.send_message(json_str)

        # レスポンスの到着を指定秒数待機
        completed = event.wait(timeout=timeout)

        with self.lock:
            req_info = self.pending_requests.pop(req_id, None)

        if completed and req_info and req_info["response"]:
            return req_info["response"]

        return {
            "id": req_id,
            "status": "err",
            "result": None,
            "error": "Request timeout",
        }

    # 非同期リクエスト（レスポンスを待たずに送信のみ行いreq_idを即返却）
    def send_request_async(self, action: str, params: dict | None = None) -> str:
        req_id = f"req_{uuid.uuid4().hex[:8]}"
        payload = {
            "id": req_id,
            "action": action,
            "params": params if params is not None else {},
        }

        json_str = json.dumps(payload, ensure_ascii=False)
        self.send_message(json_str)
        return req_id

    def stop_process(self):
        self.is_running = False
        if self.process and self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self.process.kill()
            _debug_print("Python Debug: process terminated")
        self.process = None


_ipc_manager = None


def register():
    global _ipc_manager
    _ipc_manager = IPCManager()


def unregister():
    global _ipc_manager
    if _ipc_manager:
        _ipc_manager.stop_process()
        _ipc_manager = None


# 同期用外部関数
def send_request_sync(
    action: str, params: dict | None = None, timeout: float = 3.0
) -> dict:
    # global _ipc_manager
    if _ipc_manager:
        return _ipc_manager.send_request_sync(action, params, timeout=timeout)
    print("Python Debug: IPCManager is not registered")
    return {"status": "err", "error": "IPCManager is not registered"}


# 非同期用外部関数
def send_request_async(action: str, params: dict | None = None) -> str:
    # global _ipc_manager
    if _ipc_manager:
        return _ipc_manager.send_request_async(action, params)
    print("Python Debug: IPCManager is not registered")
    return ""


# 既存コード互換用（デフォルトで同期処理を呼び出し）
def send_request(action: str, params: dict | None = None, timeout: float = 3.0) -> dict:
    return send_request_sync(action, params, timeout=timeout)
