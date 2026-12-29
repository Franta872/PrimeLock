import customtkinter as ctk
from tkinter import filedialog
from pathlib import Path
from primelock.constants import SIZES, FONTS, COLORS
from zxcvbn import zxcvbn # password strength test
from primelock.database.creation import create_vault
from primelock.database.validation import validate_item_name
from primelock.key_manager import create_manifest, VaultSession
from primelock.exceptions import DatabaseError, InvalidNameError
from tkinter import messagebox

class NewVaultScreen(ctk.CTkFrame):
    def __init__(self, master, **kwargs) -> None:
        super().__init__(master, fg_color=COLORS.background, **kwargs)
        self.grid_columnconfigure(0, weight=1)

        self.score: int = 0
        self.path: None | str = None
        self.full_path: None | str = None
        self.vault_name = ctk.StringVar()
        self.password_var = ctk.StringVar()
        self.password_visibility = ctk.BooleanVar(value=False)

        # back button
        self.back_button = ctk.CTkButton(
            self,
            text="< Back",
            text_color=COLORS.text,
            font=ctk.CTkFont(
                size=SIZES.body,
                family=FONTS.family
            ),
            fg_color=COLORS.background,
            hover_color=COLORS.sidebar,
            corner_radius=10,
            command=self.destroy,
            cursor="hand2"
            )
        self.back_button.grid(row=0, column=0, padx=5, pady=5, sticky="w")

        # title label
        self.title_label = ctk.CTkLabel(
            self, 
            text="Create Vault",
            font=ctk.CTkFont(
                family=FONTS.family,
                size=SIZES.heading
            ),
            text_color=COLORS.text,
            fg_color="transparent",
            border_width=3,
            border_color=COLORS.border,
            corner_radius=20,
            anchor="center",
            width=250,
            height=80
            )
        self.title_label.grid(row=1, column=0, pady=(0, 50), padx=1)

        # path
        self.path_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.path_frame.grid(row=2, column=0, pady=10, padx=10)
        self.path_button = ctk.CTkButton(
            self.path_frame,
            text="Select folder",
            font=ctk.CTkFont(
                size=SIZES.body,
                family=FONTS.family
            ),
            fg_color=COLORS.primary,
            hover_color=COLORS.primary_hover,
            text_color=COLORS.text,
            cursor="hand2",
            corner_radius=15,
            command=self.select_path
        )
        self.path_button.grid(row=0, column=0, padx=10)
        self.path_label = ctk.CTkLabel(
            self.path_frame,
            text="Select Vault Path",
            font=ctk.CTkFont(
                size=SIZES.body,
                family=FONTS.family
            ),
            text_color=COLORS.text,
            fg_color="transparent"
        )
        self.path_label.grid(row=0, column=1, padx=10)

        # vault name
        self.name_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.name_frame.grid_columnconfigure(0, weight=1)
        self.name_frame.grid(row=3, column=0, padx=10, pady=15)
        self.name_label = ctk.CTkLabel(
            self.name_frame,
            text="Vault Name: ",
            text_color=COLORS.text,
            fg_color="transparent",
            font=ctk.CTkFont(
                size=SIZES.body,
                family=FONTS.family
            )
        )
        self.name_label.grid(row=0, column=0, padx=10, pady=5, sticky="w")
        self.name_entry = ctk.CTkEntry(
            self.name_frame,
            placeholder_text="My beautiful vault...",
            font=ctk.CTkFont(
                size=SIZES.body,
                family=FONTS.family
            ),
            fg_color=COLORS.surface,
            border_color=COLORS.border,
            border_width=3,
            corner_radius=14,
            text_color=COLORS.text,
            width=300,
            textvariable=self.vault_name
            )
        self.name_entry.grid(row=1, column=0, padx=10, pady=10, sticky="ew")
        self.vault_name.trace_add("write", self.change_vault_file_path_label)


        # password
        self.password_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.password_frame.grid_columnconfigure(0, weight=1)
        self.password_frame.grid(row=4, column=0, padx=10, pady=15)
        self.password_label = ctk.CTkLabel(
            self.password_frame,
            text="Password: ",
            text_color=COLORS.text,
            fg_color="transparent",
            font=ctk.CTkFont(
                size=SIZES.body,
                family=FONTS.family
            )
        )
        self.password_label.grid(row=0, column=0, padx=10, pady=5, sticky="w")

        self.password_entry = ctk.CTkEntry(
            self.password_frame,
            font=ctk.CTkFont(
                size=SIZES.body,
                family=FONTS.family
            ),
            fg_color=COLORS.surface,
            border_color=COLORS.border,
            border_width=3,
            corner_radius=14,
            text_color=COLORS.text,
            width=300,
            show="•",
            textvariable=self.password_var
            )
        self.password_entry.grid(row=1, column=0, padx=10, pady=10, sticky="ew", columnspan=2)
        self.password_var.trace_add("write", self.password_strength)

        self.password_strength_label = ctk.CTkLabel(
            self.password_frame, 
            text="enter password",
            font=ctk.CTkFont(
                size=SIZES.body,
                family=FONTS.family
            ),
            text_color=COLORS.text,
            fg_color="transparent"
            )
        self.password_strength_label.grid(row=2, column=0, padx=(15, 5), pady=0, sticky="w")

        self.password_visibility_button = ctk.CTkButton(
            self.password_frame, 
            text="show",
            command=self.switch_password_visibility,
            cursor="hand2",
            width=60,
            fg_color=COLORS.primary,
            hover_color=COLORS.primary_hover,
            corner_radius=10,
            font=ctk.CTkFont(
                size=SIZES.body,
                family=FONTS.family
            )
            )
        self.password_visibility_button.grid(row=2, column=1, padx=(5, 15), pady=0, sticky="e")
        self.password_visibility_button.grid_remove()

        self.password_recommendations = ctk.CTkLabel(
            self.password_frame,
            text_color=COLORS.text,
            font=ctk.CTkFont(
                size=SIZES.body,
                family=FONTS.family
            ),
            text="",
            height=0,
            wraplength=300
        )
        self.password_recommendations.grid(row=3, column=0, columnspan=2, padx=5, pady=5)

        # create button section
        self.vault_file_path_label = ctk.CTkLabel(
            self,
            text_color=COLORS.text,
            font=ctk.CTkFont(
                size=SIZES.body,
                family=FONTS.family
            ),
            text="",
            fg_color="transparent"
        )
        self.vault_file_path_label.grid(row=5, column=0, pady=5, padx=10, sticky="ew")

        self.create_button = ctk.CTkButton(
            self,
            text="Create",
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
        self.create_button.grid(row=6, column=0, padx=10, pady=8)

        self.errors = ctk.CTkLabel(
            self,
            text_color=COLORS.error,
            font=ctk.CTkFont(
                size=SIZES.body,
                family=FONTS.family
            ),
            text=""
        )
        self.errors.grid(row=7, column=0, pady=5, padx=10, sticky="ew")

    def select_path(self) -> None:
        path = filedialog.askdirectory(
            parent=self,
            title="Select folder for the vault",
            mustexist=True
        )
        if not path or not Path(path).exists():
            return
        self.path = path
        self.path_label.configure(text=self.path)
        self.change_vault_file_path_label()

    def change_vault_file_path_label(self, *args) -> None:
        if self.path is not None and (name := self.vault_name.get().strip()):
            self.full_path = str((Path(self.path) / f"{name}.vault").resolve())
            self.vault_file_path_label.configure(text=self.full_path)
        else:
            self.full_path = None
            self.vault_file_path_label.configure(text="")

    def switch_password_visibility(self) -> None:
        if is_visible := self.password_visibility.get():
            # True -> False
            self.password_entry.configure(show="•")
            self.password_visibility_button.configure(text="show")
        else:
            # False -> True
            self.password_entry.configure(show="")
            self.password_visibility_button.configure(text="hide")
        self.password_visibility.set(not is_visible)

    def password_strength(self, *args) -> None:
        if not self.password_var.get().strip():
            self.password_strength_label.configure(text="enter password", text_color=COLORS.error)
            self.password_recommendations.configure(
            text="",
            height=0
            )
            self.password_visibility_button.grid_remove()
            return
        strength = zxcvbn(
            self.password_var.get(), 
            user_inputs=(self.vault_name.get(),),
            max_length=100
            )
        self.score = strength.get("score", 0)
        recommendations: list[str] = strength["feedback"]["suggestions"]
        self.password_recommendations.configure(
            text="\n".join(recommendations),
            height=28 if recommendations else 0
            )
        self.password_visibility_button.grid()

        match self.score:
            case 0: # very weak
                self.password_strength_label.configure(text="very weak", text_color=COLORS.error)
            case 1: # weak
                self.password_strength_label.configure(text="weak", text_color=COLORS.weak)
            case 2: # fair
                self.password_strength_label.configure(text="fair", text_color=COLORS.warning)
            case 3: # strong
                self.password_strength_label.configure(text="strong", text_color=COLORS.strong)
            case 4: # very strong
                self.password_strength_label.configure(text="very strong", text_color=COLORS.success)

    def create(self) -> None:
        # check
        errors = []
        if self.path is None:
            errors.append("Invalid path!")
        try:
            validate_item_name(self.vault_name.get())
        except InvalidNameError as error:
            errors.append(str(error))
        if not self.password_var.get():
            errors.append("Invalid password!")
        if self.score <= 1 and self.password_var.get():
            errors.append("Password is too weak!")
        if self.full_path is not None and Path(self.full_path).exists():
            errors.append("Path already exists!\nChoose another folder or name.")

        self.errors.configure(text="\n".join(errors))

        if len(errors) != 0:
            return

        # creating the vault
        manifest = create_manifest(self.password_var.get())
        key_manager = VaultSession(manifest, self.password_var.get()) # type: ignore
        try:
            create_vault(key_manager.db_key, self.full_path, manifest) # type: ignore
        except DatabaseError:
            messagebox.showerror(
                title="Error!",
                message="Error occurred when creating the vault.\nPlease try again.\n):\n"
                )
        except FileExistsError:
            messagebox.showerror(
                title="Error!",
                message="Vault path is already occupied.\nPlease try again with different path."
                )
        else:
            messagebox.showinfo(
                title="Success!",
                message="Vault was successfully created.\nYou can open the vault now.\n(:"
                )
            self.destroy()
