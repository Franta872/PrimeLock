import customtkinter as ctk
from primelock.constants import COLORS, FONTS, SIZES
from primelock.gui.explorer.header.animated_button import AnimatedButton
#from typing import TYPE_CHECKING
#if TYPE_CHECKING:
#    from primelock.database.session import DBSession

class CommandBar(ctk.CTkFrame):
    def __init__(self, master) -> None:
        super().__init__(
            master, 
            fg_color=COLORS.sidebar,
            corner_radius=10
            )
        self.grid_columnconfigure(11, weight=1)

        self.new_folder_button = AnimatedButton(
            self,
            fg_color=COLORS.primary,
            hover_color=COLORS.primary_hover,
            text_color=COLORS.sidebar,
            font=ctk.CTkFont(
                family=FONTS.family,
                size=SIZES.body,
            ),
            height=50,
            text="New folder",
            image_name="create_folder",
        )
        self.new_folder_button.grid(row=0, column=0, padx=(15, 10), pady=10, sticky="w")

        self.new_file_button = AnimatedButton(
            self,
            fg_color=COLORS.primary,
            hover_color=COLORS.primary_hover,
            text_color=COLORS.sidebar,
            font=ctk.CTkFont(
                family=FONTS.family,
                size=SIZES.body,
            ),
            height=50,
            text="New text file",
            image_name="create_text_file",
            corner_radius=10
        )
        self.new_file_button.grid(row=0, column=1, padx=(15, 10), pady=10, sticky="w")


        self.import_button = AnimatedButton(
            self,
            fg_color=COLORS.surface,
            hover_color=COLORS.border,
            text_color=COLORS.text,
            font=ctk.CTkFont(
                family=FONTS.family,
                size=SIZES.body,
            ),
            height=50,
            text="Import",
            image_name="import",
        )
        self.import_button.grid(row=0, column=2, padx=10, pady=10, sticky="w")
        
        self.export_button = AnimatedButton(
            self,
            fg_color=COLORS.surface,
            hover_color=COLORS.border,
            text_color=COLORS.text,
            font=ctk.CTkFont(
                family=FONTS.family,
                size=SIZES.body,
            ),
            height=50,
            text="Export",
            image_name="export",
        )
        self.export_button.grid(row=0, column=3, padx=10, pady=10, sticky="w")

        self.pipe_symbol_1 = self._create_pipe_widget()
        self.pipe_symbol_1.grid(row=0, column=4, pady=(0, 10), padx=2, sticky="w")

        self.copy_button = AnimatedButton(
            self,
            fg_color=COLORS.surface,
            hover_color=COLORS.border,
            text_color=COLORS.text,
            font=ctk.CTkFont(
                family=FONTS.family,
                size=SIZES.body,
            ),
            height=50,
            text="Copy",
            image_name="copy",
        )
        self.copy_button.grid(row=0, column=5, padx=10, pady=10, sticky="w")

        self.cut_button = AnimatedButton(
            self,
            fg_color=COLORS.surface,
            hover_color=COLORS.border,
            text_color=COLORS.text,
            font=ctk.CTkFont(
                family=FONTS.family,
                size=SIZES.body,
            ),
            height=50,
            text="Cut",
            image_name="cut",
        )
        self.cut_button.grid(row=0, column=6, padx=10, pady=10, sticky="w")

        self.paste_button = AnimatedButton(
            self,
            fg_color=COLORS.surface,
            hover_color=COLORS.border,
            text_color=COLORS.text,
            font=ctk.CTkFont(
                family=FONTS.family,
                size=SIZES.body,
            ),
            height=50,
            text="Paste",
            image_name="paste",
        )
        self.paste_button.grid(row=0, column=7, padx=10, pady=10, sticky="w")

        self.pipe_symbol_2 = self._create_pipe_widget()
        self.pipe_symbol_2.grid(row=0, column=8, pady=(0, 10), padx=2, sticky="w")


        self.rename_button = AnimatedButton(
            self,
            fg_color=COLORS.surface,
            hover_color=COLORS.border,
            text_color=COLORS.text,
            font=ctk.CTkFont(
                family=FONTS.family,
                size=SIZES.body,
            ),
            height=50,
            text="Rename",
            image_name="rename",
            disabled=True
        )
        self.rename_button.grid(row=0, column=9, padx=10, pady=10, sticky="w")        
        
        self.delete_button = AnimatedButton(
            self,
            fg_color=COLORS.surface,
            hover_color=COLORS.border,
            text_color=COLORS.text,
            font=ctk.CTkFont(
                family=FONTS.family,
                size=SIZES.body,
            ),
            height=50,
            text="Delete",
            image_name="delete",
            disabled=True
        )
        self.delete_button.grid(row=0, column=10, padx=10, pady=10, sticky="w")

        self.pipe_symbol_3 = self._create_pipe_widget()
        self.pipe_symbol_3.grid(row=0, column=11, pady=(0, 10), padx=2, sticky="e")

        self.sort_button = AnimatedButton(
            self,
            fg_color=COLORS.surface,
            hover_color=COLORS.border,
            text_color=COLORS.text,
            font=ctk.CTkFont(
                family=FONTS.family,
                size=SIZES.body,
            ),
            height=50,
            text="Sort",
            image_name="sort",
        )
        self.sort_button.grid(row=0, column=12, padx=10, pady=10, sticky="e")

    def _create_pipe_widget(self):
        return ctk.CTkLabel(
            self,
            text="|",
            font=ctk.CTkFont(
                family=FONTS.family,
                size=50
            ),
            text_color=COLORS.border
        )
