import customtkinter as ctk
from primelock.constants import FONTS, COLORS, SIZES
from typing import Callable,  Literal, Any
from primelock.exceptions import InvalidNameError, DuplicateNameError
from tkinter import messagebox
from primelock.database.validation import validate_item_name

class ItemNameDialog(ctk.CTkToplevel):
    """Ask for name of **new file** or **folder**.
    If `str` instead of `None` is passed to the `rename` argument, 
    the question for the user will be treated as **renaming**.
    The `rename` argument is the old name of the item."""
    def __init__(
            self, 
            master, 
            on_save: Callable[[str], Any], 
            item_type: Literal["file", "directory"],
            rename: str | None = None
            ) -> None:
        super().__init__(master, fg_color=COLORS.background)
        self.on_save = on_save
        self.resizable(width=False, height=False)
        self.geometry("500x285")
        self.invalid_name: bool = True

        self.transient(master)  # keep it associated with the main window
        self.grab_set()  # block interaction with other app windows
        if rename is not None and not rename.strip():  # if rename is "   " -> None
            rename = None
        self.rename = rename
        if self.rename is None:
            title = "Folder creation" if item_type == "directory" else "Text file creation"
        else:
            title = "Folder renaming" if item_type == "directory" else "File renaming"
        self.title(title)

        self.grid_columnconfigure(0, weight=1)

        self.label = ctk.CTkLabel(
            self, 
            text="Folder name:" if item_type == "directory" else "Text file name:",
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
        self.label.grid(row=0, column=0, pady=0, padx=3, sticky="we")

        self.old_name_label = ctk.CTkLabel(
            self,
            text="" if self.rename is None else f"old name: {self.rename}",
            font=ctk.CTkFont(
                family=FONTS.family,
                size=SIZES.body
            ),
            text_color=COLORS.text_muted
        )
        self.old_name_label.grid(row=1, column=0, padx=40, pady=0, sticky="ew")

        self.name_var = ctk.StringVar(value="")
        self.name_entry = ctk.CTkEntry(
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
            placeholder_text="my beautiful folder" if item_type == "directory" else "my beautiful file.txt",
            textvariable=self.name_var
            )
        self.name_entry.grid(row=2, column=0, padx=40, pady=0, sticky="ew")
        if rename:
            self.name_var.set(rename)

        self.error_label = ctk.CTkLabel(
            self,
            font=ctk.CTkFont(
                family=FONTS.family,
                size=SIZES.body
            ),
            text_color="red",
            text=""
        )
        self.error_label.grid(row=3, column=0, padx=40, pady=0, sticky="w")

        self.open_button = ctk.CTkButton(
            self,
            text="Create" if self.rename is None else "Rename",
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
        self.open_button.grid(row=4, column=0, padx=40, pady=10, sticky="ew")

        self.name_entry.bind("<Return>", self.save)
        self.name_var.trace_add("write", self.show_error)

        self.after(100, self.bring_to_front)

    def bring_to_front(self) -> None:
        self.lift()
        self.name_entry.focus()

    def save(self, *_) -> None:
        if self.invalid_name:
            return
        if (entry_text := self.name_entry.get().strip()):
            try:
                self.on_save(entry_text)
            except DuplicateNameError:
                messagebox.showerror(
                    title="Error!",
                    message="This name is already occupied!"
                )
                return
            self.master.new_folder_button.animate("shrink")  # type: ignore
            self.master.new_file_button.animate("shrink")  # type: ignore
            self.destroy()
        else:
            self.name_entry.configure(border_color=COLORS.error)

    def show_error(self, *_) -> None:
        try:
            if self.rename and self.rename == self.name_var.get().strip():
                raise InvalidNameError("The new name must be different from the current name")
            validate_item_name(self.name_var.get())
        except InvalidNameError as error:
            self.invalid_name = True
            self.name_entry.configure(border_color=COLORS.error)
            self.error_label.configure(text=error.message)
            self.open_button.configure(state="disabled")
        else:
            self.invalid_name = False
            self.name_entry.configure(border_color=COLORS.border)
            self.error_label.configure(text="")
            self.open_button.configure(state="normal")
