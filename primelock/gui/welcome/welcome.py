import customtkinter as ctk
from tkinter import filedialog
from primelock.constants import FONTS, COLORS, SIZES
from primelock.gui.welcome.new_vault_screen import NewVaultScreen

class WelcomePage(ctk.CTkFrame):
    def __init__(self, master, app: ctk.CTk, **kwargs) -> None:
        super().__init__(
            master, 
            fg_color=COLORS.background, 
            corner_radius=0,
            **kwargs
            )
        self.app = app
        self.grid_columnconfigure(0, weight=1)

        self.vault_name_window: None | ctk.CTkToplevel = None
        self.new_vault_name: None | str = None

        self.welcome_label = ctk.CTkLabel(
            self, 
            text="Welcome",
            font=ctk.CTkFont(
                family=FONTS.family,
                size=SIZES.title
            ),
            text_color=COLORS.text,
            fg_color="transparent",
            border_width=3,
            border_color=COLORS.border,
            corner_radius=20,
            anchor="center",
            width=320,
            height=100
            )
        self.welcome_label.grid(row=0, column=0, padx=20, pady=30)

        self.button_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.button_frame.grid(row=1, column=0, padx=20, pady=50)

        self.create_button = ctk.CTkButton(
            self.button_frame, 
            text="Create Vault",
            font=ctk.CTkFont(
                size=SIZES.heading,
                family=FONTS.family
            ),
            fg_color=COLORS.primary,
            hover_color=COLORS.primary_hover,
            text_color=COLORS.text,
            cursor="hand2",
            corner_radius=30,
            command=self.create
            )
        self.create_button.grid(row=0, column=0, padx=10, pady=10)

        self.open_button = ctk.CTkButton(
            self.button_frame, 
            text="Open Vault",
            font=ctk.CTkFont(
                size=SIZES.heading,
                family=FONTS.family
            ),
            fg_color=COLORS.primary,
            hover_color=COLORS.primary_hover,
            text_color=COLORS.text,
            cursor="hand2",
            corner_radius=30
            )
        self.open_button.grid(row=0, column=1, padx=10, pady=10)

    def create(self):
        self.new_vault_screen = NewVaultScreen(self, self.app)
        self.new_vault_screen.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.new_vault_screen.tkraise()
