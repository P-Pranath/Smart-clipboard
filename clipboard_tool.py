"""Windows selection helper. Register only explicit hotkeys."""
import ctypes
from ctypes import wintypes
import os
import threading
import time

import pyperclip
from pynput.keyboard import Controller, Key

from llm import api_key, ask

user = ctypes.WinDLL("user32", use_last_error=True)
user.GetForegroundWindow.restype = user.GetClipboardOwner.restype = wintypes.HWND
user.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
sequence = user.GetClipboardSequenceNumber
busy = threading.Lock()
actions = {
    8: "Summarize concisely in the original language.",
    9: "Translate into " + os.getenv("TRANSLATE_TO", "English") + ".",
    10: "Correct grammar and spelling. Preserve meaning, language, tone and layout.",
}


def pid(hwnd):
    value = wintypes.DWORD()
    if hwnd:
        user.GetWindowThreadProcessId(hwnd, ctypes.byref(value))
    return value.value


def capture(hwnd, number):
    # Wait for shortcut release before simulating Copy.
    for _ in range(100):
        if not any(user.GetAsyncKeyState(k) & 0x8000 for k in (16, 17, 18, 91, 92, 111 + number)):
            break
        time.sleep(.02)
    else:
        raise RuntimeError("Release the shortcut sooner.")
    keyboard = Controller()
    source = pid(hwnd)
    if not source or user.GetForegroundWindow() != hwnd:
        raise RuntimeError("Window changed. Try again.")
    before = sequence()
    # Ctrl+Insert avoids sending a Ctrl+C interrupt to a terminal.
    with keyboard.pressed(Key.ctrl):
        keyboard.tap(Key.insert)
    for _ in range(50):
        time.sleep(.02)
        if sequence() != before:
            time.sleep(.05)
            version = sequence()
            if pid(user.GetClipboardOwner()) != source or user.GetForegroundWindow() != hwnd:
                break
            text = pyperclip.paste()
            if sequence() != version or not text.strip():
                break
            if len(text) > 12000:
                raise RuntimeError("Select at most 12,000 characters.")
            return text, version
    raise RuntimeError("Could not verify a new copy from this app. Nothing sent.")


def transform(hwnd, number, key):
    try:
        text, version = capture(hwnd, number)
        result = ask(key, actions[number] + " Return only the resulting text.", text)
        if sequence() != version:
            print("Clipboard changed. Result discarded.")
            return
        pyperclip.copy(result)
        print("Ready to paste.", flush=True)
        user.MessageBeep(0)
    except Exception as exc:
        print(str(exc) if isinstance(exc, RuntimeError) else type(exc).__name__, flush=True)
        user.MessageBeep(48)
    finally:
        busy.release()


def run(key):
    registered = []
    try:
        for number in (*actions, 11):
            # MOD_NOREPEAT | MOD_CONTROL | MOD_SHIFT
            if not user.RegisterHotKey(None, number, 0x4006, 111 + number):
                raise RuntimeError(f"Ctrl+Shift+F{number} unavailable. No shortcuts kept.")
            registered.append(number)
        print("Ctrl+Shift with F8 summary, F9 translation, F10 grammar, F11 quit.", flush=True)
        msg = wintypes.MSG()
        while user.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
            if msg.message != 0x0312:
                continue
            if msg.wParam == 11:
                return
            if msg.wParam in actions and busy.acquire(False):
                threading.Thread(target=transform, daemon=True,
                                 args=(user.GetForegroundWindow(), msg.wParam, key)).start()
    finally:
        for number in registered:
            user.UnregisterHotKey(None, number)


if __name__ == "__main__":
    try:
        run(api_key())
    except (RuntimeError, EOFError) as exc:
        raise SystemExit(str(exc))
