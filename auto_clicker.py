import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
import pyautogui
import json
import os

class AdvancedAutoClicker:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced Auto Clicker & Macro Tool")
        self.root.geometry("600x700")
        
        self.running = False
        self.thread = None
        self.macros = []
        self.current_macro_index = 0
        
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.1
        
        self.setup_ui()
        self.load_presets()
        
    def setup_ui(self):
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.simple_tab = ttk.Frame(notebook)
        self.macro_tab = ttk.Frame(notebook)
        self.settings_tab = ttk.Frame(notebook)
        
        notebook.add(self.simple_tab, text="Simple Clicker")
        notebook.add(self.macro_tab, text="Macro Builder")
        notebook.add(self.settings_tab, text="Settings")
        
        self.setup_simple_tab()
        self.setup_macro_tab()
        self.setup_settings_tab()
        
        control_frame = ttk.Frame(self.root)
        control_frame.pack(fill="x", padx=10, pady=5)
        
        self.start_button = ttk.Button(control_frame, text="▶ Start (F6)", command=self.toggle_clicking, width=20)
        self.start_button.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(control_frame, text="Exit", command=self.root.quit, width=20).pack(side=tk.LEFT, padx=5)
        
        self.status_label = ttk.Label(control_frame, text="⭕ Stopped", font=("Arial", 10, "bold"))
        self.status_label.pack(side=tk.RIGHT, padx=10)
        
        self.root.bind('<F6>', lambda e: self.toggle_clicking())
        
    def setup_simple_tab(self):
        main_frame = ttk.Frame(self.simple_tab, padding="20")
        main_frame.pack(fill="both", expand=True)
        
        ttk.Label(main_frame, text="Action Type:", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky=tk.W, pady=5)
        
        self.action_type = tk.StringVar(value="left_click")
        action_frame = ttk.Frame(main_frame)
        action_frame.grid(row=1, column=0, columnspan=2, pady=5, sticky=tk.W)
        
        actions = [
            ("Left Click", "left_click"),
            ("Right Click", "right_click"),
            ("Double Click", "double_click"),
            ("Middle Click", "middle_click"),
            ("Key Press", "key_press"),
            ("Type Text", "type_text")
        ]
        
        for i, (text, value) in enumerate(actions):
            ttk.Radiobutton(action_frame, text=text, variable=self.action_type, 
                          value=value, command=self.update_action_options).grid(row=i//3, column=i%3, padx=5, pady=2, sticky=tk.W)
        
        ttk.Separator(main_frame, orient='horizontal').grid(row=2, column=0, columnspan=2, sticky='ew', pady=10)
        
        ttk.Label(main_frame, text="Action Options:", font=("Arial", 10, "bold")).grid(row=3, column=0, sticky=tk.W, pady=5)
        
        self.options_frame = ttk.Frame(main_frame)
        self.options_frame.grid(row=4, column=0, columnspan=2, pady=5, sticky='ew')
        
        ttk.Label(main_frame, text="Click Position:", font=("Arial", 10, "bold")).grid(row=5, column=0, sticky=tk.W, pady=10)
        
        position_frame = ttk.Frame(main_frame)
        position_frame.grid(row=6, column=0, columnspan=2, pady=5)
        
        self.position_mode = tk.StringVar(value="current")
        ttk.Radiobutton(position_frame, text="Current Position", variable=self.position_mode, 
                       value="current").pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(position_frame, text="Fixed Position", variable=self.position_mode, 
                       value="fixed", command=self.toggle_position_inputs).pack(side=tk.LEFT, padx=5)
        
        self.position_inputs_frame = ttk.Frame(main_frame)
        self.position_inputs_frame.grid(row=7, column=0, columnspan=2, pady=5)
        
        ttk.Label(self.position_inputs_frame, text="X:").pack(side=tk.LEFT, padx=5)
        self.x_var = tk.StringVar(value="0")
        self.x_entry = ttk.Entry(self.position_inputs_frame, textvariable=self.x_var, width=10)
        self.x_entry.pack(side=tk.LEFT, padx=5)
        
        ttk.Label(self.position_inputs_frame, text="Y:").pack(side=tk.LEFT, padx=5)
        self.y_var = tk.StringVar(value="0")
        self.y_entry = ttk.Entry(self.position_inputs_frame, textvariable=self.y_var, width=10)
        self.y_entry.pack(side=tk.LEFT, padx=5)
        
        self.get_pos_button = ttk.Button(self.position_inputs_frame, text="Get Current (F7)", 
                                        command=self.get_mouse_position)
        self.get_pos_button.pack(side=tk.LEFT, padx=10)
        
        self.root.bind('<F7>', lambda e: self.get_mouse_position())
        
        self.position_inputs_frame.pack_forget()
        
        ttk.Separator(main_frame, orient='horizontal').grid(row=8, column=0, columnspan=2, sticky='ew', pady=10)
        
        ttk.Label(main_frame, text="Timing:", font=("Arial", 10, "bold")).grid(row=9, column=0, sticky=tk.W, pady=5)
        
        timing_frame = ttk.Frame(main_frame)
        timing_frame.grid(row=10, column=0, columnspan=2, pady=5)
        
        ttk.Label(timing_frame, text="Interval (seconds):").pack(side=tk.LEFT, padx=5)
        self.interval_var = tk.StringVar(value="1.0")
        ttk.Spinbox(timing_frame, from_=0.1, to=300, increment=0.1, 
                   textvariable=self.interval_var, width=10).pack(side=tk.LEFT, padx=5)
        
        ttk.Label(timing_frame, text="Start Delay:").pack(side=tk.LEFT, padx=20)
        self.delay_var = tk.StringVar(value="3")
        ttk.Spinbox(timing_frame, from_=0, to=10, textvariable=self.delay_var, width=10).pack(side=tk.LEFT, padx=5)
        
        repeat_frame = ttk.Frame(main_frame)
        repeat_frame.grid(row=11, column=0, columnspan=2, pady=5)
        
        self.repeat_mode = tk.StringVar(value="infinite")
        ttk.Radiobutton(repeat_frame, text="Repeat Forever", variable=self.repeat_mode, 
                       value="infinite").pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(repeat_frame, text="Repeat", variable=self.repeat_mode, 
                       value="count").pack(side=tk.LEFT, padx=5)
        self.repeat_count_var = tk.StringVar(value="10")
        ttk.Spinbox(repeat_frame, from_=1, to=10000, textvariable=self.repeat_count_var, 
                   width=10).pack(side=tk.LEFT, padx=5)
        ttk.Label(repeat_frame, text="times").pack(side=tk.LEFT)
        
        self.update_action_options()
        
    def setup_macro_tab(self):
        main_frame = ttk.Frame(self.macro_tab, padding="10")
        main_frame.pack(fill="both", expand=True)
        
        ttk.Label(main_frame, text="Macro Actions:", font=("Arial", 10, "bold")).pack(anchor=tk.W, pady=5)
        
        list_frame = ttk.Frame(main_frame)
        list_frame.pack(fill="both", expand=True, pady=5)
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.macro_listbox = tk.Listbox(list_frame, yscrollcommand=scrollbar.set, height=10)
        self.macro_listbox.pack(side=tk.LEFT, fill="both", expand=True)
        scrollbar.config(command=self.macro_listbox.yview)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill="x", pady=10)
        
        ttk.Button(button_frame, text="Add Click", command=lambda: self.add_macro_action("click")).pack(side=tk.LEFT, padx=2)
        ttk.Button(button_frame, text="Add Key", command=lambda: self.add_macro_action("key")).pack(side=tk.LEFT, padx=2)
        ttk.Button(button_frame, text="Add Wait", command=lambda: self.add_macro_action("wait")).pack(side=tk.LEFT, padx=2)
        ttk.Button(button_frame, text="Add Text", command=lambda: self.add_macro_action("text")).pack(side=tk.LEFT, padx=2)
        ttk.Button(button_frame, text="Record (F8)", command=self.toggle_recording).pack(side=tk.LEFT, padx=10)
        
        self.root.bind('<F8>', lambda e: self.toggle_recording())
        
        edit_frame = ttk.Frame(main_frame)
        edit_frame.pack(fill="x", pady=5)
        
        ttk.Button(edit_frame, text="Move Up", command=self.move_macro_up).pack(side=tk.LEFT, padx=2)
        ttk.Button(edit_frame, text="Move Down", command=self.move_macro_down).pack(side=tk.LEFT, padx=2)
        ttk.Button(edit_frame, text="Delete", command=self.delete_macro_action).pack(side=tk.LEFT, padx=2)
        ttk.Button(edit_frame, text="Clear All", command=self.clear_macros).pack(side=tk.LEFT, padx=2)
        
        file_frame = ttk.Frame(main_frame)
        file_frame.pack(fill="x", pady=10)
        
        ttk.Button(file_frame, text="Save Macro", command=self.save_macro).pack(side=tk.LEFT, padx=5)
        ttk.Button(file_frame, text="Load Macro", command=self.load_macro).pack(side=tk.LEFT, padx=5)
        
        self.recording = False
        self.recording_label = ttk.Label(main_frame, text="", foreground="red")
        self.recording_label.pack(pady=5)
        
        options_frame = ttk.LabelFrame(main_frame, text="Macro Options", padding="10")
        options_frame.pack(fill="x", pady=10)
        
        self.macro_loop = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="Loop Macro", variable=self.macro_loop).pack(anchor=tk.W)
        
        speed_frame = ttk.Frame(options_frame)
        speed_frame.pack(anchor=tk.W, pady=5)
        ttk.Label(speed_frame, text="Playback Speed:").pack(side=tk.LEFT, padx=5)
        self.macro_speed = tk.StringVar(value="1.0")
        ttk.Spinbox(speed_frame, from_=0.1, to=10, increment=0.1, 
                   textvariable=self.macro_speed, width=10).pack(side=tk.LEFT, padx=5)
        ttk.Label(speed_frame, text="x").pack(side=tk.LEFT)
        
    def setup_settings_tab(self):
        main_frame = ttk.Frame(self.settings_tab, padding="20")
        main_frame.pack(fill="both", expand=True)
        
        ttk.Label(main_frame, text="Hotkeys:", font=("Arial", 10, "bold")).pack(anchor=tk.W, pady=10)
        
        hotkey_frame = ttk.Frame(main_frame)
        hotkey_frame.pack(fill="x", pady=5)
        
        hotkeys = [
            ("Start/Stop:", "F6"),
            ("Get Mouse Position:", "F7"),
            ("Record Macro:", "F8"),
            ("Emergency Stop:", "Move mouse to corner")
        ]
        
        for label, key in hotkeys:
            row = ttk.Frame(hotkey_frame)
            row.pack(fill="x", pady=2)
            ttk.Label(row, text=label, width=20).pack(side=tk.LEFT)
            ttk.Label(row, text=key, font=("Courier", 10)).pack(side=tk.LEFT)
        
        ttk.Separator(main_frame, orient='horizontal').pack(fill="x", pady=20)
        
        ttk.Label(main_frame, text="Safety:", font=("Arial", 10, "bold")).pack(anchor=tk.W, pady=10)
        
        self.failsafe = tk.BooleanVar(value=True)
        ttk.Checkbutton(main_frame, text="Enable Failsafe (move mouse to corner to stop)", 
                       variable=self.failsafe, command=self.update_failsafe).pack(anchor=tk.W, pady=5)
        
        ttk.Separator(main_frame, orient='horizontal').pack(fill="x", pady=20)
        
        ttk.Label(main_frame, text="Presets:", font=("Arial", 10, "bold")).pack(anchor=tk.W, pady=10)
        
        preset_frame = ttk.Frame(main_frame)
        preset_frame.pack(fill="x", pady=5)
        
        self.preset_var = tk.StringVar()
        self.preset_combo = ttk.Combobox(preset_frame, textvariable=self.preset_var, width=30)
        self.preset_combo.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(preset_frame, text="Load", command=self.load_preset).pack(side=tk.LEFT, padx=5)
        ttk.Button(preset_frame, text="Save", command=self.save_preset).pack(side=tk.LEFT, padx=5)
        
    def update_action_options(self):
        for widget in self.options_frame.winfo_children():
            widget.destroy()
            
        action = self.action_type.get()
        
        if action == "key_press":
            ttk.Label(self.options_frame, text="Key:").pack(side=tk.LEFT, padx=5)
            self.key_var = tk.StringVar(value="enter")
            key_combo = ttk.Combobox(self.options_frame, textvariable=self.key_var, width=15)
            key_combo['values'] = ('enter', 'space', 'tab', 'escape', 'backspace', 'delete',
                                  'up', 'down', 'left', 'right', 'home', 'end', 'pageup', 'pagedown',
                                  'a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l', 'm',
                                  'n', 'o', 'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z',
                                  '0', '1', '2', '3', '4', '5', '6', '7', '8', '9',
                                  'f1', 'f2', 'f3', 'f4', 'f5', 'f6', 'f7', 'f8', 'f9', 'f10', 'f11', 'f12')
            key_combo.pack(side=tk.LEFT, padx=5)
            
            self.hold_key = tk.BooleanVar(value=False)
            ttk.Checkbutton(self.options_frame, text="Hold Key", variable=self.hold_key).pack(side=tk.LEFT, padx=10)
            
        elif action == "type_text":
            ttk.Label(self.options_frame, text="Text:").pack(side=tk.LEFT, padx=5)
            self.text_var = tk.StringVar(value="Hello World")
            ttk.Entry(self.options_frame, textvariable=self.text_var, width=30).pack(side=tk.LEFT, padx=5)
            
            ttk.Label(self.options_frame, text="Typing Speed:").pack(side=tk.LEFT, padx=10)
            self.type_speed = tk.StringVar(value="0.05")
            ttk.Spinbox(self.options_frame, from_=0, to=1, increment=0.01, 
                       textvariable=self.type_speed, width=10).pack(side=tk.LEFT, padx=5)
            
    def toggle_position_inputs(self):
        if self.position_mode.get() == "fixed":
            self.position_inputs_frame.grid()
        else:
            self.position_inputs_frame.grid_remove()
            
    def get_mouse_position(self):
        x, y = pyautogui.position()
        self.x_var.set(str(x))
        self.y_var.set(str(y))
        messagebox.showinfo("Mouse Position", f"Current position: ({x}, {y})")
        
    def toggle_clicking(self):
        if not self.running:
            self.start_clicking()
        else:
            self.stop_clicking()
            
    def start_clicking(self):
        self.running = True
        self.start_button.configure(text="⏸ Stop (F6)")
        self.status_label.configure(text="🟢 Running", foreground="green")
        
        if self.macros:
            self.thread = threading.Thread(target=self.run_macro)
        else:
            self.thread = threading.Thread(target=self.run_simple)
        
        self.thread.daemon = True
        self.thread.start()
        
    def stop_clicking(self):
        self.running = False
        self.start_button.configure(text="▶ Start (F6)")
        self.status_label.configure(text="⭕ Stopped", foreground="red")
        
    def run_simple(self):
        try:
            delay = float(self.delay_var.get())
            if delay > 0:
                time.sleep(delay)
                
            interval = float(self.interval_var.get())
            action = self.action_type.get()
            
            if self.repeat_mode.get() == "count":
                repeat_count = int(self.repeat_count_var.get())
            else:
                repeat_count = -1
                
            count = 0
            while self.running and (repeat_count == -1 or count < repeat_count):
                if self.position_mode.get() == "fixed":
                    x = int(self.x_var.get())
                    y = int(self.y_var.get())
                    pyautogui.moveTo(x, y, duration=0.1)
                    
                if action == "left_click":
                    pyautogui.click()
                elif action == "right_click":
                    pyautogui.rightClick()
                elif action == "double_click":
                    pyautogui.doubleClick()
                elif action == "middle_click":
                    pyautogui.middleClick()
                elif action == "key_press":
                    key = self.key_var.get()
                    if self.hold_key.get():
                        pyautogui.keyDown(key)
                        time.sleep(0.5)
                        pyautogui.keyUp(key)
                    else:
                        pyautogui.press(key)
                elif action == "type_text":
                    text = self.text_var.get()
                    speed = float(self.type_speed.get())
                    pyautogui.write(text, interval=speed)
                    
                count += 1
                time.sleep(interval)
                
        except Exception as e:
            messagebox.showerror("Error", str(e))
            self.stop_clicking()
            
    def run_macro(self):
        try:
            speed = float(self.macro_speed.get())
            
            while self.running:
                for action in self.macros:
                    if not self.running:
                        break
                        
                    action_type = action['type']
                    
                    if action_type == 'click':
                        x, y = action['x'], action['y']
                        button = action.get('button', 'left')
                        pyautogui.moveTo(x, y, duration=0.1)
                        
                        if button == 'left':
                            pyautogui.click()
                        elif button == 'right':
                            pyautogui.rightClick()
                        elif button == 'middle':
                            pyautogui.middleClick()
                            
                    elif action_type == 'key':
                        pyautogui.press(action['key'])
                        
                    elif action_type == 'text':
                        pyautogui.write(action['text'], interval=0.05)
                        
                    elif action_type == 'wait':
                        time.sleep(action['duration'] / speed)
                        continue
                        
                    time.sleep(0.1 / speed)
                    
                if not self.macro_loop.get():
                    break
                    
        except Exception as e:
            messagebox.showerror("Error", str(e))
            self.stop_clicking()
            
    def add_macro_action(self, action_type):
        if action_type == "click":
            x, y = pyautogui.position()
            action = {'type': 'click', 'x': x, 'y': y, 'button': 'left'}
            self.macros.append(action)
            self.macro_listbox.insert(tk.END, f"Click at ({x}, {y})")
            
        elif action_type == "key":
            dialog = tk.Toplevel(self.root)
            dialog.title("Add Key Press")
            dialog.geometry("300x100")
            
            ttk.Label(dialog, text="Key:").pack(pady=5)
            key_var = tk.StringVar(value="enter")
            key_combo = ttk.Combobox(dialog, textvariable=key_var, width=20)
            key_combo['values'] = ('enter', 'space', 'tab', 'escape', 'a', 'b', 'c', 'd')
            key_combo.pack(pady=5)
            
            def add():
                action = {'type': 'key', 'key': key_var.get()}
                self.macros.append(action)
                self.macro_listbox.insert(tk.END, f"Press key: {key_var.get()}")
                dialog.destroy()
                
            ttk.Button(dialog, text="Add", command=add).pack(pady=10)
            
        elif action_type == "wait":
            dialog = tk.Toplevel(self.root)
            dialog.title("Add Wait")
            dialog.geometry("300x100")
            
            ttk.Label(dialog, text="Duration (seconds):").pack(pady=5)
            duration_var = tk.StringVar(value="1.0")
            ttk.Spinbox(dialog, from_=0.1, to=60, increment=0.1, 
                       textvariable=duration_var, width=20).pack(pady=5)
            
            def add():
                action = {'type': 'wait', 'duration': float(duration_var.get())}
                self.macros.append(action)
                self.macro_listbox.insert(tk.END, f"Wait {duration_var.get()} seconds")
                dialog.destroy()
                
            ttk.Button(dialog, text="Add", command=add).pack(pady=10)
            
        elif action_type == "text":
            dialog = tk.Toplevel(self.root)
            dialog.title("Add Text")
            dialog.geometry("400x100")
            
            ttk.Label(dialog, text="Text to type:").pack(pady=5)
            text_var = tk.StringVar()
            ttk.Entry(dialog, textvariable=text_var, width=40).pack(pady=5)
            
            def add():
                action = {'type': 'text', 'text': text_var.get()}
                self.macros.append(action)
                self.macro_listbox.insert(tk.END, f"Type: {text_var.get()[:30]}...")
                dialog.destroy()
                
            ttk.Button(dialog, text="Add", command=add).pack(pady=10)
            
    def move_macro_up(self):
        selection = self.macro_listbox.curselection()
        if selection and selection[0] > 0:
            index = selection[0]
            self.macros[index], self.macros[index-1] = self.macros[index-1], self.macros[index]
            
            item = self.macro_listbox.get(index)
            self.macro_listbox.delete(index)
            self.macro_listbox.insert(index-1, item)
            self.macro_listbox.selection_set(index-1)
            
    def move_macro_down(self):
        selection = self.macro_listbox.curselection()
        if selection and selection[0] < len(self.macros) - 1:
            index = selection[0]
            self.macros[index], self.macros[index+1] = self.macros[index+1], self.macros[index]
            
            item = self.macro_listbox.get(index)
            self.macro_listbox.delete(index)
            self.macro_listbox.insert(index+1, item)
            self.macro_listbox.selection_set(index+1)
            
    def delete_macro_action(self):
        selection = self.macro_listbox.curselection()
        if selection:
            index = selection[0]
            del self.macros[index]
            self.macro_listbox.delete(index)
            
    def clear_macros(self):
        self.macros = []
        self.macro_listbox.delete(0, tk.END)
        
    def save_macro(self):
        filename = tk.filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if filename:
            with open(filename, 'w') as f:
                json.dump(self.macros, f, indent=2)
            messagebox.showinfo("Success", "Macro saved successfully!")
            
    def load_macro(self):
        filename = tk.filedialog.askopenfilename(
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if filename:
            with open(filename, 'r') as f:
                self.macros = json.load(f)
            self.update_macro_display()
            messagebox.showinfo("Success", "Macro loaded successfully!")
            
    def update_macro_display(self):
        self.macro_listbox.delete(0, tk.END)
        for action in self.macros:
            if action['type'] == 'click':
                self.macro_listbox.insert(tk.END, f"Click at ({action['x']}, {action['y']})")
            elif action['type'] == 'key':
                self.macro_listbox.insert(tk.END, f"Press key: {action['key']}")
            elif action['type'] == 'wait':
                self.macro_listbox.insert(tk.END, f"Wait {action['duration']} seconds")
            elif action['type'] == 'text':
                text = action['text'][:30] + "..." if len(action['text']) > 30 else action['text']
                self.macro_listbox.insert(tk.END, f"Type: {text}")
                
    def toggle_recording(self):
        self.recording = not self.recording
        if self.recording:
            self.recording_label.configure(text="🔴 Recording... Press F8 to stop")
            messagebox.showinfo("Recording", "Recording started. Perform actions and press F8 to stop.")
        else:
            self.recording_label.configure(text="")
            messagebox.showinfo("Recording", "Recording stopped.")
            
    def update_failsafe(self):
        pyautogui.FAILSAFE = self.failsafe.get()
        
    def save_preset(self):
        name = tk.simpledialog.askstring("Save Preset", "Enter preset name:")
        if name:
            preset = {
                'action_type': self.action_type.get(),
                'interval': self.interval_var.get(),
                'delay': self.delay_var.get(),
                'position_mode': self.position_mode.get(),
                'x': self.x_var.get(),
                'y': self.y_var.get(),
                'repeat_mode': self.repeat_mode.get(),
                'repeat_count': self.repeat_count_var.get()
            }
            
            presets_file = "presets.json"
            presets = {}
            if os.path.exists(presets_file):
                with open(presets_file, 'r') as f:
                    presets = json.load(f)
                    
            presets[name] = preset
            
            with open(presets_file, 'w') as f:
                json.dump(presets, f, indent=2)
                
            self.load_presets()
            messagebox.showinfo("Success", f"Preset '{name}' saved!")
            
    def load_preset(self):
        name = self.preset_var.get()
        if not name:
            return
            
        presets_file = "presets.json"
        if os.path.exists(presets_file):
            with open(presets_file, 'r') as f:
                presets = json.load(f)
                
            if name in presets:
                preset = presets[name]
                self.action_type.set(preset['action_type'])
                self.interval_var.set(preset['interval'])
                self.delay_var.set(preset['delay'])
                self.position_mode.set(preset['position_mode'])
                self.x_var.set(preset['x'])
                self.y_var.set(preset['y'])
                self.repeat_mode.set(preset['repeat_mode'])
                self.repeat_count_var.set(preset['repeat_count'])
                
                self.update_action_options()
                self.toggle_position_inputs()
                messagebox.showinfo("Success", f"Preset '{name}' loaded!")
                
    def load_presets(self):
        presets_file = "presets.json"
        if os.path.exists(presets_file):
            with open(presets_file, 'r') as f:
                presets = json.load(f)
            self.preset_combo['values'] = list(presets.keys())

if __name__ == "__main__":
    root = tk.Tk()
    app = AdvancedAutoClicker(root)
    root.mainloop()