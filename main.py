import speech_recognition as sr
import keyboard
import pyperclip
import time
import re
import threading
import tkinter as tk

# --- ГЛОБАЛЬНЫЕ НАСТРОЙКИ ---
recognizer = sr.Recognizer()
# ЗОЛОТАЯ СЕРЕДИНА: 1.4 сек
recognizer.pause_threshold = 1.4 
recognizer.energy_threshold = 300 
recognizer.dynamic_energy_threshold = True

root = None
ui_label = None
is_processing = False 

def fix_text(text):
    # Приводим к нижнему регистру для поиска
    text = text.lower()
    
    # Словарь команд
    reps = {
        "запятая": ",",
        "точка": ".",
        "вопросительный знак": "?",
        "восклицательный знак": "!",
        "новая строка": "\n",
        "перенос": "\n",
        "абзац": "\n\n"
    }
    
    # Сначала меняем команды на символы
    for word, symbol in reps.items():
        text = text.replace(" " + word, symbol)
        text = text.replace(word, symbol)
    
    # Чистим пробелы перед знаками
    text = re.sub(r'\s+([,.!?])', r'\1', text)
    
    # Ставим пробел ПОСЛЕ знаков, если его нет
    text = re.sub(r'([,.!?])(?=[^\s\n])', r'\1 ', text)
    
    # Первая буква всего текста — заглавная
    if text:
        text = text.strip()
        text = text[0].upper() + text[1:]
    
    # Заглавные буквы после . ! ?
    text = re.sub(r'([.!?]\s+)([a-zа-яё])', lambda m: m.group(1) + m.group(2).upper(), text)
    
    return text

def voice_logic():
    global is_processing
    if is_processing: return 
    is_processing = True
    
    # Ждем, пока пользователь отпустит Ctrl и Q, чтобы избежать конфликтов при вставке
    while keyboard.is_pressed('ctrl') or keyboard.is_pressed('q'):
        time.sleep(0.01)
    
    # Показываем стикер в главном потоке
    root.after(0, lambda: root.deiconify())
    
    with sr.Microphone() as source:
        try:
            print("🎤 Слушаю (Ctrl+Q)...")
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=30)
            
            # Прячем стикер
            root.after(0, lambda: root.withdraw())
            print("⏳ Распознаю...")
            
            raw_text = recognizer.recognize_google(audio, language="ru-RU")
            
            # Показываем, что услышал Google для отладки
            print(f"--- [DEBUG] Текст от Google: {raw_text} ---")
            
            processed_text = fix_text(raw_text)
            print(f"✅ Итоговый текст: {processed_text}")
            
            # Копируем и вставляем
            pyperclip.copy(processed_text)
            time.sleep(0.1) 
            keyboard.send('ctrl+v')
            
        except Exception as e:
            print(f"❌ Ошибка: {e}")
            root.after(0, lambda: root.withdraw())
        finally:
            is_processing = False

def trigger_voice():
    if not is_processing:
        threading.Thread(target=voice_logic, daemon=True).start()

# --- ИНТЕРФЕЙС (Стикер) ---
root = tk.Tk()
root.overrideredirect(True)
root.attributes("-topmost", True, "-alpha", 0.9)
sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
root.geometry(f"250x60+{sw-270}+{sh-120}")
f = tk.Frame(root, bg="#1a1a1a", highlightbackground="#0078d7", highlightthickness=2)
f.pack(fill="both", expand=True)
ui_label = tk.Label(f, text="🎤 СЛУШАЮ", fg="white", bg="#1a1a1a", font=("Segoe UI", 12, "bold"))
ui_label.pack(pady=15)
root.withdraw()

# МЕНЯЕМ ГОРЯЧУЮ КЛАВИШУ НА CTRL + Q
keyboard.add_hotkey('ctrl+q', trigger_voice)

print("🚀 Gem-бот V7.0 (Silent/Ctrl+Q) запущен.")
with sr.Microphone() as source:
    recognizer.adjust_for_ambient_noise(source, duration=1)
print("✅ Готов к работе! Нажимай Ctrl+Q и диктуй.")

try: 
    root.mainloop()
except KeyboardInterrupt: 
    root.destroy()