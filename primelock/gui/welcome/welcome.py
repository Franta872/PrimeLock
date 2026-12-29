import customtkinter as ctk
from tkinter import filedialog, messagebox
from primelock.constants import FONTS, COLORS, SIZES
from primelock.gui.welcome.new_vault_screen import NewVaultScreen
from primelock.database.opening import open_vault
from primelock.gui.welcome.password_window import PasswordWindow
from zipfile import BadZipFile
from primelock.exceptions import VaultError
from cryptography.fernet import InvalidToken
from json import JSONDecodeError
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from main import App

class WelcomePage(ctk.CTkFrame):
    def __init__(self, app: "App", **kwargs) -> None:
        super().__init__(
            app, 
            fg_color=COLORS.background, 
            corner_radius=0,
            **kwargs
            )
        self.app = app
        self.grid_columnconfigure(0, weight=1)

        self.vault_name_window: None | ctk.CTkToplevel = None
        self.new_vault_name: None | str = None
        self.vault_file: str = ""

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
            corner_radius=30,
            command=self.open_file_window
            )
        self.open_button.grid(row=0, column=1, padx=10, pady=10)

    def create(self) -> None:
        self.new_vault_screen = NewVaultScreen(self)
        self.new_vault_screen.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.new_vault_screen.tkraise()

    def open_file_window(self) -> None:
        self.vault_file: str = filedialog.askopenfilename(
            title="Open your vault",
            filetypes=[
                ("Vault file", "*.vault"),
                ("All files", "*.*")
                ]
            )
        # user closed the window
        if type(self.vault_file) is not str or not self.vault_file.strip():
            return

        self.open_password_window()

    def open_password_window(self) -> None:
        self.password_window = PasswordWindow(self, self.open_vault)

    def open_vault(self, password: str) -> None:
        try:
            vault_managers = open_vault(password, self.vault_file, self.app)
        except FileNotFoundError:
            messagebox.showerror(
                title="Vault was not found",
                message="Sorry, but we couldn't find this vault."
            )
        except IsADirectoryError:
            messagebox.showerror(
                title="Vault is a directory",
                message="Sorry, we can't open vault files as directories."
            )
        except PermissionError:
            messagebox.showerror(
                title="Insufficient permissions",
                message="Sorry, the vault can't be opened due to insufficient permissions."
            )
        except (BadZipFile, JSONDecodeError, UnicodeDecodeError):
            messagebox.showerror(
                title="Corrupted vault",
                message="Sorry, the vault can't be opened due to the corruption of some files."
            )
        except VaultError:
            messagebox.showerror(
                title="Error",
                message="Sorry, the vault can't be opened due to the unknown error."
            )
        except InvalidToken:
            messagebox.showerror(
                title="Error",
                message="Sorry, the vault can't be opened probably due to a wrong password."
            )

        try:
            self.app.key_manager = vault_managers["vault_session"]
            self.app.db_manager = vault_managers["db_session"]
            self.app.db_manager.original_vault_path = self.vault_file
        except KeyError:
            messagebox.showerror(
                title="Error",
                message="Sorry, an internal error appeared."
            )
        except UnboundLocalError:  # variable is not declared -> new password window must be opened
            self.open_password_window()
            return

        self.app.open_explorer()
