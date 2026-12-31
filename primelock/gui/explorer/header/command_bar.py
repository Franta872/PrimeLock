import customtkinter as ctk
from primelock.constants import COLORS, FONTS, SIZES
from primelock.gui.explorer.header.animated_button import AnimatedButton
from primelock.gui.explorer.popup_windows.item_name_dialog import ItemNameDialog
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from primelock.gui.explorer.explorer import ExplorerPage
#from typing import TYPE_CHECKING
#if TYPE_CHECKING:
#    from primelock.database.session import DBSession

class CommandBar(ctk.CTkFrame):
    def __init__(self, master: "ExplorerPage") -> None:
        super().__init__(
            master, 
            fg_color=COLORS.sidebar,
            corner_radius=10
            )
        self.master: "ExplorerPage" = master
        self.grid_columnconfigure(11, weight=1)
        self.folder_window: ItemNameDialog | None = None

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
            command=self.open_folder_window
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
            corner_radius=10,
            command=self.open_file_window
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
            command=self.master.import_file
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
            disabled=True,
            command=self.master.export
        )
        self.export_button.grid(row=0, column=3, padx=10, pady=10, sticky="w")

        self.separator_1 = self._create_separator_widget()
        self.separator_1.grid(row=0, column=4, pady=(0, 10), padx=2, sticky="w")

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
            disabled=True,
            command=lambda: self.master.set_clipboard("copy")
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
            disabled=True,
            command=lambda: self.master.set_clipboard("cut")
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
            command=self.master.paste
        )
        self.paste_button.grid(row=0, column=7, padx=10, pady=10, sticky="w")

        self.separator_2 = self._create_separator_widget()
        self.separator_2.grid(row=0, column=8, pady=(0, 10), padx=2, sticky="w")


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
            disabled=True,
            command=self.open_rename_window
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
            disabled=True,
            command=self.master.delete_selected_item
        )
        self.delete_button.grid(row=0, column=10, padx=10, pady=10, sticky="w")

        #self.separator_3 = self._create_separator_widget()
        #self.separator_3.grid(row=0, column=11, pady=(0, 10), padx=2, sticky="e")

        #self.sort_button = AnimatedButton(
        #    self,
        #    fg_color=COLORS.surface,
        #    hover_color=COLORS.border,
        #    text_color=COLORS.text,
        #    font=ctk.CTkFont(
        #        family=FONTS.family,
        #        size=SIZES.body,
        #    ),
        #    height=50,
        #    text="Sort",
        #    image_name="sort",
        #)
        #self.sort_button.grid(row=0, column=12, padx=10, pady=10, sticky="e")


    def _create_separator_widget(self):
        return ctk.CTkLabel(
            self,
            text="|",
            font=ctk.CTkFont(
                family=FONTS.family,
                size=50
            ),
            text_color=COLORS.border
        )

    def open_folder_window(self) -> None:
        self.folder_window = ItemNameDialog(self, self.master.create_folder, "directory")

    def open_file_window(self) -> None:
        self.file_window = ItemNameDialog(self, self.master.create_file, "file")

    def open_rename_window(self) -> None:
        if self.master.table.selected_item is None:
            return
        self.rename_window = ItemNameDialog(
            self,
            self.master.rename_item,
            item_type=self.master.table.selected_item.get("type"),
            rename=self.master.table.selected_item.get("name")
        )

    #def delete_button_set_disabled(self, *_) -> None:
    #    self.delete_button.set_disabled(self.master.table.selected_item is None)

    #def rename_button_set_disabled(self, *_) -> None:
    #    self.rename_button.set_disabled(self.master.table.selected_item is None)
