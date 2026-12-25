import customtkinter as ctk
from primelock.constants import COLORS, FONTS, SIZES
from primelock.gui.explorer.header.animated_button import AnimatedButton

class NavigationBar(ctk.CTkFrame):
    def __init__(self, master) -> None:
        super().__init__(
            master,
            fg_color=COLORS.sidebar,
            corner_radius=10
        )
        self.grid_columnconfigure(tuple(range(2, 12)), weight=1)

        self.back_button = AnimatedButton(
            self,
            fg_color=COLORS.surface,
            hover_color=COLORS.border,
            text_color=COLORS.text,
            font=ctk.CTkFont(
                family=FONTS.family,
                size=SIZES.body,
            ),
            height=50,
            text="Back",
            image_name="back",
        )
        self.back_button.grid(row=0, column=0, padx=(10, 8), pady=10, sticky="w")

        self.up_button = AnimatedButton(
            self,
            fg_color=COLORS.surface,
            hover_color=COLORS.border,
            text_color=COLORS.text,
            font=ctk.CTkFont(
                family=FONTS.family,
                size=SIZES.body,
            ),
            height=50,
            text="Up",
            image_name="up",
        )
        self.up_button.grid(row=0, column=1, padx=(8, 10), pady=10, sticky="w")

        self.path_entry = ctk.CTkEntry(
            self, 
            font=ctk.CTkFont(
                size=SIZES.body,
                family=FONTS.family
            ),
            fg_color=COLORS.background,
            border_color=COLORS.border,
            border_width=1,
            corner_radius=10,
            text_color=COLORS.text,
            placeholder_text="folder path"
        )
        self.path_entry.grid(row=0, column=2, padx=10, pady=10, sticky="nsew", columnspan=8)

        self.search_entry = ctk.CTkEntry(
            self, 
            font=ctk.CTkFont(
                size=SIZES.body,
                family=FONTS.family
            ),
            fg_color=COLORS.background,
            border_color=COLORS.border,
            border_width=1,
            corner_radius=10,
            text_color=COLORS.text,
            placeholder_text="search"
        )
        self.search_entry.grid(row=0, column=10, padx=10, pady=10, sticky="nsew", columnspan=2)
