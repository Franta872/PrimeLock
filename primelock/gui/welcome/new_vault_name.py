import customtkinter as ctk
from primelock.constants import FONTS, COLORS, SIZES

class VaultNameWindow(ctk.CTkToplevel):
    def __init__(self, master, on_save) -> None:
        super().__init__(master, fg_color=COLORS.background)
        self.on_save = on_save
        self.resizable(width=False, height=False)
        self.geometry("500x250")
        self.title("Choose name for your vault")
        self.transient(master)

        self.grid_columnconfigure(0, weight=1)

        self.label = ctk.CTkLabel(
            self, 
            text="Vault Name:",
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

        self.name_entry = ctk.CTkEntry(
            self, 
            placeholder_text="My beautiful vault...",
            font=ctk.CTkFont(
                size=SIZES.section,
                family=FONTS.family
            ),
            fg_color=COLORS.surface,
            border_color=COLORS.border,
            border_width=3,
            corner_radius=14,
            text_color=COLORS.text
            )
        self.name_entry.grid(row=1, column=0, padx=40, pady=(0, 10), sticky="ew")

        self.save_button = ctk.CTkButton(
            self,
            text="Save",
            font=ctk.CTkFont(
                size=SIZES.section,
                family=FONTS.family
            ),
            corner_radius=15,
            fg_color=COLORS.primary,
            hover_color=COLORS.primary_hover,
            text_color=COLORS.text
            )
        self.save_button.grid(row=2, column=0, padx=40, pady=10, sticky="ew")

        self.after(100, self.bring_to_front)

    def bring_to_front(self) -> None:
        self.lift()
        self.name_entry.focus()

    def save(self) -> None:
        if entry_text := self.name_entry.get().strip():
            self.configure(border_color=COLORS.error)
        else:
            self.on_save(entry_text)
            self.destroy()
