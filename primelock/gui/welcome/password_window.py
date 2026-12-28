import customtkinter as ctk
from primelock.constants import FONTS, COLORS, SIZES
from typing import Callable

class PasswordWindow(ctk.CTkToplevel):
    def __init__(self, master, on_save: Callable) -> None:
        super().__init__(master, fg_color=COLORS.background)
        self.on_save = on_save
        self.resizable(width=False, height=False)
        self.geometry("500x250")
        self.title("Enter password to your vault")

        self.transient(master)  # keep it associated with the main window
        self.grab_set()  # block interaction with other app windows

        self.grid_columnconfigure(0, weight=1)

        self.label = ctk.CTkLabel(
            self, 
            text="Password:",
            font=ctk.CTkFont(
                family=FONTS.family,
                size=SIZES.heading
            ),
            text_color=COLORS.text,
            fg_color="transparent",
            corner_radius=10,
            anchor="center",
            width=320,
            height=100
            )
        self.label.grid(row=0, column=0, pady=5, padx=3)

        self.password_entry = ctk.CTkEntry(
            self, 
            font=ctk.CTkFont(
                size=SIZES.section,
                family=FONTS.family
            ),
            fg_color=COLORS.surface,
            border_color=COLORS.border,
            border_width=3,
            corner_radius=14,
            text_color=COLORS.text,
            show="•"
            )
        self.password_entry.grid(row=1, column=0, padx=40, pady=(0, 10), sticky="ew")

        self.open_button = ctk.CTkButton(
            self,
            text="Open",
            font=ctk.CTkFont(
                size=SIZES.section,
                family=FONTS.family
            ),
            corner_radius=15,
            fg_color=COLORS.primary,
            hover_color=COLORS.primary_hover,
            text_color=COLORS.text,
            cursor="hand2",
            command=self.save
            )
        self.open_button.grid(row=2, column=0, padx=40, pady=10, sticky="ew")

        self.password_entry.bind("<Return>", self.save)

        self.after(100, self.bring_to_front)

    def bring_to_front(self) -> None:
        self.lift()
        self.password_entry.focus()

    def save(self, *args) -> None:
        if entry_text := self.password_entry.get():
            self.on_save(entry_text)
            self.destroy()
        else:
            self.password_entry.configure(border_color=COLORS.error)
