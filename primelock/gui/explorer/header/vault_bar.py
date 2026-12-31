import customtkinter as ctk
from primelock.constants import COLORS, FONTS, SIZES
from primelock.images import get_image
from typing import Literal

STATUS_ICON_SIZE: int = 15

class VaultBar(ctk.CTkFrame):
    def __init__(self, master) -> None:
        super().__init__(
            master,
            fg_color=COLORS.sidebar,
            corner_radius=10
        )
        self.grid_columnconfigure(4, weight=1)

        self.vault_icon = ctk.CTkLabel(
            self,
            image=get_image("folder"),  # type: ignore
            text=""
        )
        self.vault_icon.grid(row=0, column=0, padx=(10, 5), pady=10, sticky="w")

        self.vault_name_label = ctk.CTkLabel(
            self,
            font=ctk.CTkFont(
                family=FONTS.family,
                size=SIZES.section - 5,
                weight="bold"
            ),
            text="My Vault",
            text_color=COLORS.text
        )
        self.vault_name_label.grid(row=0, column=1, padx=(5, 10), pady=10, sticky="w")

        self.vault_status_icon = ctk.CTkLabel(
            self,
            image=get_image("save_error_dot", width=STATUS_ICON_SIZE, height=STATUS_ICON_SIZE),  # type: ignore
            text=""
        )
        self.vault_status_icon.grid(row=0, column=2, padx=(10, 5), pady=10, sticky="w")

        self.vault_status_label = ctk.CTkLabel(
            self,
            text="unset value",
            font=ctk.CTkFont(
                family=FONTS.family,
                size=SIZES.body
            ),
            text_color=COLORS.text_muted
        )
        self.vault_status_label.grid(row=0, column=3, padx=(5, 10), pady=(8, 12), sticky="w")

        self.save_button = ctk.CTkButton(
            self,
            fg_color=COLORS.surface,
            hover_color=COLORS.border,
            text_color=COLORS.text,
            font=ctk.CTkFont(
                family=FONTS.family,
                size=SIZES.body,
            ),
            width=110,
            height=50,
            text="Save",
            cursor="hand2",
            image=get_image("save"),
            compound="left",
            corner_radius=10,
            state="disabled",
            command=self.master.save_vault  # type: ignore
        )
        self.save_button.grid(row=0, column=4, padx=(10, 8), pady=10, sticky="e")

        self.lock_button = ctk.CTkButton(
            self,
            fg_color=COLORS.surface,
            hover_color=COLORS.border,
            text_color=COLORS.text,
            font=ctk.CTkFont(
                family=FONTS.family,
                size=SIZES.body,
            ),
            width=110,
            height=50,
            text="Lock",
            cursor="hand2",
            image=get_image("lock"),
            compound="left",
            corner_radius=10,
            command=lambda: self.master.master.on_close(True)  # type: ignore
        )
        self.lock_button.grid(row=0, column=5, padx=(8, 10), pady=10, sticky="e")


    def change_vault_icon(self, icon_name: str, **kw) -> None:
        self.vault_icon.configure(image=get_image(icon_name, **kw))

    def change_vault_name(self, name: str) -> None:
        self.vault_name_label.configure(text=name)

    def change_vault_status(self, status: Literal["saved", "unsaved", "error"]) -> None:
        if status == "saved":
            self.vault_status_label.configure(text="All changes saved")
            self.vault_status_icon.configure(image=get_image("saved_dot", width=STATUS_ICON_SIZE, height=STATUS_ICON_SIZE))
            self.save_button.configure(
                state="disabled", 
                cursor="circle",
                image=get_image("save", half_opacity=True)
                )
        elif status == "unsaved":
            self.vault_status_label.configure(text="Unsaved changes")
            self.vault_status_icon.configure(image=get_image("unsaved_dot", width=STATUS_ICON_SIZE, height=STATUS_ICON_SIZE))
            self.save_button.configure(
                state="normal", 
                cursor="hand2",
                image=get_image("save")
                )
        else:  # status == "error"
            self.vault_status_label.configure(text="Failed to save")
            self.vault_status_icon.configure(image=get_image("save_error_dot", width=STATUS_ICON_SIZE, height=STATUS_ICON_SIZE))
            self.save_button.configure(
                state="normal", 
                cursor="hand2",
                image=get_image("save")
                )
