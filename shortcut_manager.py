# -*- coding: utf-8 -*-
import tkinter as tk
from tkinter import messagebox, simpledialog, filedialog
import keyboard
import json
import subprocess
import sys

class ShortcutManagerApp:
    """
    Główna klasa aplikacji Menedżera Skrótów Klawiaturowych.
    Zarządza GUI, logiką skrótów oraz ich zapisem/odczytem.
    """
    def __init__(self, root):
        self.root = root
        self.root.title("Menedżer Skrótów Klawiaturowych")
        self.root.geometry("600x400")

        self.shortcuts = {}
        self.config_file = "shortcuts.json"

        self.create_widgets()
        self.load_shortcuts()

    def create_widgets(self):
        """Tworzy i rozmieszcza wszystkie widżety w głównym oknie."""
        list_frame = tk.Frame(self.root)
        list_frame.pack(pady=10, padx=10, fill="both", expand=True)

        self.shortcut_listbox = tk.Listbox(list_frame, selectmode=tk.SINGLE, height=15)
        self.shortcut_listbox.pack(side="left", fill="both", expand=True)

        scrollbar = tk.Scrollbar(list_frame, orient="vertical")
        scrollbar.config(command=self.shortcut_listbox.yview)
        scrollbar.pack(side="right", fill="y")
        self.shortcut_listbox.config(yscrollcommand=scrollbar.set)

        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=10)

        add_button = tk.Button(button_frame, text="Dodaj", command=self.add_shortcut_dialog)
        add_button.grid(row=0, column=0, padx=5)

        edit_button = tk.Button(button_frame, text="Edytuj", command=self.edit_shortcut_dialog)
        edit_button.grid(row=0, column=1, padx=5)

        remove_button = tk.Button(button_frame, text="Usuń", command=self.remove_shortcut)
        remove_button.grid(row=0, column=2, padx=5)

        save_button = tk.Button(button_frame, text="Zapisz", command=self.save_shortcuts)
        save_button.grid(row=0, column=3, padx=5)

        load_button = tk.Button(button_frame, text="Wczytaj", command=self.load_shortcuts)
        load_button.grid(row=0, column=4, padx=5)

    def add_shortcut_dialog(self):
        """Otwiera okno dialogowe do dodawania nowego skrótu."""
        dialog = ShortcutDialog(self.root, title="Dodaj Nowy Skrót")
        self.root.wait_window(dialog.top)

        if dialog.shortcut and dialog.action_type and dialog.action_param:
            self.add_shortcut(dialog.shortcut, dialog.action_type, dialog.action_param)

    def edit_shortcut_dialog(self):
        """Otwiera okno dialogowe do edycji zaznaczonego skrótu."""
        selected_index = self.shortcut_listbox.curselection()
        if not selected_index:
            messagebox.showwarning("Uwaga", "Najpierw zaznacz skrót, który chcesz edytować.")
            return

        shortcut_str = self.shortcut_listbox.get(selected_index[0])
        old_shortcut = shortcut_str.split(" -> ")[0]
        action = self.shortcuts[old_shortcut]

        dialog = ShortcutDialog(self.root, title="Edytuj Skrót", shortcut=old_shortcut, action=action)
        self.root.wait_window(dialog.top)

        if dialog.shortcut and dialog.action_type and dialog.action_param:
            # Usuń stary skrót
            self.unregister_shortcut(old_shortcut)
            del self.shortcuts[old_shortcut]
            # Dodaj nowy (zaktualizowany) skrót
            self.add_shortcut(dialog.shortcut, dialog.action_type, dialog.action_param)

    def add_shortcut(self, shortcut, action_type, action_param):
        """Dodaje nowy skrót do konfiguracji i go rejestruje."""
        if shortcut in self.shortcuts:
            messagebox.showwarning("Uwaga", f"Skrót '{shortcut}' jest już zdefiniowany.")
            return

        self.shortcuts[shortcut] = {"type": action_type, "param": action_param}
        self.update_shortcut_listbox()
        self.register_shortcut(shortcut)

    def remove_shortcut(self):
        """Usuwa zaznaczony skrót."""
        selected_index = self.shortcut_listbox.curselection()
        if not selected_index:
            messagebox.showwarning("Uwaga", "Najpierw zaznacz skrót do usunięcia.")
            return

        shortcut_str = self.shortcut_listbox.get(selected_index[0])
        shortcut = shortcut_str.split(" -> ")[0]

        if shortcut in self.shortcuts:
            self.unregister_shortcut(shortcut)
            del self.shortcuts[shortcut]
            self.update_shortcut_listbox()

    def update_shortcut_listbox(self):
        """Aktualizuje listę skrótów w GUI."""
        self.shortcut_listbox.delete(0, tk.END)
        # Sortowanie dla lepszej czytelności
        for shortcut in sorted(self.shortcuts.keys()):
            action = self.shortcuts[shortcut]
            self.shortcut_listbox.insert(tk.END, f"{shortcut} -> {action['type']}: {action['param']}")

    def register_shortcut(self, shortcut):
        """Rejestruje globalny skrót klawiaturowy."""
        action = self.shortcuts[shortcut]
        callback = self.create_callback(action)
        try:
            keyboard.add_hotkey(shortcut, callback, suppress=True)
        except Exception as e:
            messagebox.showerror("Błąd", f"Nie można zarejestrować skrótu '{shortcut}':\n{e}")

    def unregister_shortcut(self, shortcut):
        """Wyrejestrowuje globalny skrót klawiaturowy."""
        try:
            keyboard.remove_hotkey(shortcut)
        except KeyError:
            # Ignorujemy błąd, jeśli skrót nie został znaleziony (np. był niepoprawny)
            pass

    def create_callback(self, action):
        """Tworzy funkcję zwrotną (callback) dla danego skrótu."""
        action_type = action["type"]
        param = action["param"]

        if action_type == "message":
            return lambda: messagebox.showinfo("Skrót Aktywowany", param)
        elif action_type == "command":
            # Używamy Popen, aby nie blokować aplikacji
            return lambda: subprocess.Popen(param, shell=True)
        return lambda: None

    def save_shortcuts(self):
        """Zapisuje aktualną konfigurację skrótów do pliku JSON."""
        try:
            with open(self.config_file, "w", encoding='utf-8') as f:
                json.dump(self.shortcuts, f, indent=4, ensure_ascii=False)
            messagebox.showinfo("Sukces", "Konfiguracja została pomyślnie zapisana.")
        except Exception as e:
            messagebox.showerror("Błąd", f"Nie udało się zapisać konfiguracji:\n{e}")

    def load_shortcuts(self):
        """Wczytuje konfigurację skrótów z pliku JSON."""
        try:
            with open(self.config_file, "r", encoding='utf-8') as f:
                self.shortcuts = json.load(f)

            keyboard.unhook_all_hotkeys()

            for shortcut in self.shortcuts:
                self.register_shortcut(shortcut)

            self.update_shortcut_listbox()
        except FileNotFoundError:
            # To normalne przy pierwszym uruchomieniu
            self.shortcuts = {}
        except Exception as e:
            messagebox.showerror("Błąd", f"Nie udało się wczytać konfiguracji:\n{e}")

    def on_closing(self):
        """Obsługuje zamknięcie aplikacji."""
        keyboard.unhook_all_hotkeys()
        self.root.destroy()

class ShortcutDialog:
    """
    Okno dialogowe do dodawania i edycji skrótów.
    """
    def __init__(self, parent, title, shortcut=None, action=None):
        self.top = tk.Toplevel(parent)
        self.top.title(title)
        self.top.geometry("400x250")
        self.top.transient(parent)
        self.top.grab_set()

        self.shortcut = shortcut or ""
        self.pressed_keys = set(self.shortcut.split(" + ")) if self.shortcut else set()

        # Etykieta i pole do wprowadzania skrótu
        tk.Label(self.top, text="Naciśnij i przytrzymaj kombinację klawiszy:").pack(pady=5)
        self.shortcut_entry = tk.Entry(self.top, width=50)
        self.shortcut_entry.pack(pady=5)
        self.shortcut_entry.bind("<FocusIn>", self.on_focus_in)
        self.shortcut_entry.insert(0, self.shortcut)

        # Wybór akcji
        tk.Label(self.top, text="Wybierz akcję:").pack(pady=5)
        self.action_type_var = tk.StringVar(value=action['type'] if action else "message")

        tk.Radiobutton(self.top, text="Wyświetl komunikat", variable=self.action_type_var, value="message", command=self.update_param_entry).pack(anchor="w", padx=20)
        tk.Radiobutton(self.top, text="Uruchom polecenie", variable=self.action_type_var, value="command", command=self.update_param_entry).pack(anchor="w", padx=20)

        # Pole na parametr akcji
        self.param_label = tk.Label(self.top, text="")
        self.param_label.pack(pady=5)
        self.param_entry = tk.Entry(self.top, width=50)
        self.param_entry.insert(0, action['param'] if action else "")
        self.param_entry.pack(pady=5)
        self.update_param_entry()

        # Przyciski
        button_frame = tk.Frame(self.top)
        button_frame.pack(pady=20)

        ok_button = tk.Button(button_frame, text="OK", command=self.ok)
        ok_button.grid(row=0, column=0, padx=10)

        cancel_button = tk.Button(button_frame, text="Anuluj", command=self.top.destroy)
        cancel_button.grid(row=0, column=1, padx=10)

    def on_focus_in(self, event):
        """Rozpoczyna nagrywanie po kliknięciu w pole."""
        self.pressed_keys.clear()
        self.shortcut_entry.delete(0, tk.END)
        self.shortcut_entry.insert(0, "Nagrywanie...")
        # Używamy hook, aby przechwycić klawisze globalnie
        keyboard.on_press(self.on_key_event, suppress=True)
        keyboard.on_release(self.on_key_event, suppress=True)

    def on_key_event(self, event):
        """Przechwytuje wciśnięte klawisze."""
        if event.event_type == 'down':
            # Normalizujemy nazwy klawiszy
            key_name = event.name.lower()
            self.pressed_keys.add(key_name)

        # Aktualizujemy wpis, dopóki klawisze są wciśnięte
        if self.pressed_keys:
            shortcut_str = " + ".join(sorted(list(self.pressed_keys)))
            self.shortcut_entry.delete(0, tk.END)
            self.shortcut_entry.insert(0, shortcut_str)
            self.shortcut = shortcut_str

        # Gdy ostatni klawisz jest zwolniony, kończymy nagrywanie
        if not any(keyboard.is_pressed(k) for k in self.pressed_keys):
            keyboard.unhook_all()

    def update_param_entry(self):
        if self.action_type_var.get() == "message":
            self.param_label.config(text="Treść komunikatu:")
        else:
            self.param_label.config(text="Polecenie do wykonania:")

    def ok(self):
        """Zatwierdza wprowadzone dane."""
        keyboard.unhook_all()
        self.action_type = self.action_type_var.get()
        self.action_param = self.param_entry.get()

        if not self.shortcut or not self.action_param:
            messagebox.showwarning("Brak danych", "Musisz zdefiniować skrót i parametr akcji.", parent=self.top)
            return

        self.top.destroy()

def main():
    """Główna funkcja uruchamiająca aplikację."""
    try:
        root = tk.Tk()
        app = ShortcutManagerApp(root)
        root.protocol("WM_DELETE_WINDOW", app.on_closing)
        root.mainloop()
    except Exception as e:
        # Zapisujemy ewentualne błędy do pliku, co ułatwi debugowanie w wersji .exe
        with open("error.log", "w") as f:
            f.write(f"Wystąpił krytyczny błąd:\n{str(e)}")

if __name__ == "__main__":
    main()
